-- =============================================================================
-- Customer Shopping Behavior Analytics — SQL Queries
-- Source table: transactions (3,900 rows, 1 row per customer)
-- Run on the SQLite database: data/shopping.db
-- =============================================================================
-- NOTE on the data model:
-- This dataset contains ONE row per customer (a customer-level snapshot), not
-- one row per order. "Repeat purchase" behavior is therefore derived from the
-- `previous_purchases` and `frequency_of_purchases` columns, not from counting
-- multiple transactions per customer. "Time" is captured at the season level
-- (no actual order date), so we report seasonal trends rather than monthly.
-- =============================================================================


-- =============================================================================
-- 1. CUSTOMER SEGMENTATION
-- =============================================================================
-- Goal: Group customers into actionable segments by age + spend behavior.
-- Approach: Build age buckets and spend tiers, then cross-tabulate.

-- 1a. Age-band segmentation with spend metrics
SELECT
    CASE
        WHEN age < 25 THEN '1. Under 25'
        WHEN age < 35 THEN '2. 25-34'
        WHEN age < 45 THEN '3. 35-44'
        WHEN age < 55 THEN '4. 45-54'
        WHEN age < 65 THEN '5. 55-64'
        ELSE              '6. 65+'
    END AS age_band,
    COUNT(*)                                           AS customers,
    ROUND(AVG(purchase_amount_usd), 2)                 AS avg_spend,
    ROUND(AVG(previous_purchases), 1)                  AS avg_prior_purchases,
    ROUND(AVG(review_rating), 2)                       AS avg_rating,
    SUM(subscription_status)                           AS subscribers
FROM transactions
GROUP BY age_band
ORDER BY age_band;


-- 1b. Subscriber vs non-subscriber comparison (high-value segment lens)
SELECT
    CASE WHEN subscription_status = 1 THEN 'Subscriber' ELSE 'Non-subscriber' END AS segment,
    COUNT(*)                                           AS customers,
    ROUND(AVG(purchase_amount_usd), 2)                 AS avg_order_value,
    ROUND(AVG(previous_purchases), 1)                  AS avg_prior_purchases,
    SUM(purchase_amount_usd)                           AS total_revenue,
    ROUND(100.0 * SUM(discount_applied) / COUNT(*), 1) AS discount_usage_pct
FROM transactions
GROUP BY subscription_status
ORDER BY segment;


-- 1c. Gender × spend-tier matrix
WITH spend_tier AS (
    SELECT
        *,
        CASE
            WHEN purchase_amount_usd < 40  THEN 'Low (<$40)'
            WHEN purchase_amount_usd < 70  THEN 'Mid ($40-69)'
            ELSE                                'High ($70+)'
        END AS tier
    FROM transactions
)
SELECT
    gender,
    tier,
    COUNT(*)                            AS customers,
    ROUND(AVG(purchase_amount_usd), 2)  AS avg_spend
FROM spend_tier
GROUP BY gender, tier
ORDER BY gender, tier;


-- =============================================================================
-- 2. PRODUCT PREFERENCES
-- =============================================================================
-- Goal: Identify best-selling items and how preferences vary by segment.

-- 2a. Top 10 items overall
SELECT
    item_purchased,
    category,
    COUNT(*)                            AS units_sold,
    SUM(purchase_amount_usd)            AS total_revenue,
    ROUND(AVG(purchase_amount_usd), 2)  AS avg_price
FROM transactions
GROUP BY item_purchased, category
ORDER BY units_sold DESC
LIMIT 10;


-- 2b. Top item per category (using window function)
WITH ranked_items AS (
    SELECT
        category,
        item_purchased,
        COUNT(*)                                                              AS units_sold,
        SUM(purchase_amount_usd)                                              AS revenue,
        RANK() OVER (PARTITION BY category ORDER BY COUNT(*) DESC)            AS rnk
    FROM transactions
    GROUP BY category, item_purchased
)
SELECT category, item_purchased, units_sold, revenue
FROM ranked_items
WHERE rnk = 1
ORDER BY revenue DESC;


-- 2c. Preferences by gender (top 5 items per gender)
WITH gender_items AS (
    SELECT
        gender,
        item_purchased,
        COUNT(*) AS units,
        RANK() OVER (PARTITION BY gender ORDER BY COUNT(*) DESC) AS rnk
    FROM transactions
    GROUP BY gender, item_purchased
)
SELECT gender, item_purchased, units
FROM gender_items
WHERE rnk <= 5
ORDER BY gender, units DESC;


-- =============================================================================
-- 3. SEASONAL SALES TRENDS  (no order_date in source -> seasonal granularity)
-- =============================================================================
-- Goal: Track revenue, volume, and AOV across the four seasons.

-- 3a. Total sales by season
SELECT
    season,
    COUNT(*)                            AS orders,
    SUM(purchase_amount_usd)            AS total_revenue,
    ROUND(AVG(purchase_amount_usd), 2)  AS avg_order_value
