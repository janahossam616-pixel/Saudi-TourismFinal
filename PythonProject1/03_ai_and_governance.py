import warnings
import joblib
import pandas as pd
import pyodbc
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline

warnings.filterwarnings("ignore")

# 1. الاتصال بـ SQL Server
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    r"SERVER=DESKTOP-IDTRCIL\SQLEXPRESS;"
    "DATABASE=SaudiTourism_DW;"
    "Trusted_Connection=yes;"
)
conn = pyodbc.connect(conn_str)

# ==============================================================================
# PART 1: Generate Data Dictionary from SQL Server Metadata (Governance)
# ==============================================================================
dict_query = """
SELECT
    s.name AS schema_name,
    t.name AS object_name,
    CASE WHEN t.type = 'U' THEN 'Table' ELSE 'View' END AS object_type,
    c.column_id AS ordinal_position,
    c.name AS column_name,
    ty.name AS data_type,
    c.max_length,
    c.is_nullable
FROM sys.objects t
JOIN sys.schemas s ON t.schema_id = s.schema_id
JOIN sys.columns c ON t.object_id = c.object_id
JOIN sys.types ty ON c.user_type_id = ty.user_type_id
WHERE s.name IN ('bronze', 'silver', 'gold', 'semantic', 'audit')
  AND t.type IN ('U', 'V')
ORDER BY s.name, t.name, c.column_id;
"""
df_dict = pd.read_sql(dict_query, conn)
df_dict.to_csv("SaudiTourism_Data_Dictionary.csv", index=False, encoding="utf-8-sig")
print(f"✅ تم توليد Data Dictionary ({len(df_dict)} عمود) -> SaudiTourism_Data_Dictionary.csv")

# ==============================================================================
# PART 2: Generate End-to-End Data Lineage Table
# ==============================================================================
lineage_data = [
    ("golden_data_set_processed_google_reviews-2.csv", "bronze.google_tourism_reviews",
     "silver.google_tourism_reviews", "gold.fact_reviews / gold.dim_property",
     "Trim strings, standardize Saudi city names (AR->EN), deduplicate, reject missing city"),
    ("lsahr_saudi_only.csv -> saudi_hotels_real_reviews.csv", "bronze.lsahr_hotel_reviews",
     "silver.lsahr_hotel_reviews", "gold.fact_reviews / gold.dim_property",
     "Map Arabic city names in country col, filter out non-Saudi cities (Krakow/Sousse) to reject_log, parse dates & prices"),
    ("archive/booking_saudi_arabia.csv", "bronze.booking_hotel_reviews",
     "silver.booking_hotel_reviews", "gold.fact_reviews / gold.dim_property",
     "Validate score range [0-10], standardize city/country names, deduplicate"),
    ("archive (6)/output.csv", "bronze.hotel_listings",
     "silver.hotel_listings", "gold.fact_hotel_listings / gold.dim_property",
     "Clean SAR price strings to DECIMAL(12,2), parse ratings, deduplicate"),
    ("gold.fact_reviews + gold.dim_*", "gold.fact_reviews",
     "semantic.vw_ai_nlp_dataset", "ML Sentiment Model & Streamlit App",
     "Filter non-empty review texts (>3 chars), join city/property/source dimensions for NLP & BI")
]
df_lineage = pd.DataFrame(lineage_data, columns=[
    "Upstream_Raw_Source", "Bronze_Table", "Silver_Table", "Gold_Semantic_Target", "Transformation_Rules"
])
df_lineage.to_csv("SaudiTourism_Data_Lineage.csv", index=False, encoding="utf-8-sig")
print("✅ تم توليد Data Lineage -> SaudiTourism_Data_Lineage.csv\n")

# ==============================================================================
# PART 3: AI / NLP Sentiment Analysis Model (Trained on Semantic Layer)
# ==============================================================================
print("⏳ جاري تحميل الداتا النظيفة من semantic.vw_ai_nlp_dataset...")
df_nlp = pd.read_sql("""
    SELECT review_id, city_name, property_name, property_type, source_name,
           rating_score, sentiment_polarity, review_text
    FROM semantic.vw_ai_nlp_dataset
    WHERE sentiment_polarity IN (-1, 0, 1)
""", conn)
conn.close()

# تحويل القطبية لتصنيف واضح (Positive vs Negative/Neutral)
df_nlp["target_label"] = df_nlp["sentiment_polarity"].apply(
    lambda x: "Positive" if x == 1 else "Negative_or_Neutral"
)

print(f"📊 إجمالي الريفيوهات الجاهزة للتدريب: {len(df_nlp)}")
print(df_nlp["target_label"].value_counts(), "\n")

X_train, X_test, y_train, y_test = train_test_split(
    df_nlp["review_text"], df_nlp["target_label"],
    test_size=0.2, random_state=42, stratify=df_nlp["target_label"]
)

# بناء Pipeline (TF-IDF Word & Char N-grams لدعم العربي والإنجليزي + Logistic Regression)
model = Pipeline([
    ("tfidf", TfidfVectorizer(max_features=15000, ngram_range=(1, 2), sublinear_tf=True)),
    ("clf", LogisticRegression(max_iter=1000, class_weight="balanced"))
])

model.fit(X_train, y_train)
y_pred = model.predict(X_test)

acc = accuracy_score(y_test, y_pred)
print(f"🎯 دقة الموديل (Test Accuracy): {acc * 100:.2f}%\n")
print("📋 تقرير التقييم التفصيلي (Classification Report):")
print(classification_report(y_test, y_pred))

# حفظ الموديل لاستخدامه في تطبيق Streamlit
joblib.dump(model, "saudi_tourism_sentiment_model.joblib")
print("💾 تم حفظ الموديل بنجاح -> saudi_tourism_sentiment_model.joblib")

with open("Model_Evaluation_Results.txt", "w", encoding="utf-8") as f:
    f.write(f"Model: TF-IDF (1,2 n-grams) + LogisticRegression (Balanced)\n")
    f.write(f"Test Accuracy: {acc * 100:.2f}%\n\n")
    f.write("Classification Report:\n")
    f.write(classification_report(y_test, y_pred))