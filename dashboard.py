import streamlit as st
import pandas as pd
import sqlite3
import plotly.express as px
import matplotlib.pyplot as plt
import seaborn as sns
from cohort_analysis import generate_cohort_retention
from statistics_ab import run_ab_test

st.set_page_config(page_title="Product Analytics Dashboard", layout="wide")
st.title("📊 Product Funnel & Cohort Analysis")
st.markdown("Analyzing user event data, cohort retention, and evaluating A/B test statistical significance.")

tab1, tab2, tab3 = st.tabs(["Conversion Funnel", "Cohort Retention", "A/B Testing (Statistics)"])

# --- TAB 1: FUNNEL ANALYSIS ---
with tab1:
    st.header("End-to-End Conversion Funnel")
    st.markdown("Constructed using **SQL CTEs and Joins** directly from the raw event logs.")
    
    conn = sqlite3.connect("analytics.db")
    with open("funnel_analysis.sql", "r") as f:
        sql_script = f.read()
    
    # We'll run a slightly simpler query just for the visualization of the funnel
    query = """
    WITH FunnelSteps AS (
        SELECT 
            user_id,
            MIN(CASE WHEN event_name = 'page_view' THEN timestamp END) as view_time,
            MIN(CASE WHEN event_name = 'add_to_cart' THEN timestamp END) as cart_time,
            MIN(CASE WHEN event_name = 'checkout' THEN timestamp END) as checkout_time,
            MIN(CASE WHEN event_name = 'purchase' THEN timestamp END) as purchase_time
        FROM events
        GROUP BY user_id
    )
    SELECT
        COUNT(view_time) AS "Page Views",
        COUNT(cart_time) AS "Added to Cart",
        COUNT(checkout_time) AS "Checkout",
        COUNT(purchase_time) AS "Purchases"
    FROM FunnelSteps
    """
    funnel_df = pd.read_sql(query, conn)
    conn.close()
    
    if not funnel_df.empty:
        # Reshape for plotly
        stages = list(funnel_df.columns)
        values = list(funnel_df.iloc[0])
        
        funnel_plot_df = pd.DataFrame(dict(number=values, stage=stages))
        
        fig = px.funnel(funnel_plot_df, x='number', y='stage', title='E-commerce Conversion Funnel')
        st.plotly_chart(fig, use_container_width=True)
        
        st.subheader("Raw SQL Conversion Rates")
        st.dataframe(funnel_df)
    else:
        st.warning("Please generate data first by running `python generate_data.py`")

# --- TAB 2: COHORT RETENTION ---
with tab2:
    st.header("Cohort-Based Retention Analysis")
    st.markdown("Evaluated cohort-based retention data to uncover churn patterns and long-term engagement trends.")
    
    try:
        retention_matrix = generate_cohort_retention()
        
        fig, ax = plt.subplots(figsize=(12, 8))
        sns.heatmap(retention_matrix, annot=True, fmt='.1f', cmap='Blues', 
                    vmin=0.0, vmax=100.0, ax=ax, cbar_kws={'label': 'Retention Rate %'})
        ax.set_title('User Retention by Cohort Month')
        ax.set_xlabel('Months Since Signup (Cohort Index)')
        ax.set_ylabel('Cohort (Signup Month)')
        st.pyplot(fig)
        
    except Exception as e:
        st.error(f"Could not load cohort data: {e}")

# --- TAB 3: A/B TESTING ---
with tab3:
    st.header("Hypothesis Testing & Confidence Intervals")
    st.markdown("Assessing the impact of product changes on key business metrics (Checkout Variant vs Control).")
    
    try:
        summary, z_stat, p_val = run_ab_test()
        
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Control Conversion Rate", f"{summary.loc['control', 'conversion_rate']*100:.2f}%")
            st.metric("Variant Conversion Rate", f"{summary.loc['variant', 'conversion_rate']*100:.2f}%")
        
        with col2:
            st.metric("Z-Statistic", f"{z_stat:.4f}")
            p_val_display = f"{p_val:.5f}" if p_val >= 0.0001 else "< 0.0001"
            st.metric("P-Value", p_val_display)
            
        st.subheader("Statistical Conclusion")
        if p_val < 0.05:
            st.success("**Statistically Significant (p < 0.05)**. We reject the null hypothesis. The Variant checkout flow confidently increases conversion rates.")
        else:
            st.warning("**Not Statistically Significant (p >= 0.05)**. We fail to reject the null hypothesis. The difference may be due to random chance.")
            
        st.dataframe(summary[['total_users', 'conversions', 'conversion_rate', 'ci_lower_95', 'ci_upper_95']])
        
    except Exception as e:
        st.error(f"Could not load A/B test data: {e}")