FROM transactions
GROUP BY season
ORDER BY total_revenue DESC;


-- 3b. Season × category revenue (for stacked-bar visualization)
SELECT
    season,
    category,
    COUNT(*)                            AS orders,
    SUM(purchase_amount_usd)            AS revenue
FROM transactions
GROUP BY season, category
ORDER BY season, revenue DESC;


-- =============================================================================
-- 4. REPEAT PURCHASE BEHAVIOR
-- =============================================================================
-- Goal: Understand customer loyalty / retention via prior purchase counts
-- and stated purchase frequency.

-- 4a. Distribution of customers by prior purchase count (loyalty buckets)
SELECT
    CASE
        WHEN previous_purchases = 0           THEN '0. New (0)'
        WHEN previous_purchases BETWEEN 1 AND 10 THEN '1. Low (1-10)'
        WHEN previous_purchases BETWEEN 11 AND 25 THEN '2. Medium (11-25)'
        WHEN previous_purchases BETWEEN 26 AND 40 THEN '3. High (26-40)'
        ELSE                                       '4. VIP (40+)'
    END AS loyalty_tier,
    COUNT(*)                            AS customers,
    ROUND(AVG(purchase_amount_usd), 2)  AS avg_spend,
    SUM(purchase_amount_usd)            AS total_revenue
FROM transactions
GROUP BY loyalty_tier
ORDER BY loyalty_tier;


-- 4b. Stated purchase frequency vs actual prior purchases
SELECT
    frequency_of_purchases,
    COUNT(*)                            AS customers,
    ROUND(AVG(previous_purchases), 1)   AS avg_prior_purchases,
    ROUND(AVG(purchase_amount_usd), 2)  AS avg_spend
FROM transactions
GROUP BY frequency_of_purchases
ORDER BY avg_prior_purchases DESC;


-- 4c. Subscription status as loyalty signal
SELECT
    CASE WHEN subscription_status = 1 THEN 'Subscriber' ELSE 'Non-subscriber' END AS segment,
    ROUND(AVG(previous_purchases), 1)   AS avg_prior_purchases,
    ROUND(AVG(review_rating), 2)        AS avg_rating
FROM transactions
GROUP BY subscription_status;


-- =============================================================================
-- 5. TOP CATEGORIES
-- =============================================================================

-- 5a. Category leaderboard with share of revenue
WITH cat_totals AS (
    SELECT
        category,
        COUNT(*)                            AS orders,
        SUM(purchase_amount_usd)            AS revenue,
        ROUND(AVG(purchase_amount_usd), 2)  AS aov
    FROM transactions
    GROUP BY category
)
SELECT
    category,
    orders,
    revenue,
    aov,
    ROUND(100.0 * revenue / SUM(revenue) OVER (), 1) AS revenue_share_pct
FROM cat_totals
ORDER BY revenue DESC;


-- 5b. Category performance by gender (do men and women buy different things?)
SELECT
    category,
    gender,
    COUNT(*)                  AS orders,
    SUM(purchase_amount_usd)  AS revenue
FROM transactions
GROUP BY category, gender
ORDER BY category, gender;


-- =============================================================================
-- 6. AVERAGE ORDER VALUE (AOV)
-- =============================================================================
-- Goal: AOV across multiple cuts to see what drives basket size.

-- 6a. Overall AOV + spread
SELECT
    COUNT(*)                                          AS orders,
    ROUND(AVG(purchase_amount_usd), 2)                AS avg_order_value,
    MIN(purchase_amount_usd)                          AS min_order,
    MAX(purchase_amount_usd)                          AS max_order
FROM transactions;


-- 6b. AOV by category
SELECT
    category,
    ROUND(AVG(purchase_amount_usd), 2) AS aov,
    COUNT(*)                            AS orders
FROM transactions
GROUP BY category
ORDER BY aov DESC;


-- 6c. AOV: discount applied vs not (does discounting cannibalize basket size?)
SELECT
    CASE WHEN discount_applied = 1 THEN 'Discount used' ELSE 'No discount' END AS group_,
    COUNT(*)                            AS orders,
    ROUND(AVG(purchase_amount_usd), 2)  AS aov,
    SUM(purchase_amount_usd)            AS revenue
FROM transactions
GROUP BY discount_applied;


-- 6d. AOV by payment method
SELECT
    payment_method,
    COUNT(*)                            AS orders,
    ROUND(AVG(purchase_amount_usd), 2)  AS aov
FROM transactions
GROUP BY payment_method
ORDER BY aov DESC;


-- 6e. AOV by shipping type (premium shipping = bigger baskets?)
SELECT
    shipping_type,
    COUNT(*)                            AS orders,
    ROUND(AVG(purchase_amount_usd), 2)  AS aov
FROM transactions
GROUP BY shipping_type
ORDER BY aov DESC;
