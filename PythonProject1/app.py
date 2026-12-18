import re
import unicodedata
import altair as alt
import joblib
import numpy as np
import pandas as pd
from PIL import Image
import streamlit as st

try:
    import pyodbc
except ImportError:
    pyodbc = None

st.set_page_config(
    page_title="منصة تحليلات السياحة السعودية والذكاء الاصطناعي",
    page_icon="🇸🇦",
    layout="wide",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;600;700;800;900&display=swap');

    html, body, [class*="css"], .stApp, [data-testid="stAppViewContainer"], [data-testid="stMain"], [data-testid="stSidebar"] {
        font-family: 'Cairo', sans-serif !important;
        direction: rtl !important;
        text-align: right !important;
    }

    .stApp {
        background:
            radial-gradient(circle at 85% 15%, rgba(16, 185, 129, 0.16), transparent 42%),
            radial-gradient(circle at 15% 85%, rgba(212, 175, 55, 0.12), transparent 45%),
            linear-gradient(145deg, #061815 0%, #09241f 48%, #091728 100%) !important;
        color: #f1f5f9 !important;
    }

    .block-container {
        padding-top: 1.3rem;
        padding-bottom: 2.2rem;
    }

    header[data-testid="stHeader"] {
        background: transparent;
    }

    h1, h2, h3, h4, h5, h6, p, li,
    .stMarkdown, .stMarkdown p,
    label, [data-testid="stWidgetLabel"], [data-testid="stWidgetLabel"] * {
        direction: rtl !important;
        text-align: right !important;
        color: #f1f5f9 !important;
    }

    [data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] * {
        direction: rtl !important;
        text-align: right !important;
        color: #cbd5e1 !important;
    }

    input, textarea, select,
    .stTextArea textarea,
    .stTextInput input,
    [data-baseweb="select"] > div {
        color: #0f172a !important;
        background-color: #ffffff !important;
        direction: rtl !important;
        text-align: right !important;
    }

    [data-testid="stAlert"],
    [data-testid="stAlert"] > div,
    [data-testid="stAlertContainer"],
    [data-baseweb="notification"] {
        background-color: #0f2922 !important;
        border: 1px solid #34d399 !important;
        border-radius: 14px !important;
        color: #ffffff !important;
        direction: rtl !important;
        text-align: right !important;
    }

    [data-testid="stAlert"] *,
    [data-testid="stAlertContainer"] *,
    [data-baseweb="notification"] * {
        color: #f8fafc !important;
        background-color: transparent !important;
        font-size: 1.05rem !important;
        font-weight: 700 !important;
        direction: rtl !important;
        text-align: right !important;
    }

    .rtl-table-wrap {
        direction: rtl !important;
        text-align: right !important;
        width: 100%;
        overflow-x: auto;
        background: #09211d;
        border: 1px solid rgba(52, 211, 153, 0.28);
        border-radius: 16px;
        box-shadow: 0 12px 28px rgba(0, 0, 0, 0.28);
        margin-bottom: 14px;
    }

    table.rtl-dw-table {
        width: 100%;
        border-collapse: collapse;
        direction: rtl !important;
        text-align: right !important;
        font-size: 0.94rem;
    }

    table.rtl-dw-table thead th {
        background: #0c3b31;
        color: #fde68a !important;
        font-weight: 800;
        padding: 12px 14px;
        text-align: right !important;
        direction: rtl !important;
        border-bottom: 2px solid rgba(245, 198, 82, 0.35);
        white-space: nowrap;
    }

    table.rtl-dw-table tbody tr:nth-child(odd) td {
        background-color: #0a2420;
    }

    table.rtl-dw-table tbody tr:nth-child(even) td {
        background-color: #0e2d28;
    }

    table.rtl-dw-table tbody tr:hover td {
        background-color: #133e37;
    }

    table.rtl-dw-table tbody td {
        color: #e2e8f0 !important;
        padding: 10px 14px;
        text-align: right !important;
        direction: rtl !important;
        border-bottom: 1px solid rgba(148, 163, 184, 0.14);
        font-weight: 600;
    }

    table.rtl-dw-table tbody td.city-col {
        color: #ffffff !important;
        font-weight: 800;
    }

    @keyframes riseIn {
        0% { opacity: 0; transform: translateY(16px); }
        100% { opacity: 1; transform: translateY(0); }
    }

    .top-en-banner {
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 10px;
        direction: ltr !important;
        text-align: left !important;
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(245, 198, 82, 0.45);
        border-radius: 16px;
        padding: 12px 20px;
        margin-bottom: 18px;
        animation: riseIn 0.35s ease-out;
    }

    .top-en-banner .en-main {
        color: #f4d35e !important;
        font-weight: 800;
        font-size: 0.95rem;
        letter-spacing: 0.4px;
    }

    .top-en-banner .en-sub {
        color: #a7f3d0 !important;
        font-weight: 600;
        font-size: 0.85rem;
    }

    .eyebrow-tag {
        display: inline-block;
        background: linear-gradient(90deg, rgba(16, 185, 129, 0.25), rgba(245, 198, 82, 0.22));
        border: 1px solid rgba(245, 198, 82, 0.5);
        color: #fde68a !important;
        padding: 6px 16px;
        border-radius: 999px;
        font-size: 0.9rem;
        font-weight: 700;
        margin-bottom: 14px;
    }

    .main-headline {
        font-size: 2.85rem;
        font-weight: 900;
        line-height: 1.25;
        color: #ffffff !important;
        margin-bottom: 14px;
    }

    .main-headline span {
        background: linear-gradient(90deg, #34d399, #f5c652);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .sub-copy {
        font-size: 1.06rem;
        color: #e2e8f0 !important;
        line-height: 1.85;
        margin-bottom: 22px;
    }

    .pillar-card {
        background: rgba(15, 23, 42, 0.78);
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-top: 3px solid #34d399;
        border-radius: 18px;
        padding: 16px;
        height: 100%;
        transition: transform 0.2s ease, border-color 0.2s ease;
    }

    .pillar-card:hover {
        transform: translateY(-3px);
        border-top-color: #f5c652;
    }

    .pillar-title {
        font-size: 1.04rem;
        font-weight: 800;
        color: #ffffff !important;
        margin-bottom: 6px;
    }

    .pillar-desc {
        font-size: 0.9rem;
        color: #cbd5e1 !important;
        line-height: 1.65;
    }

    .banner-frame {
        border-radius: 22px;
        overflow: hidden;
        border: 1px solid rgba(245, 198, 82, 0.4);
        box-shadow: 0 20px 45px rgba(0, 0, 0, 0.5);
    }

    div.stButton > button {
        background: linear-gradient(90deg, #10b981 0%, #059669 55%, #d97706 100%) !important;
        color: #ffffff !important;
        border: none !important;
        border-radius: 14px !important;
        padding: 0.78rem 1.8rem !important;
        font-size: 1.08rem !important;
        font-weight: 800 !important;
        transition: transform 0.2s ease, filter 0.2s ease !important;
        box-shadow: 0 10px 26px rgba(16, 185, 129, 0.28) !important;
    }

    div.stButton > button:hover {
        transform: translateY(-2px) !important;
        filter: brightness(1.08) !important;
    }

    [data-testid="stMetric"] {
        background: rgba(15, 23, 42, 0.82) !important;
        border: 1px solid rgba(52, 211, 153, 0.35) !important;
        border-radius: 16px !important;
        padding: 16px 18px !important;
    }

    [data-testid="stMetricLabel"],
    [data-testid="stMetricLabel"] * {
        color: #e2e8f0 !important;
        font-size: 0.95rem !important;
        font-weight: 700 !important;
    }

    [data-testid="stMetricValue"],
    [data-testid="stMetricValue"] * {
        color: #f4d35e !important;
        font-size: 1.75rem !important;
        font-weight: 900 !important;
    }

    .stTabs [data-baseweb="tab-list"] {
        direction: rtl !important;
        gap: 10px;
        background: rgba(15, 23, 42, 0.82);
        padding: 8px;
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.12);
    }

    .stTabs [data-baseweb="tab"] {
        direction: rtl !important;
        border-radius: 10px !important;
        padding: 8px 18px !important;
        color: #e2e8f0 !important;
        background: rgba(255, 255, 255, 0.04) !important;
        font-weight: 700 !important;
    }

    .stTabs [data-baseweb="tab"] * {
        color: #e2e8f0 !important;
    }

    .stTabs [aria-selected="true"] {
        background: linear-gradient(90deg, #059669, #047857) !important;
        color: #ffffff !important;
    }

    .stTabs [aria-selected="true"] * {
        color: #ffffff !important;
    }

    .js-plotly-plot,
    .stVegaLiteChart,
    [data-testid="stVegaLiteChart"],
    [data-testid="stVegaLiteChart"] > div,
    [data-testid="stImage"] {
        direction: ltr !important;
    }
</style>
""", unsafe_allow_html=True)


@st.cache_data
def load_welcome_banner(path="welcome_banner.jpg"):
    return Image.open(path)


if "entered_dashboard" not in st.session_state:
    st.session_state.entered_dashboard = False

if not st.session_state.entered_dashboard:
    st.markdown("""
    <div class="top-en-banner">
        <span class="en-main">SAUDI TOURISM ANALYTICS • MULTIMODAL AI &amp; INTELLIGENT INSIGHTS</span>
        <span class="en-sub">Destinations • Sentiment • Visual Recognition</span>
    </div>
    """, unsafe_allow_html=True)

    col_right, col_left = st.columns([1.05, 1.15], gap="large")

    with col_left:
        st.markdown('<div class="banner-frame">', unsafe_allow_html=True)
        try:
            st.image(load_welcome_banner("welcome_banner.jpg"), width="stretch")
        except FileNotFoundError:
            st.info("ضعي صورة البانر في نفس الفولدر باسم welcome_banner.jpg")
        st.markdown('</div>', unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="eyebrow-tag">✦ تجربة سياحية ذكية • رؤية وذكاء اصطناعي</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="main-headline">المملكة كما لم تُرَ من قبل<br><span>بذكاءٍ يقرأ المكان والانطباع</span></div>',
            unsafe_allow_html=True
        )
        st.markdown(
            '<div class="sub-copy">استكشف الوجهات السعودية، اقرأ نبض آراء الزوار لحظياً، وتعرّف على المعالم السياحية بمجرد النظر إلى صورتها عبر تجربة تفاعلية صُممت خصيصاً للعرض المباشر.</div>',
            unsafe_allow_html=True
        )

        p_col1, p_col2, p_col3 = st.columns(3)
        with p_col1:
            st.markdown(
                '<div class="pillar-card"><div class="pillar-title">🗺️ نبض المدن</div><div class="pillar-desc">مقارنة فورية لجاذبية الوجهات ومستوى رضا الزوار.</div></div>',
                unsafe_allow_html=True
            )
        with p_col2:
            st.markdown(
                '<div class="pillar-card"><div class="pillar-title">💬 قراءة المشاعر</div><div class="pillar-desc">تحليل ذكي لتجارب المسافرين بدقة عالية.</div></div>',
                unsafe_allow_html=True
            )
        with p_col3:
            st.markdown(
                '<div class="pillar-card"><div class="pillar-title">📸 بصمة المعلم</div><div class="pillar-desc">تعرّف فوري على المعالم السياحية من الصور.</div></div>',
                unsafe_allow_html=True
            )

        st.write("")
        if st.button("← ابدأ الجولة التفاعلية", width="stretch"):
            st.session_state.entered_dashboard = True
            st.rerun()

    st.stop()


def get_connection():
    if pyodbc is None:
        return None
    conn_str = (
        "DRIVER={ODBC Driver 17 for SQL Server};"
        r"SERVER=DESKTOP-IDTRCIL\SQLEXPRESS;"
        "DATABASE=SaudiTourism_DW;"
        "Trusted_Connection=yes;"
    )
    return pyodbc.connect(conn_str, timeout=2)


CITY_AR_MAP = {
    "makkah": "مكة المكرمة",
    "mecca": "مكة المكرمة",
    "madinah": "المدينة المنورة",
    "medina": "المدينة المنورة",
    "riyadh": "الرياض",
    "jeddah": "جدة",
    "al khobar": "الخبر",
    "khobar": "الخبر",
    "dammam": "الدمام",
    "dhahran": "الظهران",
    "abha": "أبها",
    "taif": "الطائف",
    "alula": "العلا",
    "buraydah": "بريدة",
    "hail": "حائل",
    "jazan": "جازان",
    "jizan": "جازان",
    "tabuk": "تبوك",
    "khamis mushait": "خميس مشيط",
    "khamis mushayt": "خميس مشيط",
    "khamis mushay": "خميس مشيط",
    "khamis mush": "خميس مشيط",
    "khamis_mush": "خميس مشيط",
    "unayzah": "عنيزة",
    "al ahsa": "الأحساء",
    "al baha": "الباحة",
    "sharurah": "شرورة",
    "yanbu": "ينبع",
    "al hofuf": "الهفوف",
    "hofuf": "الهفوف",
    "king abdullah economic city": "مدينة الملك عبدالله الاقتصادية",
    "al hada": "الهدا",
    "ad dawadimi": "الدوادمي",
    "abhur al janubiyah": "أبحر الجنوبية",
    "al awali": "العوالي",
    "al wudayy": "الوضيحي",
    "turghush": "ترغش",
}

REGION_AR_MAP = {
    "other": "أخرى",
    "northern region": "المنطقة الشمالية",
    "central region": "المنطقة الوسطى",
    "western region": "المنطقة الغربية",
    "eastern region": "المنطقة الشرقية",
    "southern region": "المنطقة الجنوبية",
}

LANDMARK_AR_MAP = {
    "al faisaliah tower": "برج الفيصلية",
    "al masmak palace": "قصر المصمك",
    "al rahmah mosque": "مسجد الرحمة",
    "diriyah": "الدرعية",
    "hegra": "الحِجر",
    "ibrahim palace": "قصر إبراهيم",
    "ithra": "إثراء",
    "jabal alfil (elephant rock)": "صخرة الفيل",
    "jabal alfil": "صخرة الفيل",
    "elephant rock": "صخرة الفيل",
    "king abdullah financial district (kafd)": "مركز الملك عبدالله المالي (كافد)",
    "king abdullah financial district": "مركز الملك عبدالله المالي (كافد)",
    "kafd": "مركز الملك عبدالله المالي (كافد)",
    "riyadh water tower": "برج مياه الرياض",
    "the clock towers": "أبراج الساعة",
    "clock towers": "أبراج الساعة",
    "the kaaba": "الكعبة المشرفة",
    "kaaba": "الكعبة المشرفة",
    "kingdom centre": "برج المملكة",
    "kingdom tower": "برج المملكة",
    "maraya": "مرايا",
    "masjid al haram": "المسجد الحرام",
    "masjid an nabawi": "المسجد النبوي",
    "nassif house museum": "بيت نصيف التاريخي",
    "quba mosque": "مسجد قباء",
    "edge of the world": "حافة العالم",
}


def _clean_latin_key(val):
    s = str(val).strip()
    s_clean = re.sub(r"\s+show on map\s*$", "", s, flags=re.IGNORECASE).strip()
    decomposed = unicodedata.normalize("NFKD", s_clean)
    without_marks = "".join(ch for ch in decomposed if not unicodedata.combining(ch))
    key = without_marks.lower()
    for q in ["’", "‘", "`", "ʻ", "ʿ", "´", "ʹ", "ʼ", "'"]:
        key = key.replace(q, " ")
    key = key.replace("_", " ").replace("-", " ")
    key = re.sub(r"\s+", " ", key).strip()
    return s_clean, key


def normalize_city_ar(val):
    if pd.isna(val):
        return "غير محدد"
    s_clean, key = _clean_latin_key(val)
    return CITY_AR_MAP.get(key, s_clean if s_clean else "غير محدد")


def normalize_region_ar(val):
    if pd.isna(val):
        return "غير محدد"
    _, key = _clean_latin_key(val)
    return REGION_AR_MAP.get(key, str(val).strip())


def normalize_landmark_ar(val):
    if pd.isna(val):
        return "معلم غير محدد"
    s_clean, key = _clean_latin_key(val)
    return LANDMARK_AR_MAP.get(key, s_clean if s_clean else "معلم غير محدد")


def format_table_ar(df, preferred_order=None):
    col_map = {
        "city_name": "المدينة",
        "region": "المنطقة",
        "region_name": "المنطقة",
        "property_name": "اسم الوجهة",
        "property_type": "نوع الوجهة",
        "total_reviews": "إجمالي التقييمات",
        "tourism_place_reviews": "تقييمات المعالم السياحية",
        "tourism_reviews": "تقييمات المعالم السياحية",
        "hotel_reviews": "تقييمات الفنادق",
        "avg_rating_score": "متوسط التقييم",
        "avg_rating": "متوسط التقييم",
        "positive_reviews": "تقييمات إيجابية",
        "negative_reviews": "تقييمات سلبية أو محايدة",
        "positive_pct": "نسبة الإيجابية (%)",
        "total_listings": "عدد الفنادق",
        "hotel_count": "عدد الفنادق",
        "avg_price_sar": "متوسط السعر (ريال)",
        "min_price_sar": "أقل سعر (ريال)",
        "max_price_sar": "أعلى سعر (ريال)",
        "avg_listing_rating": "تقييم الإقامة",
        "review_count": "عدد التقييمات",
        "landmark_name": "اسم المعلم",
        "file_name": "اسم الملف",
    }
    rename_dict = {k: v for k, v in col_map.items() if k in df.columns}
    out = df.rename(columns=rename_dict).copy()

    if "المدينة" in out.columns:
        out["المدينة"] = out["المدينة"].apply(normalize_city_ar)
    if "المنطقة" in out.columns:
        out["المنطقة"] = out["المنطقة"].apply(normalize_region_ar)
    if "اسم المعلم" in out.columns:
        out["اسم المعلم"] = out["اسم المعلم"].apply(normalize_landmark_ar)
    if "نوع الوجهة" in out.columns:
        out["نوع الوجهة"] = out["نوع الوجهة"].replace({
            "Hotel": "فندق",
            "Tourism Place": "معلم سياحي",
        })

    if preferred_order:
        ordered = [c for c in preferred_order if c in out.columns]
        remaining = [c for c in out.columns if c not in ordered]
        out = out[ordered + remaining]
    return out


def _fmt_cell(val):
    if val is None or (isinstance(val, float) and np.isnan(val)) or str(val).strip().lower() in ("none", "nan"):
        return "—"
    if isinstance(val, (int, np.integer)):
        return f"{int(val):,}"
    if isinstance(val, (float, np.floating)):
        return f"{float(val):.2f}"
    return str(val)


def render_styled_table(df, max_rows=None):
    view_df = df.head(max_rows) if max_rows else df
    headers_html = "".join(f"<th>{col}</th>" for col in view_df.columns)
    rows_html = []
    for _, row in view_df.iterrows():
        cells = []
        for col in view_df.columns:
            cls = ' class="city-col"' if col in ("المدينة", "اسم الوجهة", "اسم المعلم") else ""
            cells.append(f"<td{cls}>{_fmt_cell(row[col])}</td>")
        rows_html.append(f"<tr>{''.join(cells)}</tr>")

    table_html = (
        f'<div class="rtl-table-wrap">'
        f'<table class="rtl-dw-table" dir="rtl">'
        f'<thead><tr>{headers_html}</tr></thead>'
        f'<tbody>{"".join(rows_html)}</tbody>'
        f'</table>'
        f'</div>'
    )
    st.markdown(table_html, unsafe_allow_html=True)


def render_city_sentiment_chart(df_kpis):
    top_cities = df_kpis.head(10).copy()
    top_cities["المدينة"] = top_cities["city_name"].apply(normalize_city_ar)
    city_order = top_cities["المدينة"].tolist()

    melted = top_cities.melt(
        id_vars=["المدينة"],
        value_vars=["positive_reviews", "negative_reviews"],
        var_name="الفئة",
        value_name="عدد التقييمات",
    )
    melted["الفئة"] = melted["الفئة"].replace({
        "positive_reviews": "تقييمات إيجابية",
        "negative_reviews": "تقييمات سلبية أو محايدة",
    })
    melted["عدد التقييمات"] = pd.to_numeric(melted["عدد التقييمات"], errors="coerce").fillna(0)

    chart = (
        alt.Chart(melted)
        .mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4)
        .encode(
            x=alt.X("المدينة:N", sort=city_order, title="المدينة", axis=alt.Axis(labelAngle=-25)),
            y=alt.Y("عدد التقييمات:Q", title="عدد التقييمات", scale=alt.Scale(zero=True)),
            color=alt.Color(
                "الفئة:N",
                title="نوع التقييم",
                scale=alt.Scale(
                    domain=["تقييمات إيجابية", "تقييمات سلبية أو محايدة"],
                    range=["#10b981", "#f4d35e"],
                ),
            ),
            tooltip=["المدينة:N", "الفئة:N", "عدد التقييمات:Q"],
        )
        .properties(height=360)
        .configure(background="#09211d")
        .configure_view(strokeOpacity=0, fill="#09211d")
        .configure_axis(
            labelColor="#e2e8f0",
            titleColor="#fde68a",
            gridColor="rgba(148, 163, 184, 0.16)",
            domainColor="rgba(245, 198, 82, 0.35)",
        )
        .configure_legend(
            labelColor="#e2e8f0",
            titleColor="#fde68a",
            orient="top",
        )
    )
    st.altair_chart(chart, width="stretch")


@st.cache_data
def load_semantic_data():
    conn = get_connection()
    if conn is not None:
        try:
            df_kpis = pd.read_sql("SELECT * FROM semantic.vw_city_tourism_kpis ORDER BY total_reviews DESC", conn)
            df_prices = pd.read_sql("SELECT * FROM semantic.vw_hotel_pricing_vs_rating ORDER BY avg_price_sar DESC", conn)
            df_props = pd.read_sql("""
                SELECT
                    city_name,
                    property_name,
                    property_type,
                    COUNT(review_id) AS review_count,
                    ROUND(AVG(CAST(rating_score AS FLOAT)), 2) AS avg_rating,
                    ROUND(100.0 * SUM(CASE WHEN sentiment_polarity > 0 THEN 1 ELSE 0 END) / COUNT(review_id), 1) AS positive_pct
                FROM semantic.vw_ai_nlp_dataset
                GROUP BY city_name, property_name, property_type
                HAVING COUNT(review_id) >= 3
                ORDER BY positive_pct DESC, review_count DESC
            """, conn)
            df_imgs = pd.read_sql("SELECT landmark_name, city_name, file_name, file_path FROM gold.dim_landmark_images", conn)
            return df_kpis, df_prices, df_props, df_imgs
        except Exception:
            pass

    df_kpis = pd.DataFrame({
        "city_name": ["Makkah", "Riyadh", "Jeddah", "Abha", "Al Madinah"],
        "region": ["Western Region", "Central Region", "Western Region", "Southern Region", "Western Region"],
        "total_reviews": [17084, 1646, 1003, 869, 446],
        "tourism_place_reviews": [0, 150, 14, 794, 296],
        "hotel_reviews": [17084, 1496, 989, 75, 150],
        "positive_reviews": [13735, 1160, 677, 394, 180],
        "negative_reviews": [1798, 102, 115, 133, 42],
        "positive_pct": [80.4, 70.5, 67.5, 45.3, 40.4],
        "avg_rating_score": [7.89, 7.65, 7.25, 7.68, 7.20],
    })
    df_prices = pd.DataFrame({
        "city_name": ["Abha", "Riyadh", "Jeddah", "Makkah"],
        "region": ["Southern Region", "Central Region", "Western Region", "Western Region"],
        "total_listings": [8, 20, 15, 25],
        "avg_price_sar": [677.5, 520.0, 440.0, 610.0],
        "min_price_sar": [179, 200, 160, 220],
        "max_price_sar": [1675, 1400, 1200, 1900],
        "avg_listing_rating": [6.48, 8.1, 7.8, 8.3],
    })
    df_props = pd.DataFrame({
        "city_name": ["Makkah", "Riyadh", "Jeddah", "Abha"],
        "property_name": ["فندق قريب من الحرم", "برج المملكة", "كورنيش جدة", "مرتفعات السودة"],
        "property_type": ["Hotel", "Tourism Place", "Tourism Place", "Tourism Place"],
        "review_count": [120, 85, 64, 52],
        "avg_rating": [8.6, 8.8, 8.2, 8.4],
        "positive_pct": [91.2, 89.4, 83.0, 80.5],
    })
    df_imgs = pd.DataFrame(columns=["landmark_name", "city_name", "file_name", "file_path"])
    return df_kpis, df_prices, df_props, df_imgs


@st.cache_resource
def load_models():
    nlp_model = joblib.load("saudi_tourism_sentiment_model.joblib")
    cv_model = joblib.load("saudi_landmark_cv_model.joblib")
    return nlp_model, cv_model


def extract_image_features(pil_img):
    img = pil_img.convert("RGB").resize((64, 64))
    arr = np.asarray(img, dtype=np.float32) / 255.0
    hist_r = np.histogram(arr[:, :, 0], bins=16, range=(0, 1))[0]
    hist_g = np.histogram(arr[:, :, 1], bins=16, range=(0, 1))[0]
    hist_b = np.histogram(arr[:, :, 2], bins=16, range=(0, 1))[0]
    grid = arr.reshape(8, 8, 8, 8, 3).mean(axis=(1, 3)).flatten()
    return np.concatenate([hist_r / hist_r.sum(), hist_g / hist_g.sum(), hist_b / hist_b.sum(), grid])


top_col1, top_col2 = st.columns([6, 1])
with top_col1:
    st.markdown(
        "<h1 style='text-align:right !important; direction:rtl !important; margin-bottom:4px;'>منصة تحليلات السياحة السعودية والذكاء الاصطناعي</h1>",
        unsafe_allow_html=True
    )
    st.caption("مؤشرات الوجهات • تحليل آراء الزوار • التعرف على المعالم بالصور")
with top_col2:
    if st.button("🏠 صفحة الترحيب"):
        st.session_state.entered_dashboard = False
        st.rerun()

df_kpis, df_prices, df_props, df_imgs = load_semantic_data()
nlp_model, cv_model = load_models()

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("إجمالي التقييمات النظيفة", f"{int(df_kpis['total_reviews'].sum()):,}")
col2.metric("المدن الرئيسية", f"{len(df_kpis)}")
col3.metric("صور المعالم السياحية", f"{len(df_imgs)}")
col4.metric("دقة نموذج النصوص", "78.44%")
col5.metric("دقة نموذج الصور", "50.00%")

tab1, tab2, tab3, tab4 = st.tabs([
    "📊 لوحة مؤشرات المدن",
    "🏨 نظام التوصية الذكي",
    "🤖 تحليل المشاعر",
    "🖼️ معرض المعالم والتعرف بالصور"
])

with tab1:
    st.subheader("مؤشرات السياحة والفنادق حسب المدينة")
    render_city_sentiment_chart(df_kpis)
    render_styled_table(
        format_table_ar(
            df_kpis,
            preferred_order=[
                "المدينة",
                "المنطقة",
                "إجمالي التقييمات",
                "تقييمات المعالم السياحية",
                "تقييمات الفنادق",
                "تقييمات إيجابية",
                "تقييمات سلبية أو محايدة",
                "نسبة الإيجابية (%)",
                "متوسط التقييم",
            ],
        )
    )

    st.subheader("مقارنة متوسط أسعار الفنادق والتقييمات (بالريال)")
    render_styled_table(
        format_table_ar(
            df_prices,
            preferred_order=[
                "المدينة",
                "المنطقة",
                "عدد الفنادق",
                "متوسط السعر (ريال)",
                "أقل سعر (ريال)",
                "أعلى سعر (ريال)",
                "تقييم الإقامة",
            ],
        ),
        max_rows=15,
    )

with tab2:
    st.subheader("اكتشف أفضل الفنادق والأماكن السياحية")
    city_options_ar = sorted(df_props["city_name"].apply(normalize_city_ar).unique())
    c1, c2 = st.columns(2)
    selected_city_ar = c1.selectbox("اختر المدينة:", city_options_ar)
    selected_type = c2.selectbox("نوع الوجهة:", ["الكل", "فندق", "معلم سياحي"])

    type_filter_map = {"فندق": "Hotel", "معلم سياحي": "Tourism Place"}
    props_ar = df_props.copy()
    props_ar["city_ar"] = props_ar["city_name"].apply(normalize_city_ar)
    filtered = props_ar[props_ar["city_ar"] == selected_city_ar].drop(columns=["city_ar"])
    if selected_type != "الكل":
        filtered = filtered[filtered["property_type"] == type_filter_map[selected_type]]

    render_styled_table(
        format_table_ar(
            filtered,
            preferred_order=[
                "اسم الوجهة",
                "نوع الوجهة",
                "المدينة",
                "عدد التقييمات",
                "متوسط التقييم",
                "نسبة الإيجابية (%)",
            ],
        ),
        max_rows=20,
    )

with tab3:
    st.subheader("اختبر نموذج تحليل مشاعر السياح")
    user_review = st.text_area("اكتب تقييم فندق أو مكان سياحي:", "الفندق نظيف جداً وقريب من الحرم والخدمة ممتازة")
    if st.button("تحليل التقييم"):
        pred = nlp_model.predict([user_review])[0]
        proba = nlp_model.predict_proba([user_review]).max() * 100
        if pred == "Positive":
            st.success(f"✅ التقييم إيجابي — نسبة الثقة: {proba:.1f}%")
        else:
            st.warning(f"⚠️ التقييم سلبي أو محايد — نسبة الثقة: {proba:.1f}%")

with tab4:
    st.subheader("استكشاف صور المعالم والتعرف عليها بالذكاء الاصطناعي")
    col_left, col_right = st.columns([1.2, 1])

    with col_left:
        st.markdown("**1️⃣ تصفح صور المعالم السياحية**")
        if df_imgs.empty:
            st.info("معرض الصور المحلي غير متاح في النسخة السحابية؛ يمكنك تجربة التعرف على الصور بالرفع مباشرة.")
        else:
            raw_landmarks = sorted(df_imgs["landmark_name"].unique())
            landmark_label_to_raw = {normalize_landmark_ar(name): name for name in raw_landmarks}
            chosen_landmark_ar = st.selectbox("اختر المعلم السياحي:", sorted(landmark_label_to_raw.keys()))
            chosen_landmark = landmark_label_to_raw[chosen_landmark_ar]
            landmark_rows = df_imgs[df_imgs["landmark_name"] == chosen_landmark]
            sub_imgs = landmark_rows.head(4)
            city_ar_lbl = normalize_city_ar(sub_imgs.iloc[0]["city_name"])
            st.info(f"المعلم: {chosen_landmark_ar} | المدينة: {city_ar_lbl} | عدد الصور المتاحة: {len(landmark_rows)}")
            img_cols = st.columns(2)
            for idx, (_, r) in enumerate(sub_imgs.iterrows()):
                img_cols[idx % 2].image(r["file_path"], caption=r["file_name"], width="stretch")

    with col_right:
        st.markdown("**2️⃣ ارفع صورة معلم سياحي للتعرف عليها**")
        uploaded = st.file_uploader("ارفع صورة:", type=["jpg", "jpeg", "png", "webp"])
        if uploaded is not None:
            pil_img = Image.open(uploaded)
            st.image(pil_img, caption="الصورة المرفوعة", width="stretch")
            feats = extract_image_features(pil_img).reshape(1, -1)
            pred_landmark = cv_model.predict(feats)[0]
            pred_landmark_ar = normalize_landmark_ar(pred_landmark)
            conf = cv_model.predict_proba(feats).max() * 100
            matched_rows = df_imgs[df_imgs["landmark_name"] == pred_landmark]
            city_match = normalize_city_ar(matched_rows["city_name"].iloc[0]) if not matched_rows.empty else "المملكة العربية السعودية"
            st.success(f"🏛️ المعلم المتوقع: {pred_landmark_ar} ({city_match}) — نسبة الثقة: {conf:.1f}%")
