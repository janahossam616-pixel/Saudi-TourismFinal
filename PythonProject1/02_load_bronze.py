import os
import uuid
from datetime import datetime
import pandas as pd
import pyodbc

# 1. مسار الفولدر على الـ Desktop
folder_path = r"C:\Users\hosam\Desktop\suadi datset"

# 2. الاتصال بـ SQL Server (لو عندك SQLEXPRESS غيري localhost لـ .\SQLEXPRESS)
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    r"SERVER=DESKTOP-IDTRCIL\SQLEXPRESS;"
    "DATABASE=SaudiTourism_DW;"
    "Trusted_Connection=yes;"
)

conn = pyodbc.connect(conn_str)
cursor = conn.cursor()
cursor.fast_executemany = True

batch_id = str(uuid.uuid4())

# خريطة الـ 4 ملفات وجداولها في Bronze
loads = [
    (
        "Google_Tourism_Reviews",
        "bronze.google_tourism_reviews",
        "golden_data_set_processed_google_reviews-2.csv",
        ["place_name", "processed_reviews", "city", "category", "price_golden",
         "cleanliness_golden", "facilities_golden", "service_golden",
         "environment_golden", "overall_golden"]
    ),
    (
        "LSAHR_Hotel_Reviews",
        "bronze.lsahr_hotel_reviews",
        "saudi_hotels_real_reviews.csv",
        ["hotel_id", "hotel_name", "location", "distance_from_city", "country",
         "note", "prix", "user_id", "username", "nationality", "user_rating",
         "review", "review_date", "traveler_type", "stay_duration",
         "polarity_score", "source_name"]
    ),
    (
        "Booking_Hotel_Reviews",
        "bronze.booking_hotel_reviews",
        os.path.join("archive", "booking_saudi_arabia.csv"),
        ["hotel_name", "description", "review", "score", "country", "city"]
    ),
    (
        "Hotel_Listings",
        "bronze.hotel_listings",
        os.path.join("archive (6)", "output.csv"),
        ["row_index", "name", "location", "price", "price_for", "room_type",
         "beds", "rating", "rating_title", "number_of_ratings", "url", "cm"]
    ),
]

for source_name, table_name, rel_file, cols in loads:
    start_time = datetime.now()
    file_path = os.path.join(folder_path, rel_file)
    try:
        df = pd.read_csv(file_path, dtype=str, keep_default_na=False)
        df = df.iloc[:, :len(cols)]
        rows = [tuple(x) for x in df.to_numpy()]

        cursor.execute(f"TRUNCATE TABLE {table_name};")
        placeholders = ", ".join(["?"] * len(cols))
        col_list = ", ".join(cols)
        cursor.executemany(
            f"INSERT INTO {table_name} ({col_list}) VALUES ({placeholders})",
            rows
        )

        end_time = datetime.now()
        cursor.execute(
            """INSERT INTO audit.load_log
               (batch_id, source_name, target_table, start_time, end_time, rows_loaded, status, message)
               VALUES (?, ?, ?, ?, ?, ?, 'SUCCESS', 'Bronze raw load')""",
            (batch_id, source_name, table_name, start_time, end_time, len(rows))
        )
        conn.commit()
        print(f"✅ {table_name}: تم تحميل {len(rows)} صف بنجاح")

    except Exception as e:
        conn.rollback()
        end_time = datetime.now()
        cursor.execute(
            """INSERT INTO audit.load_log
               (batch_id, source_name, target_table, start_time, end_time, rows_loaded, status, message)
               VALUES (?, ?, ?, ?, ?, NULL, 'FAILED', ?)""",
            (batch_id, source_name, table_name, start_time, end_time, str(e))
        )
        conn.commit()
        print(f"❌ {table_name}: حصل خطأ -> {e}")

cursor.close()
conn.close()
print("\n🎉 خلصنا تحميل طبقة Bronze!")