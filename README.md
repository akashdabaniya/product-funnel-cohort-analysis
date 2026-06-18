# Product Funnel & Cohort Analysis

This project represents an end-to-end data analytics workflow for a digital product (e-commerce/SaaS). It combines robust SQL data transformations, advanced Pandas DataFrame manipulations, statistical hypothesis testing, and an interactive Streamlit dashboard.

**Tech Stack**: Python, SQL, Pandas, Statistics, Streamlit, Plotly

## 🌟 Key Analytical Features

1. **Conversion Funnels (SQL)**
   - Utilizes advanced SQL querying (`CTEs`, `Window Functions`, `Joins`) to extract multi-step user journeys from raw event logs.
   - Calculates drop-off rates at every critical step: *Page View -> Add to Cart -> Checkout -> Purchase*.
   - Uses `LEAD()` window functions to calculate the exact time (in minutes) users take to transition between funnel steps, broken down by marketing segments.

2. **Cohort-Based Retention (Pandas)**
   - Uncovers long-term engagement trends by grouping users into cohorts based on their initial signup month.
   - Leverages Pandas DataFrame pivoting to calculate and visualize a beautiful percentage-based retention heatmap across subsequent months.

3. **A/B Testing & Statistics (SciPy)**
   - Rigorously evaluates the impact of product changes (e.g., a new checkout flow variant) on key business metrics.
   - Uses two-proportion Z-Tests to calculate statistical significance (P-Values).
   - Generates 95% Confidence Intervals to provide actionable boundaries for decision-making.

4. **Interactive Dashboard (Streamlit)**
   - Summarizes all complex analytical insights through a clean, interactive, data-driven visual web app.

## 🚀 How to Run Locally

### 1. Install Dependencies
Ensure you have Python 3 installed, then install the required libraries:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Generate the Dataset
Run the data generator to seed the local SQLite database (`analytics.db`) with thousands of realistic user events, cohorts, and A/B test results:
```bash
python generate_data.py
```

### 3. Launch the Dashboard
Start the interactive Streamlit web application:
```bash
streamlit run dashboard.py
```
This will open a local web server (typically on `http://localhost:8501`) where you can visually explore the conversion funnels, retention heatmaps, and statistical testing results!
