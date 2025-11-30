#!/usr/bin/env python3
"""
PowerPy MVP - Business Intelligence Platform
A Python-native BI solution with VQL query engine and interactive visualizations
"""

import streamlit as st
import pandas as pd
import duckdb
import json
from datetime import datetime
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io
import os
from pathlib import Path

# Configure page
st.set_page_config(
    page_title="PowerPy MVP - Business Intelligence Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize DuckDB connection
@st.cache_resource
def get_duckdb_connection():
    return duckdb.connect(':memory:')

# Initialize session state
if 'data_tables' not in st.session_state:
    st.session_state.data_tables = {}
if 'vql_queries' not in st.session_state:
    st.session_state.vql_queries = {}
if 'dashboards' not in st.session_state:
    st.session_state.dashboards = {}

def load_data_to_duckdb(file_data, table_name):
    """Load data into DuckDB and return metadata"""
    conn = get_duckdb_connection()
    
    # Create table from uploaded data
    conn.register('upload_data', file_data)
    conn.execute(f"CREATE TABLE {table_name} AS SELECT * FROM upload_data")
    
    # Get table metadata
    table_info = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
    row_count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
    
    return {
        'table_name': table_name,
        'columns': [col[1] for col in table_info],
        'column_types': [col[2] for col in table_info],
        'row_count': row_count,
        'created_at': datetime.now().isoformat()
    }

def process_vql_query(vql_json, table_name):
    """Process Visual Query Language and return results"""
    conn = get_duckdb_connection()
    
    try:
        # Parse VQL JSON
        vql = json.loads(vql_json)
        
        # Build SQL from VQL
        base_query = f"SELECT * FROM {table_name}"
        where_clause = ""
        group_by_clause = ""
        
        # Process transforms
        if 'transforms' in vql:
            for transform in vql['transforms']:
                if transform['type'] == 'filter':
                    # Handle filter logic (simplified)
                    filters = transform.get('expression', {})
                    if 'and' in filters:
                        conditions = []
                        for condition in filters['and']:
                            col = condition['column']
                            op = condition['operator']
                            val = condition['value']
                            
                            if op == '>=':
                                conditions.append(f"{col} >= '{val}'")
                            elif op == '<=':
                                conditions.append(f"{col} <= '{val}'")
                            elif op == '==':
                                conditions.append(f"{col} = '{val}'")
                        
                        if conditions:
                            where_clause = "WHERE " + " AND ".join(conditions)
        
        # Build final query
        final_query = f"{base_query} {where_clause} {group_by_clause}"
        
        # Execute query
        result_df = conn.execute(final_query).df()
        
        return {
            'success': True,
            'data': result_df,
            'query': final_query
        }
        
    except Exception as e:
        return {
            'success': False,
            'error': str(e)
        }

def create_visualization(data_df, visual_config):
    """Create visualization based on configuration"""
    visual_type = visual_config.get('type', 'table')
    
    if visual_type == 'bar':
        fig = px.bar(data_df, **visual_config.get('params', {}))
    elif visual_type == 'line':
        fig = px.line(data_df, **visual_config.get('params', {}))
    elif visual_type == 'scatter':
        fig = px.scatter(data_df, **visual_config.get('params', {}))
    elif visual_type == 'pie':
        fig = px.pie(data_df, **visual_config.get('params', {}))
    elif visual_type == 'heatmap':
        fig = px.imshow(data_df.select_dtypes(include=['number']).corr())
    elif visual_type == 'table':
        # Return table data instead of plotly figure
        return st.dataframe(data_df, use_container_width=True)
    else:
        # Default to table
        return st.dataframe(data_df, use_container_width=True)
    
    return fig

def main():
    """Main application interface"""
    
    # Header
    st.title("🚀 PowerPy MVP - Business Intelligence Platform")
    st.markdown("*Python-native BI solution with VQL query engine and interactive visualizations*")
    
    # Sidebar navigation
    st.sidebar.title("Navigation")
    page = st.sidebar.radio(
        "Select Page",
        ["📤 Data Upload", "🔍 Query Builder", "📊 Visualizations", "🎯 Dashboard Builder", "⚙️ Settings"]
    )
    
    if page == "📤 Data Upload":
        show_upload_page()
    elif page == "🔍 Query Builder":
        show_query_builder()
    elif page == "📊 Visualizations":
        show_visualizations_page()
    elif page == "🎯 Dashboard Builder":
        show_dashboard_builder()
    elif page == "⚙️ Settings":
        show_settings()

def show_upload_page():
    """Data upload and management page"""
    st.header("📤 Data Upload & Management")
    
    # Upload files
    uploaded_files = st.file_uploader(
        "Upload your data files",
        type=['csv', 'xlsx', 'xls', 'json'],
        accept_multiple_files=True
    )
    
    if uploaded_files:
        for uploaded_file in uploaded_files:
            if uploaded_file is not None:
                # Generate table name
                table_name = f"table_{len(st.session_state.data_tables) + 1}"
                
                # Read file based on type
                try:
                    if uploaded_file.name.endswith('.csv'):
                        df = pd.read_csv(uploaded_file)
                    elif uploaded_file.name.endswith(('.xlsx', '.xls')):
                        df = pd.read_excel(uploaded_file)
                    elif uploaded_file.name.endswith('.json'):
                        df = pd.read_json(uploaded_file)
                    
                    # Load to DuckDB
                    table_info = load_data_to_duckdb(df, table_name)
                    st.session_state.data_tables[table_name] = table_info
                    
                    st.success(f"✅ Loaded {uploaded_file.name} - {table_info['row_count']} rows, {len(table_info['columns'])} columns")
                    
                except Exception as e:
                    st.error(f"❌ Error loading {uploaded_file.name}: {str(e)}")
    
    # Show loaded tables
    if st.session_state.data_tables:
        st.subheader("📋 Loaded Data Tables")
        for table_name, info in st.session_state.data_tables.items():
            with st.expander(f"📊 {table_name}"):
                st.write(f"**Rows:** {info['row_count']:,}")
                st.write(f"**Columns:** {len(info['columns'])}")
                st.write(f"**Created:** {info['created_at']}")
                
                # Show sample data
                conn = get_duckdb_connection()
                sample_df = conn.execute(f"SELECT * FROM {table_name} LIMIT 5").df()
                st.dataframe(sample_df, use_container_width=True)

def show_query_builder():
    """Visual Query Language builder"""
    st.header("🔍 Visual Query Language (VQL) Builder")
    
    if not st.session_state.data_tables:
        st.warning("⚠️ Please upload data first in the Data Upload page")
        return
    
    # Select table
    table_name = st.selectbox("Select Data Table", list(st.session_state.data_tables.keys()))
    
    if table_name:
        # VQL Builder
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.subheader("🔧 VQL Query Builder")
            
            # Build VQL JSON
            vql_config = {
                "version": "1.0",
                "dataSources": [{"id": table_name, "type": "table"}],
                "transforms": []
            }
            
            # Filters
            st.markdown("**Filters**")
            filters = st.session_state.data_tables[table_name]['columns']
            
            # Add simple filters
            num_filters = st.number_input("Number of filters", min_value=0, max_value=5, value=0)
            
            for i in range(num_filters):
                col, op, val = st.columns([2, 1, 2])
                with col:
                    filter_col = st.selectbox(f"Column {i+1}", filters, key=f"filter_col_{i}")
                with op:
                    filter_op = st.selectbox("Operator", [">=", "<=", "==", "!="], key=f"filter_op_{i}")
                with val:
                    filter_val = st.text_input("Value", key=f"filter_val_{i}")
                
                if filter_col and filter_val:
                    vql_config['transforms'].append({
                        "type": "filter",
                        "expression": {
                            "column": filter_col,
                            "operator": filter_op,
                            "value": filter_val
                        }
                    })
            
            # Visual configuration
            st.markdown("**Visualization Settings**")
            visual_type = st.selectbox(
                "Chart Type",
                ["bar", "line", "scatter", "pie", "heatmap", "table"]
            )
            
            # Chart parameters
            chart_params = {}
            if visual_type in ["bar", "line", "scatter"]:
                x_axis = st.selectbox("X-axis", filters, key="x_axis")
                chart_params['x'] = x_axis
                
                numeric_cols = st.session_state.data_tables[table_name]['columns']
                y_axis = st.selectbox("Y-axis", numeric_cols, key="y_axis")
                chart_params['y'] = y_axis
                
            elif visual_type == "pie":
                labels_col = st.selectbox("Labels", filters, key="pie_labels")
                chart_params['names'] = labels_col
                
                values_col = st.selectbox("Values", filters, key="pie_values")
                chart_params['values'] = values_col
            
            vql_config['visual'] = {
                'type': visual_type,
                'params': chart_params
            }
            
            # Convert to JSON
            vql_json = json.dumps(vql_config, indent=2)
            st.json(vql_config)
        
        with col2:
            st.subheader("▶️ Execute Query")
            
            # Execute button
            if st.button("🚀 Execute VQL Query", type="primary"):
                result = process_vql_query(vql_json, table_name)
                
                if result['success']:
                    st.success("✅ Query executed successfully!")
                    
                    # Show results
                    st.subheader("📊 Query Results")
                    
                    if vql_config['visual']['type'] == 'table':
                        st.dataframe(result['data'], use_container_width=True)
                    else:
                        # Create visualization
                        fig = create_visualization(result['data'], vql_config['visual'])
                        st.plotly_chart(fig, use_container_width=True)
                    
                    # Show query details
                    with st.expander("📝 Query Details"):
                        st.code(result['query'], language='sql')
                        st.metric("Rows Returned", len(result['data']))
                    
                    # Store query for dashboard
                    if st.button("💾 Save Query"):
                        query_name = f"query_{len(st.session_state.vql_queries) + 1}"
                        st.session_state.vql_queries[query_name] = {
                            'vql': vql_config,
                            'table': table_name,
                            'created_at': datetime.now().isoformat()
                        }
                        st.success(f"✅ Saved as '{query_name}'")
                
                else:
                    st.error(f"❌ Query failed: {result['error']}")

def show_visualizations_page():
    """Standalone visualizations page"""
    st.header("📊 Interactive Visualizations")
    
    if not st.session_state.vql_queries:
        st.info("💡 No saved queries. Create some in the Query Builder first.")
        return
    
    # Select saved query
    query_name = st.selectbox("Select Saved Query", list(st.session_state.vql_queries.keys()))
    
    if query_name:
        query_info = st.session_state.vql_queries[query_name]
        
        st.markdown(f"**Query:** {query_name} | **Table:** {query_info['table']} | **Created:** {query_info['created_at']}")
        
        # Execute and display
        vql_json = json.dumps(query_info['vql'])
        result = process_vql_query(vql_json, query_info['table'])
        
        if result['success']:
            if query_info['vql']['visual']['type'] == 'table':
                st.dataframe(result['data'], use_container_width=True)
            else:
                fig = create_visualization(result['data'], query_info['vql']['visual'])
                st.plotly_chart(fig, use_container_width=True)

def show_dashboard_builder():
    """Dashboard creation and management"""
    st.header("🎯 Dashboard Builder")
    
    if not st.session_state.vql_queries:
        st.info("💡 Create some queries first in the Query Builder.")
        return
    
    # Dashboard configuration
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📋 Dashboard Configuration")
        
        dashboard_name = st.text_input("Dashboard Name", value=f"dashboard_{len(st.session_state.dashboards) + 1}")
        
        # Select queries for dashboard
        selected_queries = st.multiselect(
            "Select Visualizations",
            list(st.session_state.vql_queries.keys()),
            default=list(st.session_state.dashboards.keys())[:3] if st.session_state.dashboards else []
        )
        
        # Layout configuration
        layout_type = st.selectbox(
            "Layout Type",
            ["grid", "vertical", "horizontal"]
        )
    
    with col2:
        st.subheader("🎨 Dashboard Preview")
        
        if st.button("📊 Generate Dashboard", type="primary"):
            # Create dashboard
            dashboard_config = {
                'name': dashboard_name,
                'layout': layout_type,
                'queries': selected_queries,
                'created_at': datetime.now().isoformat()
            }
            
            st.session_state.dashboards[dashboard_name] = dashboard_config
            
            st.success(f"✅ Dashboard '{dashboard_name}' created!")
    
    # Display saved dashboards
    if st.session_state.dashboards:
        st.subheader("📁 Saved Dashboards")
        
        for dash_name, dash_config in st.session_state.dashboards.items():
            with st.expander(f"📊 {dash_name}"):
                st.write(f"**Layout:** {dash_config['layout']}")
                st.write(f"**Visualizations:** {len(dash_config['queries'])}")
                st.write(f"**Created:** {dash_config['created_at']}")
                
                # Show dashboard content
                if st.button(f"👁️ View {dash_name}", key=f"view_{dash_name}"):
                    st.subheader(f"📊 {dash_name}")
                    
                    cols = st.columns(2) if dash_config['layout'] == 'grid' else [st.container()]
                    
                    for i, query_name in enumerate(dash_config['queries']):
                        with cols[i % len(cols)]:
                            query_info = st.session_state.vql_queries[query_name]
                            
                            st.markdown(f"**{query_name}**")
                            
                            # Execute query
                            vql_json = json.dumps(query_info['vql'])
                            result = process_vql_query(vql_json, query_info['table'])
                            
                            if result['success']:
                                if query_info['vql']['visual']['type'] == 'table':
                                    st.dataframe(result['data'], use_container_width=True)
                                else:
                                    fig = create_visualization(result['data'], query_info['vql']['visual'])
                                    st.plotly_chart(fig, use_container_width=True)
                            
                            st.markdown("---")

def show_settings():
    """Application settings"""
    st.header("⚙️ Settings & Configuration")
    
    st.subheader("🔧 System Information")
    
    # System stats
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.metric("Data Tables", len(st.session_state.data_tables))
    with col2:
        st.metric("Saved Queries", len(st.session_state.vql_queries))
    with col3:
        st.metric("Dashboards", len(st.session_state.dashboards))
    
    # Export options
    st.subheader("📤 Export Options")
    
    if st.session_state.vql_queries:
        if st.button("💾 Export All Queries as JSON"):
            export_data = {
                'vql_queries': st.session_state.vql_queries,
                'dashboards': st.session_state.dashboards,
                'exported_at': datetime.now().isoformat()
            }
            
            st.download_button(
                label="📥 Download Configuration",
                data=json.dumps(export_data, indent=2),
                file_name=f"powerpy_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    # Data reset
    st.subheader("🗑️ Data Management")
    
    if st.button("🧹 Clear All Data", type="secondary"):
        st.session_state.data_tables.clear()
        st.session_state.vql_queries.clear()
        st.session_state.dashboards.clear()
        st.success("✅ All data cleared!")
        st.rerun()

if __name__ == "__main__":
    main()