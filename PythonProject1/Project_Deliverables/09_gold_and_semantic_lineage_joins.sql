-- ==========================================
-- OBJECT: gold.dim_city
-- ==========================================

-----------------------------------------------------------------------
-- 1. Dimension: gold.dim_city
-----------------------------------------------------------------------
CREATE   VIEW gold.dim_city AS
WITH all_cities AS (
    SELECT DISTINCT city FROM silver.google_tourism_reviews
    UNION
    SELECT DISTINCT city FROM silver.lsahr_hotel_reviews
    UNION
    SELECT DISTINCT city FROM silver.booking_hotel_reviews
    UNION
    SELECT DISTINCT city FROM silver.hotel_listings
)
SELECT
    ROW_NUMBER() OVER (ORDER BY city) AS city_key,
    city AS city_name,
    N'Saudi Arabia' AS country,
    CASE
        WHEN city IN (N'Makkah', N'Jeddah', N'Madinah', N'Taif') THEN N'Western Region'
        WHEN city IN (N'Riyadh')                                 THEN N'Central Region'
        WHEN city IN (N'Dammam', N'Al Khobar')                   THEN N'Eastern Region'
        WHEN city IN (N'Abha')                                   THEN N'Southern Region'
        WHEN city IN (N'AlUla')                                  THEN N'Northern Region'
        ELSE N'Other'
    END AS region
FROM all_cities;

GO

-- ==========================================
-- OBJECT: gold.dim_landmark_images
-- ==========================================

-- 4. Gold Bridge / Dimension View for Landmark Images
CREATE   VIEW gold.dim_landmark_images AS
SELECT
    i.image_sk AS image_id,
    c.city_key,
    i.city AS city_name,
    i.landmark_name,
    i.file_name,
    i.file_path,
    i.file_size_kb
FROM silver.landmark_images i
LEFT JOIN gold.dim_city c ON i.city = c.city_name;

GO

-- ==========================================
-- OBJECT: gold.dim_property
-- ==========================================

-----------------------------------------------------------------------
-- 3. Dimension: gold.dim_property (Unified Hotels & Tourism Places)
-----------------------------------------------------------------------
CREATE   VIEW gold.dim_property AS
WITH all_props AS (
    SELECT DISTINCT place_name AS property_name, city AS city_name, N'Tourism Place' AS property_type, ISNULL(category, N'General') AS category
    FROM silver.google_tourism_reviews
    UNION
    SELECT DISTINCT hotel_name, city, N'Hotel', N'Accommodation'
    FROM silver.lsahr_hotel_reviews
    UNION
    SELECT DISTINCT hotel_name, city, N'Hotel', N'Accommodation'
    FROM silver.booking_hotel_reviews
    UNION
    SELECT DISTINCT hotel_name, city, N'Hotel', N'Accommodation'
    FROM silver.hotel_listings
)
SELECT
    ROW_NUMBER() OVER (ORDER BY property_type, city_name, property_name) AS property_key,
    property_name,
    city_name,
    property_type,
    category
FROM all_props;

GO

-- ==========================================
-- OBJECT: gold.dim_source
-- ==========================================

-----------------------------------------------------------------------
-- 2. Dimension: gold.dim_source
-----------------------------------------------------------------------
CREATE   VIEW gold.dim_source AS
SELECT 1 AS source_key, N'Google Tourism Reviews' AS source_name, N'Tourism Places' AS domain_type
UNION ALL
SELECT 2, N'LSAHR Hotel Reviews', N'Hotels'
UNION ALL
SELECT 3, N'Booking Hotel Reviews', N'Hotels'
UNION ALL
SELECT 4, N'Hotel Listings', N'Hotels';

GO

-- ==========================================
-- OBJECT: gold.fact_hotel_listings
-- ==========================================

-----------------------------------------------------------------------
-- 5. Fact: gold.fact_hotel_listings
-----------------------------------------------------------------------
CREATE   VIEW gold.fact_hotel_listings AS
SELECT
    h.listing_sk AS listing_id,
    c.city_key,
    p.property_key,
    4 AS source_key,
    h.price_sar,
    h.rating,
    h.number_of_ratings,
    h.room_type,
    h.beds,
    h.rating_title
FROM silver.hotel_listings h
LEFT JOIN gold.dim_city c ON h.city = c.city_name
LEFT JOIN gold.dim_property p ON h.hotel_name = p.property_name AND h.city = p.city_name AND p.property_type = N'Hotel';

GO

-- ==========================================
-- OBJECT: gold.fact_reviews
-- ==========================================

-----------------------------------------------------------------------
-- 4. Fact: gold.fact_reviews (Unified Reviews across 3 Sources)
-----------------------------------------------------------------------
CREATE   VIEW gold.fact_reviews AS
-- Google Tourism Reviews
SELECT
    CONCAT('G-', g.review_sk) AS review_id,
    c.city_key,
    p.property_key,
    1 AS source_key,
    CAST(NULL AS DATE) AS review_date,
    CAST(NULL AS DECIMAL(4,2)) AS rating_score,
    CASE
        WHEN g.overall_sentiment IN (N'إيجابي', 'Positive', '1') THEN 1
        WHEN g.overall_sentiment IN (N'سلبي', 'Negative', '-1')  THEN -1
        ELSE 0
    END AS sentiment_polarity,
    g.overall_sentiment AS sentiment_label,
    CAST(NULL AS NVARCHAR(100)) AS traveler_type,
    CAST(NULL AS NVARCHAR(100)) AS nationality,
    g.review_text
