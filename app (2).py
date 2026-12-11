
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# Page configuration
st.set_page_config(
    page_title="Sales Performance Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Load dataset
@st.cache_data
def load_data():
    # Reading from the cleaned sales file path
    # Make sure this file exists on your GitHub or local directory structure when deploying
    try:
        df = pd.read_csv("cleaned_sales.csv")
    except:
        df = pd.read_csv("https://raw.githubusercontent.com/datasets/master/placeholder.csv") # fallback or replace with your link
    
    # Ensure datetime parsing
    df['Order Date'] = pd.to_datetime(df['Order Date'])
    df['Ship Date'] = pd.to_datetime(df['Ship Date'])
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Error loading dataset: {e}")
    st.stop()

# Sidebar Filters
st.sidebar.header("Dashboard Filters 🔍")

# Date Range Filter
min_date = df['Order Date'].min().to_pydatetime()
max_date = df['Order Date'].max().to_pydatetime()
start_date, end_date = st.sidebar.slider(
    "Select Order Date Range",
    min_value=min_date,
    max_value=max_date,
    value=(min_date, max_date)
)

# Categorical Filters
categories = ["All"] + list(df['Category'].unique())
selected_category = st.sidebar.selectbox("Select Product Category", categories)

regions = ["All"] + list(df['Region'].unique())
selected_region = st.sidebar.selectbox("Select Region", regions)

# Filter Data
filtered_df = df[
    (df['Order Date'] >= pd.to_datetime(start_date)) &
    (df['Order Date'] <= pd.to_datetime(end_date))
]

if selected_category != "All":
    filtered_df = filtered_df[filtered_df['Category'] == selected_category]

if selected_region != "All":
    filtered_df = filtered_df[filtered_df['Region'] == selected_region]

# Main Title
st.title("📊 Sales Performance & Metrics Dashboard")
st.markdown("---")

# Top-Level KPIs
total_sales = filtered_df['Sales'].sum()
total_orders = filtered_df['Order ID'].nunique()
unique_customers = filtered_df['Customer ID'].nunique()
average_order_val = total_sales / total_orders if total_orders > 0 else 0

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric(label="💰 Total Sales", value=f"${total_sales:,.2f}")
with col2:
    st.metric(label="📦 Total Orders", value=f"{total_orders:,}")
with col3:
    st.metric(label="👥 Unique Customers", value=f"{unique_customers:,}")
with col4:
    st.metric(label="📈 Avg Order Value", value=f"${average_order_val:,.2f}")

st.markdown("---")

# Main Layout (Tabs)
tab1, tab2, tab3 = st.tabs(["📈 Sales Trends", "🛍️ Product & Category Insights", "🗺️ Geography & Logistics"])

with tab1:
    st.subheader("Monthly Sales Trend Analysis")
    monthly_sales = filtered_df.groupby('Year-Month', as_index=False)['Sales'].sum()
    fig_trend = px.line(
        monthly_sales, 
        x='Year-Month', 
        y='Sales', 
        markers=True,
        title="Sales Over Time (Filtered)",
        color_discrete_sequence=["#1f77b4"]
    )
    st.plotly_chart(fig_trend, use_container_width=True)

with tab2:
    col_left, col_right = st.columns(2)
    
    with col_left:
        st.subheader("Sales by Category")
        cat_sales = filtered_df.groupby('Category', as_index=False)['Sales'].sum()
        fig_pie = px.pie(
            cat_sales, 
            names='Category', 
            values='Sales', 
            hole=0.45,
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        st.plotly_chart(fig_pie, use_container_width=True)
        
    with col_right:
        st.subheader("Top 10 Sub-Categories")
        subcat_sales = filtered_df.groupby('Sub-Category', as_index=False)['Sales'].sum().nlargest(10, 'Sales')
        fig_sub = px.bar(
            subcat_sales, 
            x='Sales', 
            y='Sub-Category', 
            orientation='h',
            color='Sales',
            color_continuous_scale='Blues'
        )
        st.plotly_chart(fig_sub, use_container_width=True)

with tab3:
    col_geo, col_ship = st.columns(2)
    
    with col_geo:
        st.subheader("Sales by Region")
        region_sales = filtered_df.groupby('Region', as_index=False)['Sales'].sum().sort_values('Sales', ascending=False)
        fig_reg = px.bar(
            region_sales, 
            x='Region', 
            y='Sales', 
            color='Region',
            color_discrete_sequence=px.colors.qualitative.Safe
        )
        st.plotly_chart(fig_reg, use_container_width=True)
        
    with col_ship:
        st.subheader("Average Shipping Duration (Days)")
        ship_days = filtered_df.groupby('Ship Mode', as_index=False)['Shipping Days'].mean()
        fig_ship = px.bar(
            ship_days, 
            x='Ship Mode', 
            y='Shipping Days', 
            color='Ship Mode',
            color_discrete_sequence=px.colors.qualitative.Set2
        )
        st.plotly_chart(fig_ship, use_container_width=True)
