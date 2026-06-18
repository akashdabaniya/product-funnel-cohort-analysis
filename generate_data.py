import sqlite3
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random

DB_NAME = "analytics.db"

def generate_mock_data():
    np.random.seed(42)
    random.seed(42)
    
    print("[*] Generating mock data...")
    
    # Generate Users
    num_users = 5000
    start_date = datetime(2024, 1, 1)
    
    users = []
    for user_id in range(1, num_users + 1):
        # Random signup date between Jan 1 and Dec 31
        days_offset = random.randint(0, 360)
        signup_date = start_date + timedelta(days=days_offset)
        segment = random.choice(['Organic', 'Paid Social', 'Direct', 'Referral'])
        users.append((user_id, signup_date.strftime('%Y-%m-%d'), segment))
        
    df_users = pd.DataFrame(users, columns=['user_id', 'signup_date', 'segment'])
    
    # Generate Events (Funnel)
    events = []
    event_id = 1
    
    for user_id, signup_date_str, _ in users:
        signup_date = datetime.strptime(signup_date_str, '%Y-%m-%d')
        
        # Everyone does a page view
        view_time = signup_date + timedelta(hours=random.randint(1, 48))
        events.append((event_id, user_id, 'page_view', view_time.strftime('%Y-%m-%d %H:%M:%S')))
        event_id += 1
        
        # 60% add to cart
        if random.random() < 0.60:
            cart_time = view_time + timedelta(minutes=random.randint(5, 120))
            events.append((event_id, user_id, 'add_to_cart', cart_time.strftime('%Y-%m-%d %H:%M:%S')))
            event_id += 1
            
            # 40% of those who added to cart proceed to checkout
            if random.random() < 0.40:
                checkout_time = cart_time + timedelta(minutes=random.randint(1, 15))
                events.append((event_id, user_id, 'checkout', checkout_time.strftime('%Y-%m-%d %H:%M:%S')))
                event_id += 1
                
                # 80% of those who checkout actually purchase
                if random.random() < 0.80:
                    purchase_time = checkout_time + timedelta(minutes=random.randint(1, 5))
                    events.append((event_id, user_id, 'purchase', purchase_time.strftime('%Y-%m-%d %H:%M:%S')))
                    event_id += 1

    df_events = pd.DataFrame(events, columns=['event_id', 'user_id', 'event_name', 'timestamp'])
    
    # Generate A/B Test Data (Testing a new checkout flow)
    # We will grab all users and randomly assign them
    ab_data = []
    for user_id in range(1, num_users + 1):
        variant = random.choice(['control', 'variant'])
        # Variant has a slightly higher conversion rate (true probability)
        base_conversion = 0.15
        if variant == 'variant':
            conversion = 1 if random.random() < (base_conversion + 0.04) else 0 # 4% absolute lift
        else:
            conversion = 1 if random.random() < base_conversion else 0
            
        ab_data.append((user_id, variant, conversion))
        
    df_ab = pd.DataFrame(ab_data, columns=['user_id', 'variant', 'converted'])
    
    # Save to SQLite Database
    conn = sqlite3.connect(DB_NAME)
    df_users.to_sql('users', conn, if_exists='replace', index=False)
    df_events.to_sql('events', conn, if_exists='replace', index=False)
    df_ab.to_sql('ab_test', conn, if_exists='replace', index=False)
    conn.close()
    
    print(f"[+] Successfully created {DB_NAME} with {len(df_users)} users and {len(df_events)} events.")

if __name__ == "__main__":
    generate_mock_data()
