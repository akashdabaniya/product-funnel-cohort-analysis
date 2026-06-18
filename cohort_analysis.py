import sqlite3
import pandas as pd
import numpy as np

def generate_cohort_retention(db_path="analytics.db"):
    conn = sqlite3.connect(db_path)
    
    # We define "retention" as a user returning to do ANY event in subsequent months after signup
    query = """
    SELECT 
        u.user_id,
        u.signup_date,
        e.timestamp as event_date
    FROM users u
    JOIN events e ON u.user_id = e.user_id
    """
    df = pd.read_sql(query, conn)
    conn.close()

    # Convert to datetime
    df['signup_date'] = pd.to_datetime(df['signup_date'])
    df['event_date'] = pd.to_datetime(df['event_date'])

    # Create Cohort Month (Month of Signup)
    df['CohortMonth'] = df['signup_date'].dt.to_period('M')
    
    # Create Event Month (Month of Activity)
    df['EventMonth'] = df['event_date'].dt.to_period('M')
    
    # Drop duplicates so we just track IF a user was active in that month
    df_active = df[['user_id', 'CohortMonth', 'EventMonth']].drop_duplicates()

    # Calculate Cohort Index (Number of months since signup)
    def calculate_cohort_index(df):
        cohort_year = df['CohortMonth'].dt.year
        cohort_month = df['CohortMonth'].dt.month
        event_year = df['EventMonth'].dt.year
        event_month = df['EventMonth'].dt.month
        
        years_diff = event_year - cohort_year
        months_diff = event_month - cohort_month
        
        return years_diff * 12 + months_diff
        
    df_active['CohortIndex'] = calculate_cohort_index(df_active)

    # Group by CohortMonth and CohortIndex to get the number of unique active users
    cohort_data = df_active.groupby(['CohortMonth', 'CohortIndex'])['user_id'].nunique().reset_index()
    
    # Pivot into a Matrix
    cohort_pivot = cohort_data.pivot(index='CohortMonth', columns='CohortIndex', values='user_id')
    
    # Calculate Percentage Retention
    cohort_sizes = cohort_pivot.iloc[:, 0]
    retention_matrix = cohort_pivot.divide(cohort_sizes, axis=0) * 100
    
    return retention_matrix

if __name__ == "__main__":
    retention = generate_cohort_retention()
    print("\n--- Cohort Retention Matrix (%) ---")
    print(retention.round(1).fillna(''))
