import sqlite3
import pandas as pd
import math

def run_ab_test(db_path="analytics.db"):
    conn = sqlite3.connect(db_path)
    df = pd.read_sql("SELECT variant, converted FROM ab_test", conn)
    conn.close()

    summary = df.groupby('variant')['converted'].agg(['count', 'sum']).rename(columns={'count': 'total_users', 'sum': 'conversions'})
    summary['conversion_rate'] = summary['conversions'] / summary['total_users']
    
    # Pure Python Z-Test Calculation
    c_conv = summary.loc['control', 'conversions']
    c_tot = summary.loc['control', 'total_users']
    v_conv = summary.loc['variant', 'conversions']
    v_tot = summary.loc['variant', 'total_users']
    
    p_c = c_conv / c_tot
    p_v = v_conv / v_tot
    p_pool = (c_conv + v_conv) / (c_tot + v_tot)
    
    se = math.sqrt(p_pool * (1 - p_pool) * (1/c_tot + 1/v_tot))
    z_stat = (p_v - p_c) / se
    
    # Approximate p-value for two-tailed test using erfc
    p_val = math.erfc(abs(z_stat) / math.sqrt(2))
    
    # 95% Confidence Intervals (Z = 1.96)
    z_crit = 1.96
    summary['ci_lower_95'] = summary['conversion_rate'] - z_crit * (summary['conversion_rate'] * (1 - summary['conversion_rate']) / summary['total_users']).apply(math.sqrt)
    summary['ci_upper_95'] = summary['conversion_rate'] + z_crit * (summary['conversion_rate'] * (1 - summary['conversion_rate']) / summary['total_users']).apply(math.sqrt)
    
    # Output Results
    print("\n--- A/B Test Summary ---")
    print(summary.to_string())
    print("\n--- Statistical Significance ---")
    print(f"Z-Statistic: {z_stat:.4f}")
    print(f"P-Value:     {p_val:.4f}")
    
    if p_val < 0.05:
        print("\nResult: The difference in conversion rates is STATISTICALLY SIGNIFICANT (p < 0.05).")
    else:
        print("\nResult: The difference is NOT statistically significant (p >= 0.05).")
        
    return summary, z_stat, p_val

if __name__ == "__main__":
    run_ab_test()
