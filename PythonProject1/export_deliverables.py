import os
import pandas as pd
import pyodbc

# 1. إنشاء فولدر التسليمات تلقائياً داخل مشروعك
output_dir = "Project_Deliverables"
os.makedirs(output_dir, exist_ok=True)

# 2. الاتصال بقاعدة البيانات في SQL Server
conn_str = (
    "DRIVER={ODBC Driver 17 for SQL Server};"
    "SERVER=.\\SQLEXPRESS;"
    "DATABASE=SaudiTourism_DW;"
    "Trusted_Connection=yes;"
)
conn = pyodbc.connect(conn_str)

# 3. قائمة الاستعلامات التي سيتم تصديرها كملفات CSV
queries = {
    "01_bronze_and_silver_counts.csv": """
        SELECT s.name AS Layer_Schema, t.name AS Table_Name, SUM(p.rows) AS Total_Rows
        FROM sys.tables t
        INNER JOIN sys.schemas s ON t.schema_id = s.schema_id
        INNER JOIN sys.partitions p ON t.object_id = p.object_id AND p.index_id IN (0, 1)
        GROUP BY s.name, t.name
        ORDER BY s.name, t.name;
    """,
    "02_audit_load_log_13_runs.csv": "SELECT * FROM audit.load_log;",
    "03_silver_reject_log_1273_rows.csv": "SELECT * FROM silver.reject_log;",
    "04_reject_reasons_summary.csv": """
        SELECT source_table, reason, COUNT(*) AS Rejected_Count
        FROM silver.reject_log
        GROUP BY source_table, reason
        ORDER BY Rejected_Count DESC;
    """,
    "05_data_dictionary_172_columns.csv": """
        SELECT TABLE_SCHEMA AS Layer_Schema, TABLE_NAME AS Object_Name,
               ORDINAL_POSITION AS Col_Order, COLUMN_NAME AS Column_Name,
               DATA_TYPE AS Data_Type, CHARACTER_MAXIMUM_LENGTH AS Max_Length,
               IS_NULLABLE AS Is_Nullable
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA IN ('bronze', 'silver', 'gold', 'semantic', 'audit')
        ORDER BY TABLE_SCHEMA, TABLE_NAME, ORDINAL_POSITION;
    """,
    "06_gold_zero_orphan_check.csv": """
        SELECT COUNT(*) AS Total_Gold_Reviews,
               SUM(CASE WHEN city_key IS NULL THEN 1 ELSE 0 END) AS Orphan_City_Keys,
               SUM(CASE WHEN source_key IS NULL THEN 1 ELSE 0 END) AS Orphan_Source_Keys
        FROM gold.fact_reviews;
    """,
    "07_semantic_city_kpis.csv": "SELECT * FROM semantic.vw_city_tourism_kpis;",
    "08_semantic_hotel_pricing.csv": "SELECT * FROM semantic.vw_hotel_pricing_vs_rating;"
}

for filename, sql in queries.items():
    df = pd.read_sql(sql, conn)
    df.to_csv(os.path.join(output_dir, filename), index=False, encoding="utf-8-sig")
    print(f"Exported: {filename} ({len(df)} rows)")

# 4. تصدير أكواد الـ Views وعلاقات الـ Joins والـ Lineage في ملف SQL واحد
lineage_sql = """
    SELECT s.name + '.' + v.name AS Full_View_Name, OBJECT_DEFINITION(v.object_id) AS SQL_Script
    FROM sys.views v
    INNER JOIN sys.schemas s ON v.schema_id = s.schema_id
    WHERE s.name IN ('gold', 'semantic')
    ORDER BY s.name, v.name;
"""
df_views = pd.read_sql(lineage_sql, conn)
sql_file_path = os.path.join(output_dir, "09_gold_and_semantic_lineage_joins.sql")
with open(sql_file_path, "w", encoding="utf-8") as f:
    for _, row in df_views.iterrows():
        f.write(f"-- ==========================================\n")
        f.write(f"-- OBJECT: {row['Full_View_Name']}\n")
        f.write(f"-- ==========================================\n")
        f.write(f"{row['SQL_Script']}\nGO\n\n")

print("Exported: 09_gold_and_semantic_lineage_joins.sql")
conn.close()
print("\nDone! All files are inside 'Project_Deliverables' folder.")