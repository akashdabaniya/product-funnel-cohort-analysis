-- funnel_analysis.sql
-- This script demonstrates advanced SQL to build an end-to-end conversion funnel.

WITH FunnelSteps AS (
    SELECT 
        user_id,
        MIN(CASE WHEN event_name = 'page_view' THEN timestamp END) as view_time,
        MIN(CASE WHEN event_name = 'add_to_cart' THEN timestamp END) as cart_time,
        MIN(CASE WHEN event_name = 'checkout' THEN timestamp END) as checkout_time,
        MIN(CASE WHEN event_name = 'purchase' THEN timestamp END) as purchase_time
    FROM events
    GROUP BY user_id
),
FunnelCounts AS (
    SELECT
        COUNT(view_time) AS total_views,
        COUNT(cart_time) AS total_carts,
        COUNT(checkout_time) AS total_checkouts,
        COUNT(purchase_time) AS total_purchases
    FROM FunnelSteps
),
ConversionRates AS (
    SELECT
        total_views AS Step_1_Views,
        total_carts AS Step_2_Carts,
        ROUND((total_carts * 100.0) / total_views, 2) AS View_to_Cart_Rate,
        
        total_checkouts AS Step_3_Checkouts,
        ROUND((total_checkouts * 100.0) / NULLIF(total_carts, 0), 2) AS Cart_to_Checkout_Rate,
        
        total_purchases AS Step_4_Purchases,
        ROUND((total_purchases * 100.0) / NULLIF(total_checkouts, 0), 2) AS Checkout_to_Purchase_Rate,
        
        ROUND((total_purchases * 100.0) / total_views, 2) AS Overall_Conversion_Rate
    FROM FunnelCounts
)
SELECT * FROM ConversionRates;

-- Bonus: Window Function to calculate average time between cart and checkout per segment
WITH CartCheckoutTimes AS (
    SELECT 
        e.user_id,
        u.segment,
        e.timestamp as event_time,
        e.event_name,
        LEAD(e.timestamp) OVER (PARTITION BY e.user_id ORDER BY e.timestamp) as next_event_time,
        LEAD(e.event_name) OVER (PARTITION BY e.user_id ORDER BY e.timestamp) as next_event_name
    FROM events e
    JOIN users u ON e.user_id = u.user_id
    WHERE e.event_name IN ('add_to_cart', 'checkout')
)
SELECT 
    segment,
    COUNT(*) as total_transitions,
    -- SQLite JulianDay difference gives days, multiply by 24*60 for minutes
    ROUND(AVG((JULIANDAY(next_event_time) - JULIANDAY(event_time)) * 24 * 60), 2) as avg_minutes_cart_to_checkout
FROM CartCheckoutTimes
WHERE event_name = 'add_to_cart' AND next_event_name = 'checkout'
GROUP BY segment
ORDER BY avg_minutes_cart_to_checkout ASC;
