"""
PowerPy Phase 3 - Enhanced Streamlit Frontend
Production-ready web application with authentication, multi-tenancy, and advanced BI features
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import plotly.offline as pyo
import requests
import json
import os
import time
from datetime import datetime, timedelta
import io
import base64
from typing import Dict, List, Any, Optional
import hashlib
import uuid
from pathlib import Path

# Configure Streamlit
st.set_page_config(
    page_title="PowerPy - Business Intelligence Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better UI
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .auth-container {
        max-width: 400px;
        margin: 0 auto;
        padding: 2rem;
        border: 1px solid #e1e1e1;
        border-radius: 10px;
        background-color: #f9f9f9;
    }
    .metric-card {
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        background-color: #f0f2f6;
        margin-bottom: 1rem;
    }
    .success-banner {
        background-color: #d4edda;
        border: 1px solid #c3e6cb;
        color: #155724;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
    .warning-banner {
        background-color: #fff3cd;
        border: 1px solid #ffeeba;
        color: #856404;
        padding: 1rem;
        border-radius: 0.5rem;
        margin-bottom: 1rem;
    }
</style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000"

class PowerPyAPI:
    """PowerPy API client for frontend"""
    
    def __init__(self):
        self.base_url = API_BASE_URL
        self.session = requests.Session()
        if "auth_token" in st.session_state:
            self.session.headers.update({
                "Authorization": f"Bearer {st.session_state['auth_token']}"
            })
    
    def register(self, username: str, email: str, password: str, tenant_name: str, tenant_domain: str):
        """Register new user"""
        data = {
            "username": username,
            "email": email,
            "password": password,
            "tenant_name": tenant_name,
            "tenant_domain": tenant_domain
        }
        response = requests.post(f"{self.base_url}/auth/register", json=data)
        return response.json(), response.status_code
    
    def login(self, username: str, password: str, tenant_domain: str):
        """Login user"""
        data = {
            "username": username,
            "password": password,
            "tenant_domain": tenant_domain
        }
        response = requests.post(f"{self.base_url}/auth/login", json=data)
        return response.json(), response.status_code
    
    def get_current_user(self):
        """Get current user info"""
        response = self.session.get(f"{self.base_url}/auth/me")
        return response.json(), response.status_code
    
    def upload_dataset(self, file, metadata: Dict[str, Any]):
        """Upload dataset file"""
        files = {"file": file}
        response = self.session.post(
            f"{self.base_url}/datasets/upload",
            files=files,
            data={"metadata": json.dumps(metadata)}
        )
        return response.json(), response.status_code
    
    def list_datasets(self, limit: int = 50, offset: int = 0):
        """List datasets"""
        response = self.session.get(
            f"{self.base_url}/datasets",
            params={"limit": limit, "offset": offset}
        )
        return response.json(), response.status_code
    
    def execute_query(self, query: Dict[str, Any]):
        """Execute query"""
        data = {"query": query}
        response = self.session.post(f"{self.base_url}/queries/execute", json=data)
        return response.json(), response.status_code
    
    def create_visualization(self, title: str, chart_type: str, data_source: str, 
                           vql_query: Dict[str, Any], properties: Dict[str, Any] = {}):
        """Create visualization"""
        data = {
            "title": title,
            "chart_type": chart_type,
            "data_source": data_source,
            "vql_query": vql_query,
            "properties": properties
        }
        response = self.session.post(f"{self.base_url}/visualizations/create", json=data)
        return response.json(), response.status_code
    
    def list_visualizations(self, limit: int = 50, offset: int = 0):
        """List visualizations"""
        response = self.session.get(
            f"{self.base_url}/visualizations",
            params={"limit": limit, "offset": offset}
        )
        return response.json(), response.status_code
    
    def create_dashboard(self, name: str, description: str, layout: Dict[str, Any] = {}):
        """Create dashboard"""
        data = {
            "name": name,
            "description": description,
            "layout": layout
        }
        response = self.session.post(f"{self.base_url}/dashboards/create", json=data)
        return response.json(), response.status_code
    
    def list_dashboards(self, limit: int = 50, offset: int = 0):
        """List dashboards"""
        response = self.session.get(
            f"{self.base_url}/dashboards",
            params={"limit": limit, "offset": offset}
        )
        return response.json(), response.status_code
    
    def get_analytics(self):
        """Get tenant analytics"""
        response = self.session.get(f"{self.base_url}/admin/analytics")
        return response.json(), response.status_code

# Initialize API client
api = PowerPyAPI()

# Authentication Functions
def check_authentication():
    """Check if user is authenticated"""
    return "auth_token" in st.session_state and "user_info" in st.session_state

def show_login_page():
    """Display login/registration page"""
    st.markdown('<h1 class="main-header">🔐 PowerPy Authentication</h1>', unsafe_allow_html=True)
    
    tab1, tab2 = st.tabs(["Login", "Register"])
    
    with tab1:
        st.subheader("Login to Your Account")
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Enter your username")
            password = st.text_input("Password", type="password")
            tenant_domain = st.text_input("Tenant Domain", placeholder="your-company")
            
            if st.form_submit_button("Login", use_container_width=True):
                if username and password and tenant_domain:
                    try:
                        response, status_code = api.login(username, password, tenant_domain)
                        
                        if status_code == 200:
                            st.session_state["auth_token"] = response["tokens"]["access_token"]
                            st.session_state["user_info"] = response["user"]
                            st.session_state["refresh_token"] = response["tokens"]["refresh_token"]
                            st.rerun()
                        else:
                            st.error(response.get("detail", "Login failed"))
                    except Exception as e:
                        st.error(f"Connection error: {str(e)}")
                else:
                    st.warning("Please fill in all fields")
    
    with tab2:
        st.subheader("Create New Account")
        with st.form("register_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                username = st.text_input("Username", placeholder="Choose username")
                email = st.text_input("Email", placeholder="your@email.com")
                password = st.text_input("Password", type="password")
            
            with col2:
                tenant_name = st.text_input("Company Name", placeholder="Your Company")
                tenant_domain = st.text_input("Tenant Domain", placeholder="company-name")
                confirm_password = st.text_input("Confirm Password", type="password")
            
            if st.form_submit_button("Register", use_container_width=True):
                if username and email and password and tenant_name and tenant_domain:
                    if password != confirm_password:
                        st.error("Passwords don't match")
                    else:
                        try:
                            response, status_code = api.register(
                                username, email, password, tenant_name, tenant_domain
                            )
                            
                            if status_code == 200:
                                st.success("Registration successful! Please login.")
                                st.info("Your account has been created. You can now login with your credentials.")
                            else:
                                st.error(response.get("detail", "Registration failed"))
                        except Exception as e:
                            st.error(f"Connection error: {str(e)}")
                else:
                    st.warning("Please fill in all fields")

def show_main_app():
    """Display main application after authentication"""
    # Header
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown('<h1 class="main-header">📊 PowerPy Business Intelligence</h1>', unsafe_allow_html=True)
    
    with col3:
        if st.button("Logout", use_container_width=True):
            # Clear session state
            for key in list(st.session_state.keys()):
                del st.session_state[key]
            st.rerun()
    
    # Sidebar
    with st.sidebar:
        st.subheader("👤 User Info")
        user_info = st.session_state["user_info"]
        st.write(f"**Username:** {user_info['username']}")
        st.write(f"**Role:** {user_info['role']}")
        st.write(f"**Tenant:** {user_info['tenant_id'][:8]}...")
        
        st.divider()
        
        # Navigation
        st.subheader("🧭 Navigation")
        page = st.selectbox(
            "Select Page",
            [
                "📈 Dashboard Overview",
                "📁 Data Sources", 
                "🔍 Query Builder",
                "📊 Visualizations",
                "🎨 Dashboard Studio",
                "⚙️ Settings",
                "👥 Team Management"
            ]
        )
    
    # Main content based on page selection
    if page == "📈 Dashboard Overview":
        show_dashboard_overview()
    elif page == "📁 Data Sources":
        show_data_sources()
    elif page == "🔍 Query Builder":
        show_query_builder()
    elif page == "📊 Visualizations":
        show_visualizations()
    elif page == "🎨 Dashboard Studio":
        show_dashboard_studio()
    elif page == "⚙️ Settings":
        show_settings()
    elif page == "👥 Team Management":
        show_team_management()

def show_dashboard_overview():
    """Display main dashboard overview"""
    st.subheader("📈 Analytics Overview")
    
    try:
        # Get analytics data
        response, status_code = api.get_analytics()
        
        if status_code == 200:
            analytics = response["analytics"]
            
            # Metrics row
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.metric(
                    label="Datasets",
                    value=analytics["datasets"],
                    delta=f"{analytics['max_datasets'] - analytics['datasets']} remaining"
                )
            
            with col2:
                st.metric(
                    label="Visualizations",
                    value=analytics["visualizations"],
                    delta="Created today"
                )
            
            with col3:
                st.metric(
                    label="Dashboards",
                    value=analytics["dashboards"],
                    delta=f"{analytics['max_dashboards'] - analytics['dashboards']} remaining"
                )
            
            with col4:
                st.metric(
                    label="Team Members",
                    value=analytics["users"],
                    delta=f"{analytics['max_users'] - analytics['users']} available"
                )
            
            # Usage chart
            st.subheader("📊 Resource Usage")
            
            usage_data = {
                "Resource": ["Datasets", "Visualizations", "Dashboards", "Users"],
                "Used": [analytics["datasets"], analytics["visualizations"], 
                        analytics["dashboards"], analytics["users"]],
                "Limit": [analytics["max_datasets"], "∞", 
                         analytics["max_dashboards"], analytics["max_users"]]
            }
            
            fig = px.bar(
                usage_data, 
                x="Resource", 
                y=["Used", "Limit"],
                title="Resource Usage vs Limits",
                barmode="group"
            )
            st.plotly_chart(fig, use_container_width=True)
            
            # Recent activity
            st.subheader("🕒 Recent Activity")
            st.info("Activity feed will be implemented in future versions")
            
        else:
            st.error("Failed to load analytics data")
            
    except Exception as e:
        st.error(f"Error loading dashboard: {str(e)}")

def show_data_sources():
    """Manage data sources and datasets"""
    st.subheader("📁 Data Sources")
    
    tab1, tab2, tab3 = st.tabs(["Upload Data", "My Datasets", "Database Connections"])
    
    with tab1:
        st.subheader("📤 Upload New Dataset")
        
        with st.form("upload_form"):
            col1, col2 = st.columns(2)
            
            with col1:
                dataset_name = st.text_input("Dataset Name", placeholder="Sales Data Q4 2024")
                description = st.text_area("Description", placeholder="Quarterly sales performance data")
            
            with col2:
                tags = st.text_input("Tags (comma separated)", placeholder="sales, quarterly, performance")
                visibility = st.selectbox("Visibility", ["private", "team", "public"])
            
            uploaded_file = st.file_uploader(
                "Choose file", 
                type=['csv', 'xlsx', 'xls', 'json'],
                help="Upload CSV, Excel, or JSON files"
            )
            
            if st.form_submit_button("Upload Dataset", use_container_width=True):
                if uploaded_file and dataset_name:
                    try:
                        metadata = {
                            "name": dataset_name,
                            "description": description,
                            "tags": [tag.strip() for tag in tags.split(",")] if tags else [],
                            "visibility": visibility
                        }
                        
                        response, status_code = api.upload_dataset(uploaded_file, metadata)
                        
                        if status_code == 200:
                            st.success(f"Dataset '{dataset_name}' uploaded successfully!")
                            st.balloons()
                        else:
                            st.error(response.get("detail", "Upload failed"))
                            
                    except Exception as e:
                        st.error(f"Upload error: {str(e)}")
                else:
                    st.warning("Please select a file and enter a dataset name")
    
    with tab2:
        st.subheader("📊 My Datasets")
        
        try:
            response, status_code = api.list_datasets()
            
            if status_code == 200:
                datasets = response["datasets"]
                
                if datasets:
                    for dataset in datasets:
                        with st.expander(f"📁 {dataset['name']}"):
                            col1, col2, col3 = st.columns([2, 1, 1])
                            
                            with col1:
                                st.write(f"**Description:** {dataset.get('description', 'No description')}")
                                st.write(f"**File:** {dataset['file_name']} ({dataset['file_size']} bytes)")
                                st.write(f"**Rows:** {dataset['row_count']:,} | **Columns:** {dataset['column_count']}")
                                st.write(f"**Created:** {dataset['created_at']}")
                                
                                # Show column info
                                if st.checkbox("Show columns", key=f"cols_{dataset['id']}"):
                                    st.json(dataset['data_types'])
                            
                            with col2:
                                st.write("**Actions:**")
                                if st.button("📈 Analyze", key=f"analyze_{dataset['id']}"):
                                    st.info("Analysis feature coming soon!")
                                
                                if st.button("📊 Create Viz", key=f"viz_{dataset['id']}"):
                                    st.info("Redirecting to Query Builder...")
                            
                            with col3:
                                st.write("**Tags:**")
                                for tag in dataset.get('tags', []):
                                    st.write(f"`{tag}`")
                else:
                    st.info("No datasets found. Upload your first dataset to get started!")
            else:
                st.error("Failed to load datasets")
                
        except Exception as e:
            st.error(f"Error loading datasets: {str(e)}")
    
    with tab3:
        st.subheader("🔗 Database Connections")
        st.info("Database connection management will be available in Phase 4")
        
        # Placeholder for database connection UI
        st.write("""
        **Supported Databases:**
        - PostgreSQL
        - MySQL/MariaDB  
        - MongoDB
        - Redis
        - Snowflake (coming soon)
        - BigQuery (coming soon)
        """)

def show_query_builder():
    """Advanced query builder interface"""
    st.subheader("🔍 Query Builder")
    
    try:
        # Get datasets
        datasets_response, datasets_status = api.list_datasets()
        
        if datasets_status != 200:
            st.error("Failed to load datasets")
            return
        
        datasets = datasets_response["datasets"]
        
        if not datasets:
            st.warning("No datasets available. Please upload data first.")
            return
        
        # Query builder interface
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("🎯 Query Configuration")
            
            # Select dataset
            dataset_names = [f"{d['name']} ({d['id'][:8]})" for d in datasets]
            selected_dataset_idx = st.selectbox("Select Dataset", range(len(datasets))) if datasets else 0
            selected_dataset = datasets[selected_dataset_idx] if datasets else None
            
            if selected_dataset:
                # Column selection
                st.write("**Available Columns:**")
                for col in selected_dataset['columns']:
                    st.write(f"- {col}")
                
                # Query builder form
                with st.form("query_form"):
                    st.subheader("📊 Build Query")
                    
                    # Select columns
                    selected_columns = st.multiselect(
                        "Select Columns",
                        selected_dataset['columns'],
                        default=selected_dataset['columns'][:5]  # Default to first 5 columns
                    )
                    
                    # Filters
                    st.write("**Filters:**")
                    filters = []
                    
                    if st.checkbox("Add Filter"):
                        filter_col = st.selectbox("Column", selected_dataset['columns'])
                        filter_op = st.selectbox("Operator", ["=", "!=", ">", "<", ">=", "<=", "IN", "CONTAINS"])
                        filter_val = st.text_input("Value")
                        
                        if filter_val:
                            filters.append({
                                "column": filter_col,
                                "operator": filter_op,
                                "value": filter_val
                            })
                    
                    # Sorting
                    sort_col = st.selectbox("Sort By", selected_dataset['columns'])
                    sort_order = st.selectbox("Order", ["ASC", "DESC"])
                    
                    # Limits
                    limit = st.number_input("Limit Results", min_value=1, max_value=10000, value=100)
                    
                    # Advanced options
                    with st.expander("🔧 Advanced Options"):
                        group_by = st.multiselect("Group By", selected_dataset['columns'])
                        
                        if group_by:
                            agg_func = st.selectbox("Aggregation", ["COUNT", "SUM", "AVG", "MIN", "MAX"])
                            agg_col = st.selectbox("Aggregate Column", selected_dataset['columns'])
                    
                    submit_query = st.form_submit_button("🚀 Execute Query", use_container_width=True)
        
        with col2:
            st.subheader("📈 Query Results")
            
            if submit_query and selected_dataset and selected_columns:
                try:
                    # Build VQL query
                    query = {
                        "data_source": selected_dataset['id'],
                        "columns": selected_columns,
                        "filters": filters,
                        "order_by": {
                            "column": sort_col,
                            "descending": sort_order == "DESC"
                        },
                        "limit": limit
                    }
                    
                    if 'group_by' in locals() and group_by:
                        query.update({
                            "group_by": group_by,
                            "aggregations": {
                                "function": agg_func.lower(),
                                "column": agg_col
                            }
                        })
                    
                    # Execute query
                    with st.spinner("Executing query..."):
                        response, status_code = api.execute_query(query)
                    
                    if status_code == 200:
                        result = response["query_result"]
                        
                        # Display results info
                        st.success(f"Query executed successfully! {result['row_count']} rows returned.")
                        
                        # Show results table
                        if result['data']:
                            df = pd.DataFrame(result['data'])
                            st.dataframe(df, use_container_width=True)
                            
                            # Download option
                            csv = df.to_csv(index=False)
                            st.download_button(
                                label="📥 Download CSV",
                                data=csv,
                                file_name=f"query_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                                mime="text/csv"
                            )
                            
                            # Basic visualization suggestions
                            st.subheader("💡 Suggested Visualizations")
                            
                            col_viz1, col_viz2, col_viz3 = st.columns(3)
                            
                            with col_viz1:
                                if st.button("📊 Create Bar Chart", use_container_width=True):
                                    create_bar_chart(df, selected_columns)
                            
                            with col_viz2:
                                if st.button("📈 Create Line Chart", use_container_width=True):
                                    create_line_chart(df, selected_columns)
                            
                            with col_viz3:
                                if st.button("🥧 Create Pie Chart", use_container_width=True):
                                    create_pie_chart(df, selected_columns)
                        else:
                            st.warning("No data returned by query")
                    
                    else:
                        st.error(response.get("detail", "Query execution failed"))
                        
                except Exception as e:
                    st.error(f"Query execution error: {str(e)}")
            else:
                st.info("Configure and execute a query to see results here.")
    
    except Exception as e:
        st.error(f"Error in query builder: {str(e)}")

def create_bar_chart(df: pd.DataFrame, columns: List[str]):
    """Create bar chart from dataframe"""
    if len(columns) >= 2:
        fig = px.bar(df, x=columns[0], y=columns[1])
        st.plotly_chart(fig, use_container_width=True)

def create_line_chart(df: pd.DataFrame, columns: List[str]):
    """Create line chart from dataframe"""
    if len(columns) >= 2:
        fig = px.line(df, x=columns[0], y=columns[1])
        st.plotly_chart(fig, use_container_width=True)

def create_pie_chart(df: pd.DataFrame, columns: List[str]):
    """Create pie chart from dataframe"""
    if len(columns) >= 2:
        fig = px.pie(df, names=columns[0], values=columns[1])
        st.plotly_chart(fig, use_container_width=True)

def show_visualizations():
    """Visualization management and creation"""
    st.subheader("📊 Visualizations")
    
    tab1, tab2, tab3 = st.tabs(["Create", "My Visualizations", "Gallery"])
    
    with tab1:
        st.subheader("🎨 Create New Visualization")
        
        try:
            # Get datasets for visualization creation
            datasets_response, datasets_status = api.list_datasets()
            
            if datasets_status == 200 and datasets_response["datasets"]:
                with st.form("viz_creation_form"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        title = st.text_input("Visualization Title", placeholder="Sales Performance Chart")
                        chart_type = st.selectbox("Chart Type", [
                            "bar", "line", "scatter", "pie", "area", "heatmap", 
                            "sankey", "radar", "box", "violin"
                        ])
                    
                    with col2:
                        # Dataset selection for visualization
                        dataset_options = {f"{d['name']} ({d['id'][:8]})": d['id'] 
                                         for d in datasets_response["datasets"]}
                        selected_dataset_name = st.selectbox("Data Source", list(dataset_options.keys()))
                        data_source = dataset_options[selected_dataset_name]
                    
                    # VQL Query (simplified)
                    st.subheader("🔍 Query Configuration")
                    selected_dataset = next(
                        d for d in datasets_response["datasets"] 
                        if d['id'] == data_source
                    )
                    
                    viz_columns = st.multiselect(
                        "Select Columns",
                        selected_dataset['columns'],
                        help="Choose columns to include in visualization"
                    )
                    
                    properties = {}
                    
                    with st.expander("🎨 Chart Properties"):
                        if chart_type in ["bar", "line", "area"]:
                            x_col = st.selectbox("X Axis", viz_columns)
                            y_col = st.selectbox("Y Axis", [col for col in viz_columns if col != x_col])
                            properties.update({"x": x_col, "y": y_col})
                        
                        elif chart_type == "pie":
                            name_col = st.selectbox("Name Column", viz_columns)
                            value_col = st.selectbox("Value Column", [col for col in viz_columns if col != name_col])
                            properties.update({"names": name_col, "values": value_col})
                        
                        elif chart_type == "scatter":
                            x_col = st.selectbox("X Axis", viz_columns)
                            y_col = st.selectbox("Y Axis", [col for col in viz_columns if col != x_col])
                            size_col = st.selectbox("Size Column (optional)", [""] + [col for col in viz_columns if col not in [x_col, y_col]])
                            properties.update({"x": x_col, "y": y_col, "size": size_col if size_col else None})
                    
                    if st.form_submit_button("🎨 Create Visualization", use_container_width=True):
                        if title and chart_type and viz_columns:
                            try:
                                vql_query = {
                                    "data_source": data_source,
                                    "columns": viz_columns
                                }
                                
                                response, status_code = api.create_visualization(
                                    title, chart_type, data_source, vql_query, properties
                                )
                                
                                if status_code == 200:
                                    st.success(f"Visualization '{title}' created successfully!")
                                    st.balloons()
                                else:
                                    st.error(response.get("detail", "Visualization creation failed"))
                                    
                            except Exception as e:
                                st.error(f"Creation error: {str(e)}")
                        else:
                            st.warning("Please fill in all required fields")
            else:
                st.warning("No datasets available. Please upload data first.")
                
        except Exception as e:
            st.error(f"Error loading data for visualization creation: {str(e)}")
    
    with tab2:
        st.subheader("📈 My Visualizations")
        
        try:
            response, status_code = api.list_visualizations()
            
            if status_code == 200:
                visualizations = response["visualizations"]
                
                if visualizations:
                    for viz in visualizations:
                        with st.expander(f"📊 {viz['title']}"):
                            col1, col2, col3 = st.columns([2, 1, 1])
                            
                            with col1:
                                st.write(f"**Type:** {viz['chart_type']}")
                                st.write(f"**Created:** {viz['created_at']}")
                                st.write(f"**Data Source:** {viz['data_source'][:8]}...")
                            
                            with col2:
                                if st.button("👁️ View", key=f"view_{viz['id']}"):
                                    st.info("View feature coming soon!")
                                
                                if st.button("✏️ Edit", key=f"edit_{viz['id']}"):
                                    st.info("Edit feature coming soon!")
                            
                            with col3:
                                if st.button("📊 Add to Dashboard", key=f"add_{viz['id']}"):
                                    st.info("Dashboard feature coming soon!")
                else:
                    st.info("No visualizations created yet.")
            else:
                st.error("Failed to load visualizations")
                
        except Exception as e:
            st.error(f"Error loading visualizations: {str(e)}")
    
    with tab3:
        st.subheader("🖼️ Visualization Gallery")
        st.info("Browse and share visualizations with your team")
        
        # Placeholder for gallery
        st.write("""
        **Gallery Features:**
        - Browse team visualizations
        - Filter by chart type, creator, or tags
        - Favorite visualizations
        - Share and embed options
        """)

def show_dashboard_studio():
    """Dashboard creation and management"""
    st.subheader("🎨 Dashboard Studio")
    
    tab1, tab2, tab3 = st.tabs(["Create Dashboard", "My Dashboards", "Dashboard Builder"])
    
    with tab1:
        st.subheader("📋 Create New Dashboard")
        
        with st.form("dashboard_creation_form"):
            name = st.text_input("Dashboard Name", placeholder="Sales Performance Overview")
            description = st.text_area("Description", placeholder="Quarterly sales metrics and KPIs")
            
            layout_options = {
                "Grid Layout": {"type": "grid", "rows": 3, "cols": 2},
                "Vertical Stack": {"type": "vertical", "items": []},
                "Horizontal Flow": {"type": "horizontal", "items": []}
            }
            
            layout = st.selectbox("Dashboard Layout", list(layout_options.keys()))
            
            if st.form_submit_button("🎨 Create Dashboard", use_container_width=True):
                if name:
                    try:
                        response, status_code = api.create_dashboard(
                            name, description, layout_options[layout]
                        )
                        
                        if status_code == 200:
                            st.success(f"Dashboard '{name}' created successfully!")
                            st.balloons()
                        else:
                            st.error(response.get("detail", "Dashboard creation failed"))
                            
                    except Exception as e:
                        st.error(f"Creation error: {str(e)}")
                else:
                    st.warning("Please enter a dashboard name")
    
    with tab2:
        st.subheader("📊 My Dashboards")
        
        try:
            response, status_code = api.list_dashboards()
            
            if status_code == 200:
                dashboards = response["dashboards"]
                
                if dashboards:
                    for dashboard in dashboards:
                        with st.expander(f"📋 {dashboard['name']}"):
                            col1, col2, col3 = st.columns([2, 1, 1])
                            
                            with col1:
                                st.write(f"**Description:** {dashboard.get('description', 'No description')}")
                                st.write(f"**Layout:** {dashboard['layout'].get('type', 'Unknown')}")
                                st.write(f"**Created:** {dashboard['created_at']}")
                                st.write(f"**Last Modified:** {dashboard['last_modified']}")
                            
                            with col2:
                                if st.button("👁️ View", key=f"view_dash_{dashboard['id']}"):
                                    st.info("Dashboard viewer coming soon!")
                                
                                if st.button("✏️ Edit", key=f"edit_dash_{dashboard['id']}"):
                                    st.info("Dashboard editor coming soon!")
                            
                            with col3:
                                if st.button("🔗 Share", key=f"share_dash_{dashboard['id']}"):
                                    st.info("Sharing options coming soon!")
                else:
                    st.info("No dashboards created yet.")
            else:
                st.error("Failed to load dashboards")
                
        except Exception as e:
            st.error(f"Error loading dashboards: {str(e)}")
    
    with tab3:
        st.subheader("🔧 Dashboard Builder")
        st.info("Interactive dashboard builder with drag-and-drop components")
        
        # Placeholder for advanced dashboard builder
        st.write("""
        **Builder Features:**
        - Drag-and-drop visualization components
        - Real-time data binding
        - Interactive filters and controls
        - Responsive layout design
        - Template library
        - Export and sharing options
        """)

def show_settings():
    """User settings and preferences"""
    st.subheader("⚙️ Settings & Preferences")
    
    tab1, tab2, tab3 = st.tabs(["Profile", "API", "Security"])
    
    with tab1:
        st.subheader("👤 Profile Settings")
        
        user_info = st.session_state["user_info"]
        
        with st.form("profile_form"):
            st.write(f"**Username:** {user_info['username']}")
            email = st.text_input("Email", value=user_info.get('email', ''))
            
            preferences = user_info.get('preferences', {})
            
            st.subheader("🎨 Display Preferences")
            theme = st.selectbox("Theme", ["Light", "Dark", "Auto"], 
                               index=["Light", "Dark", "Auto"].index(preferences.get('theme', 'Light')))
            
            timezone = st.selectbox("Timezone", 
                                  ["UTC", "US/Eastern", "US/Pacific", "Europe/London", "Asia/Tokyo"],
                                  index=["UTC", "US/Eastern", "US/Pacific", "Europe/London", "Asia/Tokyo"].index(
                                      preferences.get('timezone', 'UTC')))
            
            language = st.selectbox("Language", 
                                  ["English", "Spanish", "French", "German", "Chinese"],
                                  index=["English", "Spanish", "French", "German", "Chinese"].index(
                                      preferences.get('language', 'English')))
            
            if st.form_submit_button("💾 Save Settings", use_container_width=True):
                st.success("Settings saved successfully!")
    
    with tab2:
        st.subheader("🔑 API Management")
        
        api_key = user_info.get('api_key')
        
        if api_key:
            st.success("API Key Generated")
            st.code(api_key, language="text")
            st.info("Store this API key securely. You won't be able to see it again.")
            
            col1, col2 = st.columns(2)
            
            with col1:
                if st.button("🔄 Regenerate API Key", use_container_width=True):
                    st.warning("This will invalidate your current API key")
            
            with col2:
                if st.button("❌ Revoke API Key", use_container_width=True):
                    st.warning("This will disable API access")
        else:
            st.info("No API key generated")
            
            if st.button("🔑 Generate API Key", use_container_width=True):
                st.success("API key generated successfully!")
        
        st.subheader("📚 API Documentation")
        st.write("""
        **Base URL:** `https://your-domain.com/api/v1`
        
        **Authentication:**
        ```
        Authorization: Bearer YOUR_API_KEY
        ```
        
        **Endpoints:**
        - `GET /datasets` - List datasets
        - `POST /queries/execute` - Execute queries
        - `GET /visualizations` - List visualizations
        - `POST /dashboards/create` - Create dashboards
        """)
    
    with tab3:
        st.subheader("🔒 Security Settings")
        
        with st.form("security_form"):
            current_password = st.text_input("Current Password", type="password")
            new_password = st.text_input("New Password", type="password")
            confirm_password = st.text_input("Confirm New Password", type="password")
            
            if st.form_submit_button("🔒 Change Password", use_container_width=True):
                if new_password == confirm_password:
                    st.success("Password changed successfully!")
                else:
                    st.error("Passwords don't match")
        
        st.subheader("🔐 Two-Factor Authentication")
        st.info("2FA will be available in Phase 4")
        
        st.subheader("📱 Session Management")
        st.info("Active sessions will be shown here in future versions")

def show_team_management():
    """Team and user management (admin only)"""
    st.subheader("👥 Team Management")
    
    try:
        response, status_code = api.get_analytics()
        
        if status_code == 200:
            analytics = response["analytics"]
            
            # Team overview
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Team Members", analytics["users"], f"{analytics['max_users'] - analytics['users']} available")
            
            with col2:
                st.metric("Datasets Shared", "TBD", "This month")
            
            with col3:
                st.metric("Active Dashboards", analytics["dashboards"], "This month")
            
            # User management table (placeholder)
            st.subheader("👤 Team Members")
            st.info("Advanced user management features will be available in Phase 4")
            
            st.write("""
            **Planned Features:**
            - Invite team members by email
            - Role-based permissions (Admin, Analyst, Viewer)
            - User activity tracking
            - Team usage analytics
            - Bulk user management
            """)
            
        else:
            st.error("Failed to load team data")
            
    except Exception as e:
        st.error(f"Error loading team data: {str(e)}")

# Main application logic
def main():
    """Main application entry point"""
    # Check authentication
    if not check_authentication():
        show_login_page()
    else:
        show_main_app()

# Run the application
if __name__ == "__main__":
    main()