FROM silver.google_tourism_reviews g
LEFT JOIN gold.dim_city c ON g.city = c.city_name
LEFT JOIN gold.dim_property p ON g.place_name = p.property_name AND g.city = p.city_name AND p.property_type = N'Tourism Place'

UNION ALL

-- LSAHR Hotel Reviews
SELECT
    CONCAT('L-', l.review_sk) AS review_id,
    c.city_key,
    p.property_key,
    2 AS source_key,
    l.review_date,
    l.user_rating AS rating_score,
    l.polarity_score AS sentiment_polarity,
    CASE
        WHEN l.polarity_score > 0 THEN N'Positive'
        WHEN l.polarity_score < 0 THEN N'Negative'
        ELSE N'Neutral'
    END AS sentiment_label,
    l.traveler_type,
    l.nationality,
    l.review_text
FROM silver.lsahr_hotel_reviews l
LEFT JOIN gold.dim_city c ON l.city = c.city_name
LEFT JOIN gold.dim_property p ON l.hotel_name = p.property_name AND l.city = p.city_name AND p.property_type = N'Hotel'

UNION ALL

-- Booking Hotel Reviews
SELECT
    CONCAT('B-', b.review_sk) AS review_id,
    c.city_key,
    p.property_key,
    3 AS source_key,
    CAST(NULL AS DATE) AS review_date,
    b.score AS rating_score,
    CASE
        WHEN b.score >= 7.0 THEN 1
        WHEN b.score < 5.0  THEN -1
        ELSE 0
    END AS sentiment_polarity,
    CASE
        WHEN b.score >= 7.0 THEN N'Positive'
        WHEN b.score < 5.0  THEN N'Negative'
        ELSE N'Neutral'
    END AS sentiment_label,
    CAST(NULL AS NVARCHAR(100)) AS traveler_type,
    CAST(NULL AS NVARCHAR(100)) AS nationality,
    b.review_text
FROM silver.booking_hotel_reviews b
LEFT JOIN gold.dim_city c ON b.city = c.city_name
LEFT JOIN gold.dim_property p ON b.hotel_name = p.property_name AND b.city = p.city_name AND p.property_type = N'Hotel';

GO

-- ==========================================
-- OBJECT: semantic.vw_ai_nlp_dataset
-- ==========================================

-- 3. Clean AI / NLP Dataset View (لربط البايثون وموديل الـ AI مباشرة)
CREATE   VIEW semantic.vw_ai_nlp_dataset AS
SELECT
    f.review_id,
    c.city_name,
    c.region,
    p.property_name,
    p.property_type,
    s.source_name,
    f.rating_score,
    f.sentiment_polarity,
    f.sentiment_label,
    f.review_text
FROM gold.fact_reviews f
JOIN gold.dim_city c ON f.city_key = c.city_key
JOIN gold.dim_property p ON f.property_key = p.property_key
JOIN gold.dim_source s ON f.source_key = s.source_key
WHERE f.review_text IS NOT NULL AND LEN(TRIM(f.review_text)) > 3;

GO

-- ==========================================
-- OBJECT: semantic.vw_city_tourism_kpis
-- ==========================================

CREATE   VIEW semantic.vw_city_tourism_kpis AS
SELECT
    c.city_name,
    c.region,
    COUNT(f.review_id) AS total_reviews,
    SUM(CASE WHEN p.property_type = N'Tourism Place' THEN 1 ELSE 0 END) AS tourism_place_reviews,
    SUM(CASE WHEN p.property_type = N'Hotel' THEN 1 ELSE 0 END) AS hotel_reviews,
    ROUND(AVG(CAST(f.rating_score AS FLOAT)), 2) AS avg_rating_score,
    SUM(CASE WHEN f.sentiment_polarity > 0 THEN 1 ELSE 0 END) AS positive_reviews,
    SUM(CASE WHEN f.sentiment_polarity < 0 THEN 1 ELSE 0 END) AS negative_reviews,
    ROUND(
        100.0 * SUM(CASE WHEN f.sentiment_polarity > 0 THEN 1 ELSE 0 END) / NULLIF(COUNT(f.review_id), 0),
        1
    ) AS positive_pct
FROM gold.fact_reviews f
JOIN gold.dim_city c ON f.city_key = c.city_key
JOIN gold.dim_property p ON f.property_key = p.property_key
GROUP BY c.city_name, c.region
HAVING COUNT(f.review_id) >= 20;

GO

-- ==========================================
-- OBJECT: semantic.vw_hotel_pricing_vs_rating
-- ==========================================

-- 2. Hotel Pricing vs. Customer Rating by City
CREATE   VIEW semantic.vw_hotel_pricing_vs_rating AS
SELECT
    c.city_name,
    c.region,
    COUNT(l.listing_id) AS total_listings,
    ROUND(AVG(CAST(l.price_sar AS FLOAT)), 2) AS avg_price_sar,
    MIN(l.price_sar) AS min_price_sar,
    MAX(l.price_sar) AS max_price_sar,
    ROUND(AVG(CAST(l.rating AS FLOAT)), 2) AS avg_listing_rating
FROM gold.fact_hotel_listings l
JOIN gold.dim_city c ON l.city_key = c.city_key
WHERE l.price_sar IS NOT NULL
GROUP BY c.city_name, c.region;

GO

