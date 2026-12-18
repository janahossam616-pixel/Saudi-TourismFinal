import os
import uuid
from datetime import datetime
import joblib
import numpy as np
import pandas as pd
from PIL import Image
import pyodbc
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score
from sklearn.model_selection import train_test_split

data_dir = r"C:\Users\hosam\Desktop\suadi datset\saudia_images\Data"

# 1. جمع بيانات الصور من الفولدرات
records = []
for landmark in sorted(os.listdir(data_dir)):
    folder = os.path.join(data_dir, landmark)
    if not os.path.isdir(folder):
        continue
    for fname in os.listdir(folder):
        if fname.lower().endswith((".jpg", ".jpeg", ".png", ".webp")):
            fpath = os.path.join(folder, fname)
            size_kb = round(os.path.getsize(fpath) / 1024, 2)
            records.append((landmark, fname, fpath, str(size_kb)))

print(f"📸 تم تجميع {len(records)} صورة من {len(os.listdir(data_dir))} معلم سياحي.")

# 2. رفع الميتاداتا لطبقة Bronze وتشغيل Silver في SQL Server
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    r"SERVER=DESKTOP-IDTRCIL\SQLEXPRESS;"
    "DATABASE=SaudiTourism_DW;"
    "Trusted_Connection=yes;"
)
conn = pyodbc.connect(conn_str)
cursor = conn.cursor()
cursor.fast_executemany = True

start_time = datetime.now()
cursor.execute("TRUNCATE TABLE bronze.landmark_images;")
cursor.executemany(
    "INSERT INTO bronze.landmark_images (landmark_folder, file_name, file_path, file_size_kb) VALUES (?, ?, ?, ?)",
    records
)
cursor.execute("EXEC silver.load_landmark_images;")
cursor.execute(
    """INSERT INTO audit.load_log (batch_id, source_name, target_table, start_time, end_time, rows_loaded, status, message)
       VALUES (?, 'Landmark_Images_Folder', 'bronze.landmark_images -> silver.landmark_images', ?, ?, ?, 'SUCCESS', 'Images metadata loaded')""",
    (str(uuid.uuid4()), start_time, datetime.now(), len(records))
)
conn.commit()
print("✅ تم تحميل الصور في Bronze و Silver وتسجيلها في Audit Log!")

# 3. سحب الصور من طبقة Gold وتدريب موديل Computer Vision للتعرف على المعالم
df_imgs = pd.read_sql("SELECT landmark_name, city_name, file_path FROM gold.dim_landmark_images", conn)
conn.close()

def extract_image_features(path):
    img = Image.open(path).convert("RGB").resize((64, 64))
    arr = np.asarray(img, dtype=np.float32) / 255.0
    # Color histograms + spatial grid means (fast & lightweight CV features)
    hist_r = np.histogram(arr[:, :, 0], bins=16, range=(0, 1))[0]
    hist_g = np.histogram(arr[:, :, 1], bins=16, range=(0, 1))[0]
    hist_b = np.histogram(arr[:, :, 2], bins=16, range=(0, 1))[0]
    grid = arr.reshape(8, 8, 8, 8, 3).mean(axis=(1, 3)).flatten()
    return np.concatenate([hist_r / hist_r.sum(), hist_g / hist_g.sum(), hist_b / hist_b.sum(), grid])

X, y = [], []
for _, row in df_imgs.iterrows():
    try:
        X.append(extract_image_features(row["file_path"]))
        y.append(row["landmark_name"])
    except Exception:
        pass

X = np.array(X)
y = np.array(y)

X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
cv_model = RandomForestClassifier(n_estimators=200, random_state=42)
cv_model.fit(X_train, y_train)

acc = accuracy_score(y_test, cv_model.predict(X_test))
print(f"🖼️ دقة موديل التعرف على المعالم بالصور (CV Accuracy): {acc * 100:.2f}%")

joblib.dump(cv_model, "saudi_landmark_cv_model.joblib")
print("💾 تم حفظ موديل الصور بنجاح -> saudi_landmark_cv_model.joblib")