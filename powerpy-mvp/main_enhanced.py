"""
PowerPy Enhanced MVP - Phase 2
Complete enhanced application with database connectors, advanced VQL, and enhanced visualizations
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
import numpy as np
from typing import Dict, List, Optional, Any

# Import enhanced modules
try:
    from enhanced_connectors import ConnectorFactory, DatabaseConfig
    from advanced_visualizations import AdvancedVisualizer, EnhancedChartBuilder
    from advanced_vql_engine import AdvancedVQLExecutor
    ENHANCED_FEATURES_AVAILABLE = True
except ImportError:
    ENHANCED_FEATURES_AVAILABLE = False
    st.warning("Enhanced features not available. Some advanced functionality may be limited.")

# Configure page
st.set_page_config(
    page_title="PowerPy Enhanced - Business Intelligence Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'data_tables' not in st.session_state:
    st.session_state.data_tables = {}
if 'vql_queries' not in st.session_state:
    st.session_state.vql_queries = {}
if 'dashboards' not in st.session_state:
    st.session_state.dashboards = {}
if 'database_connections' not in st.session_state:
    st.session_state.database_connections = {}
if 'enhanced_features_enabled' not in st.session_state:
    st.session_state.enhanced_features_enabled = ENHANCED_FEATURES_AVAILABLE

def get_duckdb_connection():
    """Get session-specific DuckDB connection"""
    if 'duckdb_conn' not in st.session_state:
        st.session_state.duckdb_conn = duckdb.connect(':memory:')
    return st.session_state.duckdb_conn

def show_debug_sidebar():
    with st.sidebar.expander("🐞 Debug Info"):
        st.write("Session State Keys:", list(st.session_state.keys()))
        if 'data_tables' in st.session_state:
            st.write("Data Tables:", list(st.session_state.data_tables.keys()))
        st.write("Enhanced Mode:", st.session_state.get('enhanced_features_enabled'))

def get_vql_executor():
    if ENHANCED_FEATURES_AVAILABLE:
        # Pass the session's connection to the executor
        return AdvancedVQLExecutor(get_duckdb_connection())
    return None

def load_data_to_duckdb(file_data, table_name):
    """Load data into DuckDB and return metadata"""
    conn = get_duckdb_connection()
    
    try:
        # Create table from uploaded data
        conn.register('upload_data', file_data)
        conn.execute(f"CREATE TABLE {table_name} AS SELECT * FROM upload_data")
        
        # Get table metadata
        table_info = conn.execute(f"PRAGMA table_info({table_name})").fetchall()
        row_count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
        
        # Get data types
        schema_query = conn.execute(f"DESCRIBE {table_name}").fetchall()
        
        return {
            'table_name': table_name,
            'columns': [col[0] for col in table_info],
            'column_types': [col[1] for col in table_info],
            'schema_details': [(col[0], col[1]) for col in schema_query],
            'row_count': row_count,
            'created_at': datetime.now().isoformat(),
            'source_type': 'file_upload',
            'connection_id': 'local'
        }
    except Exception as e:
        raise Exception(f"Failed to load data: {str(e)}")

def process_vql_query(vql_json, table_name):
    """Process Visual Query Language and return results"""
    
    # Use enhanced VQL if available
    if ENHANCED_FEATURES_AVAILABLE and get_vql_executor():
        executor = get_vql_executor()
        return executor.execute_vql(vql_json)
    
    # Fallback to basic VQL processing
    conn = get_duckdb_connection()
    
    try:
        # Parse VQL JSON
        vql = json.loads(vql_json)
        
        # Build SQL from VQL (simplified)
        base_query = f"SELECT * FROM {table_name}"
        where_clause = ""
        group_by_clause = ""
        
        # Process transforms
        if 'transforms' in vql:
            for transform in vql['transforms']:
                if transform['type'] == 'filter':
                    expression = transform.get('expression', {})
                    if 'and' in expression:
                        conditions = []
                        for condition in expression['and']:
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

def show_help_sidebar(current_page):
    """Display context-sensitive help in sidebar"""
    with st.sidebar.expander("💡 Workflow Guide", expanded=True):
        # Global Workflow Diagram
        st.markdown("### 🗺️ Your Journey")
        st.graphviz_chart("""
        digraph Workflow {
            rankdir=TB;
            node [shape=box, style=filled, fillcolor="#f0f2f6", fontname="Arial"];
            
            A [label="📤 Upload Data", fillcolor="#ff9999"];
            B [label="💾 Database", shape=cylinder, fillcolor="#99ccff"];
            C [label="🔍 Analyze", shape=diamond, fillcolor="#ffff99"];
            D [label="📊 Visualize", fillcolor="#99ff99"];
            E [label="🎯 Dashboard", fillcolor="#99ff99"];
            
            A -> B [label="Load"];
            B -> C;
            C -> D [label="Query"];
            C -> E [label="Build"];
        }
        """)
        
        st.markdown("---")
        st.markdown(f"### 📍 Current Step: {current_page}")
        
        if current_page == "📤 Data Sources":
            st.markdown("""
            **Goal:** Get your data into the system.
            
            1.  **Drag & Drop** your Excel/CSV files into the upload area.
            2.  **Wait** for the file preview to appear.
            3.  **Select Sheets** (if Excel) that you want to analyze.
            4.  **Click '📊 Load'** for each file/sheet.
            5.  **Verify** the table appears in "Loaded Data Tables".
            
            *Tip: Use "🎲 Load Sample Data" to test quickly!*
            """)
            
        elif current_page == "🔗 Database Connections":
            st.markdown("""
            **Goal:** Connect to external servers (Optional).
            
            *   **Skip this** if you just uploaded files.
            *   Only use this if you have a PostgreSQL/MySQL server.
            """)
            
        elif current_page == "🔍 Advanced VQL Builder":
            st.markdown("""
            **Goal:** Ask questions of your data.
            
            1.  **Select a Table** from the dropdown.
            2.  **Choose Columns** you want to see.
            3.  **Add Filters** (e.g., `Sales > 1000`).
            4.  **Click 'Run Query'** to see results.
            5.  **Click 'Generate SQL'** to see the code.
            """)
            
        elif current_page == "📊 Enhanced Visualizations":
            st.markdown("""
            **Goal:** Turn data into charts.
            
            1.  **Select a Table**.
            2.  **Choose Chart Type** (Bar, Line, Sankey, etc.).
            3.  **Map Columns**:
                *   **X-Axis**: Categories (e.g., Date, Region)
                *   **Y-Axis**: Values (e.g., Sales, Profit)
            4.  **Click 'Render Visualization'**.
            """)
            
        elif current_page == "🎯 Dashboard Studio":
            st.markdown("""
            **Goal:** Combine charts into a report.
            
            1.  **Create** a new dashboard layout.
            2.  **Add Items** (Charts or Tables) to the grid.
            3.  **Resize/Move** items to organize.
            4.  **Save** your dashboard.
            """)
            
        else:
            st.markdown("Explore the application features using the navigation menu.")


def create_visualization(data_df, visual_config):
    """Create visualization based on configuration"""
    visual_type = visual_config.get('type', 'table')
    
    if visual_type == 'table':
        return st.dataframe(data_df, use_container_width=True)
    
    # Enhanced visualizations if available
    if ENHANCED_FEATURES_AVAILABLE:
        try:
            visualizer = AdvancedVisualizer()
            builder = EnhancedChartBuilder(visualizer)
            chart_config = {
                'type': visual_type,
                'params': visual_config.get('params', {})
            }
            return builder.create_chart_from_config(data_df, chart_config)
        except Exception as e:
            st.warning(f"Advanced visualization failed, falling back to basic: {e}")
    
    # Fallback to basic Plotly visualizations
    chart_params = visual_config.get('params', {})
    
    try:
        if visual_type == 'bar':
            fig = px.bar(data_df, **chart_params)
        elif visual_type == 'line':
            fig = px.line(data_df, **chart_params)
        elif visual_type == 'scatter':
            fig = px.scatter(data_df, **chart_params)
        elif visual_type == 'pie':
            fig = px.pie(data_df, **chart_params)
        elif visual_type == 'heatmap':
            numeric_data = data_df.select_dtypes(include=[np.number])
            if not numeric_data.empty:
                fig = px.imshow(numeric_data.corr())
            else:
                fig = px.bar(data_df, x=data_df.columns[0], y=data_df.columns[1])
        else:
            return st.dataframe(data_df, use_container_width=True)
        
        return fig
    except Exception as e:
        st.error(f"Visualization creation failed: {e}")
        return st.dataframe(data_df, use_container_width=True)

def main():
    """Main enhanced application interface"""
    
    # Header
    st.title("🚀 PowerPy Enhanced MVP - Business Intelligence Platform")
    st.markdown("*Python-native BI solution with enhanced VQL, database connectors, and advanced visualizations*")
    
    # Feature indicator
    if st.session_state.enhanced_features_enabled:
        st.success("✅ **Enhanced Features Enabled** - Database connectors, advanced VQL, and enhanced visualizations available")
    else:
        st.warning("⚠️ **Basic Mode** - Some advanced features not available. Check dependencies.")
    
    # Enhanced sidebar navigation
    st.sidebar.title("🚀 Navigation")
    
    # Show debug info
    show_debug_sidebar()
    
    page = st.sidebar.radio(
        "Select Page",
        [
            "📤 Data Sources", 
            "🔗 Database Connections",
            "🔍 Advanced VQL Builder", 
            "📊 Enhanced Visualizations", 
            "🎯 Dashboard Studio",
            "⚡ Performance Analytics",
            "🛠️ Settings & Admin"
        ]
    )
    
    # Show context-sensitive help
    show_help_sidebar(page)
    
    if page == "📤 Data Sources":
        show_data_sources_page()
    elif page == "🔗 Database Connections":
        show_database_connections_page()
    elif page == "🔍 Advanced VQL Builder":
        show_advanced_vql_page()
    elif page == "📊 Enhanced Visualizations":
        show_enhanced_visualizations_page()
    elif page == "🎯 Dashboard Studio":
        show_dashboard_studio_page()
    elif page == "⚡ Performance Analytics":
        show_performance_analytics_page()
    elif page == "🛠️ Settings & Admin":
        show_settings_admin_page()

def show_data_sources_page():
    """Enhanced data sources and file management"""
    st.header("📤 Data Sources & File Management")
    
    # File upload section
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📁 Upload Data Files")
        
        uploaded_files = st.file_uploader(
            "Upload your data files",
            type=['csv', 'xlsx', 'xls', 'json', 'parquet'],
            accept_multiple_files=True,
            help="Supported formats: CSV, Excel, JSON, Parquet"
        )
        

    
    with col2:
        st.subheader("📊 Data Overview")
        
        if st.session_state.data_tables:
            st.metric("Total Tables", len(st.session_state.data_tables))
            
            total_rows = sum(info['row_count'] for info in st.session_state.data_tables.values())
            st.metric("Total Rows", f"{total_rows:,}")
            
            total_columns = sum(len(info['columns']) for info in st.session_state.data_tables.values())
            st.metric("Total Columns", total_columns)
        
        # Quick actions
        st.markdown("**Quick Actions**")
        
        if st.button("🔄 Refresh Data"):
            st.rerun()
        
        if st.session_state.data_tables and st.button("🧹 Clear All Data"):
            st.session_state.data_tables.clear()
            st.success("✅ All data cleared!")
            st.rerun()
            
        # Sample Data Button
        if st.button("🎲 Load Sample Data"):
            try:
                # Create sample sales data
                dates = pd.date_range(start='2024-01-01', periods=100)
                regions = np.random.choice(['North', 'South', 'East', 'West'], 100)
                products = np.random.choice(['Widget A', 'Widget B', 'Widget C'], 100)
                sales = np.random.randint(100, 1000, 100)
                
                sample_df = pd.DataFrame({
                    'date': dates,
                    'region': regions,
                    'product': products,
                    'sales': sales
                })
                
                table_name = "sample_sales_data"
                table_info = load_data_to_duckdb(sample_df, table_name)
                st.session_state.data_tables[table_name] = table_info
                st.success("✅ Sample data loaded!")
                st.rerun()
            except Exception as e:
                st.error(f"❌ Failed to load sample data: {e}")

    # File upload handling logic
    if uploaded_files:
        for i, uploaded_file in enumerate(uploaded_files):
            if uploaded_file is not None:
                with st.expander(f"📄 {uploaded_file.name} ({uploaded_file.size:,} bytes)", expanded=i==0):
                    try:
                        # Show file preview
                        if uploaded_file.name.endswith('.csv'):
                            uploaded_file.seek(0)
                            preview_df = pd.read_csv(uploaded_file, nrows=5)
                            file_type = "CSV"
                        elif uploaded_file.name.endswith(('.xlsx', '.xls')):
                            # Read Excel file to check sheets
                            uploaded_file.seek(0)
                            xl = pd.ExcelFile(uploaded_file)
                            sheet_names = xl.sheet_names
                            file_type = f"Excel ({len(sheet_names)} sheets)"
                            preview_df = pd.read_excel(xl, sheet_name=sheet_names[0], nrows=5)
                        elif uploaded_file.name.endswith('.json'):
                            uploaded_file.seek(0)
                            preview_df = pd.read_json(uploaded_file, nrows=5)
                            file_type = "JSON"
                        elif uploaded_file.name.endswith('.parquet'):
                            uploaded_file.seek(0)
                            preview_df = pd.read_parquet(uploaded_file, nrows=5)
                            file_type = "Parquet"
                        
                        st.write(f"**File Type:** {file_type}")
                        
                        if uploaded_file.name.endswith(('.xlsx', '.xls')):
                            st.write(f"**Sheets found:** {', '.join(sheet_names)}")
                            selected_sheets = st.multiselect(
                                "Select sheets to load",
                                sheet_names,
                                default=sheet_names,
                                key=f"sheets_{i}"
                            )
                        else:
                            st.write(f"**Preview (first 5 rows):**")
                            st.dataframe(preview_df, use_container_width=True)
                        
                        # Load data button
                        if st.button(f"📊 Load {uploaded_file.name}", key=f"load_{i}"):
                            try:
                                if uploaded_file.name.endswith(('.xlsx', '.xls')):
                                    # Load selected sheets
                                    for sheet in selected_sheets:
                                        sheet_df = pd.read_excel(xl, sheet_name=sheet)
                                        
                                        # Generate unique table name per sheet
                                        clean_sheet_name = "".join(c for c in sheet if c.isalnum() or c == '_')
                                        table_name = f"uploaded_{len(st.session_state.data_tables) + 1}_{uploaded_file.name.split('.')[0]}_{clean_sheet_name}"
                                        
                                        # Load to DuckDB
                                        table_info = load_data_to_duckdb(sheet_df, table_name)
                                        st.session_state.data_tables[table_name] = table_info
                                        st.success(f"✅ Loaded sheet '{sheet}' as `{table_name}`")
                                else:
                                    # Read full file
                                    uploaded_file.seek(0)
                                    if uploaded_file.name.endswith('.csv'):
                                        full_df = pd.read_csv(uploaded_file)
                                    elif uploaded_file.name.endswith('.json'):
                                        full_df = pd.read_json(uploaded_file)
                                    elif uploaded_file.name.endswith('.parquet'):
                                        full_df = pd.read_parquet(uploaded_file)
                                    
                                    # Generate unique table name
                                    table_name = f"uploaded_{len(st.session_state.data_tables) + 1}_{uploaded_file.name.split('.')[0]}"
                                    
                                    # Load to DuckDB
                                    table_info = load_data_to_duckdb(full_df, table_name)
                                    st.session_state.data_tables[table_name] = table_info
                                    
                                    st.success(f"✅ Loaded successfully! Table: `{table_name}`")
                                    st.metric("Rows Loaded", table_info['row_count'])
                                    st.metric("Columns", len(table_info['columns']))
                                
                            except Exception as e:
                                st.error(f"❌ Failed to load file: {str(e)}")
                    
                    except Exception as e:
                        st.error(f"❌ Failed to read file preview: {str(e)}")
        st.subheader("📋 Loaded Data Tables")
        
        # Create tabs for each table
        table_names = list(st.session_state.data_tables.keys())
        if table_names:
            tabs = st.tabs([f"📊 {name}" for name in table_names])
            
            for i, (tab, table_name) in enumerate(zip(tabs, table_names)):
                with tab:
                    info = st.session_state.data_tables[table_name]
                    
                    # Table metadata
                    col1, col2, col3, col4 = st.columns(4)
                    with col1:
                        st.metric("Rows", f"{info['row_count']:,}")
                    with col2:
                        st.metric("Columns", len(info['columns']))
                    with col3:
                        st.metric("Source", info['source_type'])
                    with col4:
                        st.metric("Created", info['created_at'][:19])
                    
                    # Column details
                    if st.checkbox("📋 Show Column Details", key=f"cols_{table_name}"):
                        col_df = pd.DataFrame(info['columns'], columns=['Column Name'])
                        if 'column_types' in info:
                            col_df['Data Type'] = info['column_types']
                        st.dataframe(col_df, use_container_width=True)
                    
                    # Sample data
                    if st.checkbox("👀 Show Sample Data (10 rows)", key=f"sample_{table_name}"):
                        conn = get_duckdb_connection()
                        sample_df = conn.execute(f"SELECT * FROM {table_name} LIMIT 10").df()
                        st.dataframe(sample_df, use_container_width=True)
                    
                    # Export options
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button(f"📥 Export CSV", key=f"export_csv_{table_name}"):
                            conn = get_duckdb_connection()
                            export_df = conn.execute(f"SELECT * FROM {table_name}").df()
                            csv = export_df.to_csv(index=False)
                            st.download_button(
                                label="💾 Download CSV",
                                data=csv,
                                file_name=f"{table_name}.csv",
                                mime="text/csv"
                            )
                    
                    with col2:
                        if st.button(f"🗑️ Delete Table", key=f"delete_{table_name}"):
                            conn = get_duckdb_connection()
                            try:
                                conn.execute(f"DROP TABLE IF EXISTS {table_name}")
                                del st.session_state.data_tables[table_name]
                                st.success(f"✅ Deleted table {table_name}")
                                st.rerun()
                            except Exception as e:
                                st.error(f"❌ Failed to delete: {e}")

def show_database_connections_page():
    """Database connections management"""
    st.header("🔗 Database Connections")
    
    st.info("ℹ️ **Note:** This page is for connecting to **external database servers** (like PostgreSQL, MySQL). If you just want to analyze uploaded files (Excel, CSV), you can skip this page and go directly to **Advanced VQL Builder** or **Enhanced Visualizations** after uploading your files in the **Data Sources** page.")

    if not st.session_state.enhanced_features_enabled:
        st.warning("⚠️ Database connections require enhanced features. Enable dependencies to use this feature.")
        return
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("➕ New Database Connection")
        
        # Connection form
        with st.form("new_connection"):
            col1, col2 = st.columns(2)
            
            with col1:
                conn_type = st.selectbox("Database Type", 
                    ["postgresql", "mysql", "mongodb", "redis"], 
                    help="Select database type to connect to")
                
                host = st.text_input("Host", value="localhost", help="Database server hostname or IP")
                port = st.number_input("Port", value=5432 if conn_type == "postgresql" 
                                     else 3306 if conn_type == "mysql" 
                                     else 27017 if conn_type == "mongodb" 
                                     else 6379, help="Database port")
            
            with col2:
                database = st.text_input("Database Name", help="Database or collection name")
                username = st.text_input("Username", help="Database username")
                password = st.text_input("Password", type="password", help="Database password")
            
            ssl_enabled = st.checkbox("Enable SSL/TLS", help="Use secure connection")
            connection_name = st.text_input("Connection Name", 
                value=f"{conn_type}_{database}", help="Friendly name for this connection")
            
            submitted = st.form_submit_button("🔗 Test Connection", type="primary")
            
            if submitted:
                if not all([host, database, connection_name]):
                    st.error("❌ Please fill in all required fields")
                else:
                    try:
                        # Test connection
                        config = DatabaseConfig(
                            connection_type=conn_type,
                            host=host,
                            port=int(port),
                            database=database,
                            username=username,
                            password=password,
                            ssl_enabled=ssl_enabled
                        )
                        
                        connector = ConnectorFactory.create_connector(config)
                        
                        # connect() will raise exception on failure
                        connector.connect()
                        st.success("✅ Connection successful!")
                        
                        # Get schema information
                        try:
                            schema = connector.get_schema()
                            st.write(f"📊 Database schema: {len(schema)} tables/collections found")
                            
                            # Save connection
                            st.session_state.database_connections[connection_name] = {
                                'config': config.__dict__,
                                'type': conn_type,
                                'created_at': datetime.now().isoformat(),
                                'status': 'active'
                            }
                            
                            st.success(f"✅ Connection saved as '{connection_name}'")
                            
                            # Show preview of tables/collections
                            if st.checkbox("👀 Show Schema Preview"):
                                for name, info in schema.items():
                                    with st.expander(f"📋 {name}"):
                                        if isinstance(info, list):
                                            # Regular table with columns
                                            col_df = pd.DataFrame(info)
                                            st.dataframe(col_df)
                                        else:
                                            st.json(info)
                            
                            # Quick query test
                            if conn_type in ['postgresql', 'mysql']:
                                try:
                                    test_data = connector.fetch_data("SELECT 1 as test", 1)
                                    st.write("📊 Quick query test successful")
                                except Exception as e:
                                    st.warning(f"⚠️ Query test failed: {e}")
                                
                        except Exception as e:
                            st.warning(f"⚠️ Connection established but schema retrieval failed: {e}")
                        
                        connector.disconnect()
                
                    except Exception as e:
                        st.error(f"❌ Connection failed: {str(e)}")
    
    with col2:
        st.subheader("🔌 Active Connections")
        
        if st.session_state.database_connections:
            for conn_name, conn_info in st.session_state.database_connections.items():
                with st.expander(f"🔗 {conn_name}"):
                    st.write(f"**Type:** {conn_info['type']}")
                    st.write(f"**Database:** {conn_info['config']['database']}")
                    st.write(f"**Host:** {conn_info['config']['host']}:{conn_info['config']['port']}")
                    st.write(f"**Status:** {conn_info['status']}")
                    st.write(f"**Created:** {conn_info['created_at'][:19]}")
                    
                    if st.button(f"🗑️ Remove", key=f"remove_{conn_name}"):
                        del st.session_state.database_connections[conn_name]
                        st.success(f"✅ Removed connection {conn_name}")
                        st.rerun()
        else:
            st.info("💡 No active database connections. Create one to get started.")
    
    # Connection testing section
    if st.session_state.database_connections:
        st.subheader("🧪 Test Connections")
        
        for conn_name, conn_info in st.session_state.database_connections.items():
            if st.button(f"🔍 Test {conn_name}"):
                try:
                    config = DatabaseConfig(**conn_info['config'])
                    connector = ConnectorFactory.create_connector(config)
                    
                    if connector.connect():
                        st.success(f"✅ {conn_name} is working!")
                        
                        # Quick data test
                        if conn_info['type'] in ['postgresql', 'mysql']:
                            try:
                                test_data = connector.fetch_data("SELECT 1 as test", 1)
                                st.write("📊 Quick query test successful")
                            except Exception as e:
                                st.warning(f"⚠️ Query test failed: {e}")
                        
                        connector.disconnect()
                    else:
                        st.error(f"❌ {conn_name} connection failed")
                
                except Exception as e:
                    st.error(f"❌ {conn_name} test failed: {e}")

def show_advanced_vql_page():
    """Advanced VQL builder with enhanced features"""
    st.header("🔍 Advanced VQL Builder")
    
    if not st.session_state.data_tables:
        st.warning("⚠️ Please load some data first in the Data Sources page")
        return
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.subheader("🔧 VQL Query Builder")
        
        # Select data source
        data_sources = list(st.session_state.data_tables.keys())
        if st.session_state.database_connections:
            data_sources.extend([f"db:{name}" for name in st.session_state.database_connections.keys()])
        
        selected_source = st.selectbox("Select Data Source", data_sources)
        
        if selected_source.startswith('db:'):
            db_conn_name = selected_source[3:]
            st.info(f"📊 Connected to database: {db_conn_name}")
            # Note: In a real implementation, you would fetch schema from the database
        else:
            st.info(f"📁 Loaded table: {selected_source}")
            table_info = st.session_state.data_tables[selected_source]
    
    with col2:
        st.subheader("⚡ Quick Actions")
        
        if st.button("🚀 Build Sample Queries"):
            st.session_state.show_sample_queries = True
    
    # VQL Builder Interface
    if selected_source:
        # Initialize VQL configuration
        if 'current_vql' not in st.session_state:
            st.session_state.current_vql = {
                "version": "1.0",
                "dataSources": [{"id": selected_source, "type": "table" if not selected_source.startswith('db:') else "query"}],
                "transforms": [],
                "visual": {
                    "type": "table",
                    "params": {}
                }
            }
        
        # Transform builder
        st.markdown("### 📋 Query Transforms")
        
        # Add transform options
        transform_type = st.selectbox(
            "Add Transform",
            ["Select transform type", "filter", "aggregate", "calculate", "window", "sort", "join", "pivot"]
        )
        
        if transform_type != "Select transform type":
            if transform_type == "filter":
                show_filter_transform_ui()
            elif transform_type == "aggregate":
                show_aggregate_transform_ui(selected_source)
            elif transform_type == "sort":
                show_sort_transform_ui(selected_source)
            # Add other transform UIs...
        
        # Visual configuration
        st.markdown("### 📊 Visual Configuration")
        
        col1, col2 = st.columns(2)
        
        with col1:
            visual_type = st.selectbox(
                "Chart Type",
                ["table", "bar", "line", "scatter", "pie", "heatmap"]
                + (["sankey", "radar", "waterfall", "funnel"] if st.session_state.enhanced_features_enabled else [])
            )
        
        with col2:
            if visual_type != "table":
                chart_params = {}
                
                if visual_type in ["bar", "line", "scatter"]:
                    x_axis = st.selectbox("X-axis", table_info['columns'] if not selected_source.startswith('db:') else [])
                    y_axis = st.selectbox("Y-axis", table_info['columns'] if not selected_source.startswith('db:') else [])
                    chart_params = {"x": x_axis, "y": y_axis}
                
                # Update visual config
                st.session_state.current_vql['visual'] = {
                    'type': visual_type,
                    'params': chart_params
                }
        
        # Execute query
        if st.button("🚀 Execute VQL Query", type="primary"):
            try:
                vql_json = json.dumps(st.session_state.current_vql)
                
                if selected_source.startswith('db:'):
                    st.warning("⚠️ Database queries not yet implemented in this MVP")
                else:
                    result = process_vql_query(vql_json, selected_source)
                    
                    if result['success']:
                        st.success("✅ Query executed successfully!")
                        
                        # Show results
                        st.subheader("📊 Query Results")
                        
                        if st.session_state.current_vql['visual']['type'] == 'table':
                            st.dataframe(result['data'], use_container_width=True)
                        else:
                            fig = create_visualization(result['data'], st.session_state.current_vql['visual'])
                            if fig:
                                st.plotly_chart(fig, use_container_width=True)
                        
                        # Show query details
                        with st.expander("📝 Query Details"):
                            if 'sql' in result:
                                st.code(result['sql'], language='sql')
                            st.metric("Rows Returned", len(result['data']))
                        
                        # Save query option
                        if st.button("💾 Save Query"):
                            query_name = f"vql_query_{len(st.session_state.vql_queries) + 1}"
                            st.session_state.vql_queries[query_name] = {
                                'vql': st.session_state.current_vql,
                                'source': selected_source,
                                'created_at': datetime.now().isoformat()
                            }
                            st.success(f"✅ Saved as '{query_name}'")
                    
                    else:
                        st.error(f"❌ Query failed: {result['error']}")
            
            except Exception as e:
                st.error(f"❌ Execution failed: {str(e)}")
        
        # Show current VQL
        with st.expander("🔍 Current VQL Configuration"):
            st.json(st.session_state.current_vql)

def show_filter_transform_ui():
    """Filter transform UI component"""
    st.markdown("#### 🔍 Filter Configuration")
    
    # Number of filters
    num_filters = st.number_input("Number of filters", min_value=1, max_value=5, value=1)
    
    filter_conditions = []
    
    for i in range(num_filters):
        col1, col2, col3 = st.columns([2, 1, 2])
        
        with col1:
            column = st.selectbox(f"Column {i+1}", table_info['columns'] if not selected_source.startswith('db:') else [])
        
        with col2:
            operator = st.selectbox("Operator", [">=", "<=", "==", "!=", "contains", "in"], key=f"op_{i}")
        
        with col3:
            if operator == "in":
                values = st.text_input("Values (comma-separated)", key=f"val_{i}")
                value = values
            else:
                value = st.text_input("Value", key=f"val_{i}")
        
        if column and value:
            filter_conditions.append({
                "column": column,
                "operator": operator,
                "value": value
            })
    
    if filter_conditions:
        # Add filter to current VQL
        if 'filter' in [t['type'] for t in st.session_state.current_vql['transforms']]:
            # Replace existing filter
            for t in st.session_state.current_vql['transforms']:
                if t['type'] == 'filter':
                    if len(filter_conditions) == 1:
                        t['expression'] = filter_conditions[0]
                    else:
                        t['expression'] = {"and": filter_conditions}
        else:
            # Add new filter
            if len(filter_conditions) == 1:
                st.session_state.current_vql['transforms'].append({
                    "type": "filter",
                    "expression": filter_conditions[0]
                })
            else:
                st.session_state.current_vql['transforms'].append({
                    "type": "filter",
                    "expression": {"and": filter_conditions}
                })
        
        st.success("✅ Filter added to query!")

def show_aggregate_transform_ui(selected_source):
    """Aggregate transform UI component"""
    st.markdown("#### 📊 Aggregate Configuration")
    
    table_info = st.session_state.data_tables[selected_source]
    
    # Group by columns
    group_by_cols = st.multiselect("Group by columns", table_info['columns'])
    
    # Measures
    st.markdown("**Measures (aggregations)**")
    num_measures = st.number_input("Number of measures", min_value=0, max_value=5, value=0)
    
    measures = []
    for i in range(num_measures):
        col1, col2, col3 = st.columns([2, 1, 2])
        
        with col1:
            column = st.selectbox(f"Measure {i+1} Column", table_info['columns'], key=f"agg_col_{i}")
        
        with col2:
            function = st.selectbox("Function", ["sum", "avg", "count", "min", "max"], key=f"agg_func_{i}")
        
        with col3:
            alias = st.text_input("Alias", value=f"{function}_{column}", key=f"agg_alias_{i}")
        
        if column and function:
            measures.append({
                "function": function,
                "column": column,
                "alias": alias
            })
    
    if group_by_cols or measures:
        st.session_state.current_vql['transforms'].append({
            "type": "aggregate",
            "groupBy": group_by_cols,
            "measures": measures
        })
        
        st.success("✅ Aggregate transform added!")

def show_sort_transform_ui(selected_source):
    """Sort transform UI component"""
    st.markdown("#### ↕️ Sort Configuration")
    
    table_info = st.session_state.data_tables[selected_source]
    
    sort_field = st.selectbox("Sort by", table_info['columns'])
    sort_direction = st.selectbox("Direction", ["asc", "desc"])
    
    if sort_field:
        # Remove existing sort transform
        st.session_state.current_vql['transforms'] = [
            t for t in st.session_state.current_vql['transforms'] if t['type'] != 'sort'
        ]
        
        # Add new sort transform
        st.session_state.current_vql['transforms'].append({
            "type": "sort",
            "field": sort_field,
            "direction": sort_direction
        })
        
        st.success("✅ Sort transform added!")

def show_enhanced_visualizations_page():
    """Enhanced visualizations page with advanced chart types"""
    st.header("📊 Enhanced Visualizations")
    
    if not st.session_state.vql_queries:
        st.info("💡 Create some queries first in the VQL Builder.")
        return
    
    # Visualization gallery
    st.subheader("🎨 Visualization Gallery")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        selected_query = st.selectbox("Select Query", list(st.session_state.vql_queries.keys()))
    
    with col2:
        # Quick visualization types
        viz_types = [
            "table", "bar", "line", "scatter", "pie", "heatmap",
            "sankey", "radar", "waterfall", "funnel", "box_violin", 
            "correlation", "treemap", "gauge", "network", "wordcloud"
        ]
        
        quick_viz_type = st.selectbox("Quick Chart", viz_types, index=1)
    
    if selected_query:
        query_info = st.session_state.vql_queries[selected_query]
        
        st.markdown(f"**Query:** {selected_query} | **Source:** {query_info['source']} | **Created:** {query_info['created_at']}")
        
        # Execute query
        vql_json = json.dumps(query_info['vql'])
        result = process_vql_query(vql_json, query_info['source'])
        
        if result['success']:
            data_df = result['data']
            
            # Show data preview
            if st.checkbox("👀 Show Data Preview"):
                st.dataframe(data_df.head(10), use_container_width=True)
            
            # Create visualization
            st.subheader("📊 Visualization")
            
            if quick_viz_type == "table":
                st.dataframe(data_df, use_container_width=True)
            else:
                try:
                    if quick_viz_type in ["bar", "line", "scatter"]:
                        # Auto-detect columns for basic charts
                        numeric_cols = data_df.select_dtypes(include=[np.number]).columns.tolist()
                        text_cols = data_df.select_dtypes(include=['object']).columns.tolist()
                        
                        if numeric_cols and text_cols:
                            fig = px.bar(data_df, x=text_cols[0], y=numeric_cols[0]) if quick_viz_type == "bar" else \
                                  px.line(data_df, x=text_cols[0], y=numeric_cols[0]) if quick_viz_type == "line" else \
                                  px.scatter(data_df, x=numeric_cols[0], y=numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0])
                            
                            st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.warning("⚠️ Need both numeric and text columns for this chart type")
                    
                    elif quick_viz_type == "pie":
                        if len(data_df.columns) >= 2:
                            fig = px.pie(data_df, names=data_df.columns[0], values=data_df.columns[1])
                            st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.warning("⚠️ Need at least 2 columns for pie chart")
                    
                    elif quick_viz_type == "heatmap":
                        numeric_data = data_df.select_dtypes(include=[np.number])
                        if not numeric_data.empty:
                            fig = px.imshow(numeric_data.corr())
                            st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.warning("⚠️ No numeric columns found for correlation heatmap")
                    
                    else:
                        # Try enhanced visualization
                        if st.session_state.enhanced_features_enabled:
                            visualizer = AdvancedVisualizer()
                            
                            # Simple enhanced visualizations
                            if quick_viz_type == "correlation":
                                fig = visualizer.create_heatmap_correlation(data_df)
                                st.plotly_chart(fig, use_container_width=True)
                            elif quick_viz_type == "gauge":
                                # Create gauge for first numeric column
                                numeric_cols = data_df.select_dtypes(include=[np.number]).columns
                                if len(numeric_cols) > 0:
                                    value = data_df[numeric_cols[0]].mean()
                                    fig = visualizer.create_gauge_chart(value, f"Average {numeric_cols[0]}")
                                    st.plotly_chart(fig, use_container_width=True)
                                else:
                                    st.warning("⚠️ No numeric columns found for gauge chart")
                            else:
                                st.info(f"🎨 {quick_viz_type} chart type - create custom configuration in VQL Builder")
                        else:
                            st.info(f"💡 {quick_viz_type} - Use VQL Builder for advanced configurations")
                
                except Exception as e:
                    st.error(f"❌ Visualization failed: {str(e)}")
        
        # Chart configuration options
        st.markdown("### ⚙️ Chart Configuration")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            chart_width = st.slider("Chart Width", 400, 1200, 800)
            chart_height = st.slider("Chart Height", 300, 800, 500)
        
        with col2:
            show_legend = st.checkbox("Show Legend", value=True)
            show_grid = st.checkbox("Show Grid", value=True)
        
        with col3:
            theme = st.selectbox("Theme", ["plotly", "plotly_white", "plotly_dark", "ggplot2"])

def show_dashboard_studio_page():
    """Enhanced dashboard builder and management"""
    st.header("🎯 Dashboard Studio")
    
    if not st.session_state.vql_queries:
        st.info("💡 Create some queries first before building dashboards.")
        return
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("🏗️ Build Dashboard")
        
        # Dashboard configuration
        dashboard_name = st.text_input("Dashboard Name", 
            value=f"dashboard_{len(st.session_state.dashboards) + 1}")
        
        # Query selection
        selected_queries = st.multiselect(
            "Select Visualizations",
            list(st.session_state.vql_queries.keys()),
            default=list(st.session_state.vql_queries.keys())[:4] if len(st.session_state.vql_queries) >= 4 else list(st.session_state.vql_queries.keys())
        )
        
        # Layout configuration
        layout_type = st.selectbox("Layout Type", ["grid", "vertical", "horizontal"])
        
        # Dashboard options
        col1, col2 = st.columns(2)
        
        with col1:
            auto_refresh = st.checkbox("Auto-refresh data", help="Automatically refresh dashboard data")
            refresh_interval = st.number_input("Refresh Interval (seconds)", min_value=5, max_value=3600, value=60, disabled=not auto_refresh)
        
        with col2:
            show_filters = st.checkbox("Show Interactive Filters", help="Add filter controls to dashboard")
            enable_download = st.checkbox("Enable Data Export", help="Allow users to export dashboard data")
    
    with col2:
        st.subheader("🎨 Dashboard Preview")
        
        if st.button("🚀 Create Dashboard", type="primary"):
            if selected_queries:
                dashboard_config = {
                    'name': dashboard_name,
                    'layout': layout_type,
                    'queries': selected_queries,
                    'options': {
                        'auto_refresh': auto_refresh,
                        'refresh_interval': refresh_interval,
                        'show_filters': show_filters,
                        'enable_download': enable_download
                    },
                    'created_at': datetime.now().isoformat()
                }
                
                st.session_state.dashboards[dashboard_name] = dashboard_config
                st.success(f"✅ Dashboard '{dashboard_name}' created!")
        
        # Dashboard stats
        if st.session_state.dashboards:
            st.metric("Total Dashboards", len(st.session_state.dashboards))
            
            total_queries = sum(len(dash['queries']) for dash in st.session_state.dashboards.values())
            st.metric("Total Visualizations", total_queries)
    
    # Dashboard gallery
    if st.session_state.dashboards:
        st.subheader("📁 Dashboard Gallery")
        
        for dash_name, dash_config in st.session_state.dashboards.items():
            with st.expander(f"📊 {dash_name}", expanded=False):
                col1, col2, col3, col4 = st.columns(4)
                
                with col1:
                    st.write(f"**Layout:** {dash_config['layout']}")
                with col2:
                    st.write(f"**Visuals:** {len(dash_config['queries'])}")
                with col3:
                    st.write(f"**Created:** {dash_config['created_at'][:10]}")
                with col4:
                    if st.button(f"👁️ View", key=f"view_{dash_name}"):
                        st.session_state.current_dashboard = dash_name
                
                # Dashboard options
                options = dash_config.get('options', {})
                st.write(f"**Auto-refresh:** {options.get('auto_refresh', False)} | **Filters:** {options.get('show_filters', False)} | **Export:** {options.get('enable_download', False)}")
                
                # Quick actions
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button(f"✏️ Edit", key=f"edit_{dash_name}"):
                        st.info("🏗️ Dashboard editor coming in next phase!")
                
                with col2:
                    if st.button(f"📋 Duplicate", key=f"duplicate_{dash_name}"):
                        new_name = f"{dash_name}_copy"
                        st.session_state.dashboards[new_name] = dash_config.copy()
                        st.session_state.dashboards[new_name]['name'] = new_name
                        st.success(f"✅ Duplicated as '{new_name}'")
                
                with col3:
                    if st.button(f"🗑️ Delete", key=f"delete_dash_{dash_name}"):
                        del st.session_state.dashboards[dash_name]
                        st.success(f"✅ Deleted dashboard '{dash_name}'")
                        st.rerun()
    
    # Display current dashboard
    if hasattr(st.session_state, 'current_dashboard'):
        current_dashboard = st.session_state.current_dashboard
        
        if current_dashboard in st.session_state.dashboards:
            st.subheader(f"📊 {current_dashboard} Dashboard")
            
            dash_config = st.session_state.dashboards[current_dashboard]
            queries = dash_config['queries']
            layout = dash_config['layout']
            
            # Dashboard filters (if enabled)
            if dash_config['options'].get('show_filters', False):
                st.markdown("### 🔍 Dashboard Filters")
                # Filter UI would go here
            
            # Layout visualizations
            if layout == "grid":
                cols = st.columns(2)
            elif layout == "vertical":
                cols = [st.container()]
            else:
                cols = st.columns(len(queries))
            
            for i, query_name in enumerate(queries):
                with cols[i % len(cols)]:
                    st.markdown(f"**{query_name}**")
                    
                    # Execute query
                    query_info = st.session_state.vql_queries[query_name]
                    vql_json = json.dumps(query_info['vql'])
                    result = process_vql_query(vql_json, query_info['source'])
                    
                    if result['success']:
                        data_df = result['data']
                        
                        # Create visualization
                        if query_info['vql']['visual']['type'] == 'table':
                            st.dataframe(data_df, use_container_width=True)
                        else:
                            fig = create_visualization(data_df, query_info['vql']['visual'])
                            if fig:
                                st.plotly_chart(fig, use_container_width=True)
                        
                        # Download option (if enabled)
                        if dash_config['options'].get('enable_download', False):
                            csv = data_df.to_csv(index=False)
                            st.download_button(
                                f"📥 Download {query_name}",
                                csv,
                                file_name=f"{query_name}.csv",
                                mime="text/csv"
                            )
                    else:
                        st.error(f"❌ Query failed: {result.get('error', 'Unknown error')}")

def show_performance_analytics_page():
    """Performance analytics and optimization"""
    st.header("⚡ Performance Analytics")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("📊 System Performance")
        
        # Performance metrics
        if st.session_state.data_tables:
            total_rows = sum(info['row_count'] for info in st.session_state.data_tables.values())
            total_columns = sum(len(info['columns']) for info in st.session_state.data_tables.values())
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("Total Data Rows", f"{total_rows:,}")
            with col2:
                st.metric("Total Columns", total_columns)
            with col3:
                avg_rows = total_rows // len(st.session_state.data_tables) if st.session_state.data_tables else 0
                st.metric("Avg Rows per Table", f"{avg_rows:,}")
        
        # Query performance
        if st.session_state.vql_queries:
            st.markdown("### 🕒 Query Performance")
            
            for query_name, query_info in st.session_state.vql_queries.items():
                with st.expander(f"🔍 {query_name}"):
                    st.write(f"**Source:** {query_info['source']}")
                    st.write(f"**Created:** {query_info['created_at']}")
                    
                    # Test query performance
                    if st.button(f"⚡ Test Performance", key=f"perf_{query_name}"):
                        try:
                            import time
                            
                            start_time = time.time()
                            vql_json = json.dumps(query_info['vql'])
                            result = process_vql_query(vql_json, query_info['source'])
                            end_time = time.time()
                            
                            execution_time = end_time - start_time
                            
                            if result['success']:
                                st.success(f"✅ Query executed in {execution_time:.3f} seconds")
                                st.metric("Rows Returned", len(result['data']))
                                st.metric("Memory Usage", f"{result['data'].memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB")
                            else:
                                st.error(f"❌ Query failed: {result['error']}")
                        
                        except Exception as e:
                            st.error(f"❌ Performance test failed: {str(e)}")
    
    with col2:
        st.subheader("🚀 Optimization Tips")
        
        st.markdown("""
        ### 💡 Performance Recommendations
        
        **📁 Data Loading:**
        - Use appropriate file formats (Parquet > CSV)
        - Limit initial data to what's needed
        - Compress large datasets
        
        **🔍 Query Optimization:**
        - Filter data early in VQL pipeline
        - Use appropriate aggregations
        - Avoid unnecessary transformations
        
        **📊 Visualization:**
        - Limit data points for large datasets
        - Use appropriate chart types
        - Enable data sampling for previews
        
        **💾 Memory Management:**
        - Clear unused data tables
        - Use data types efficiently
        - Monitor memory usage
        """)
    
    # Performance testing
    st.subheader("🧪 Performance Testing")
    
    if st.button("🏃 Run Performance Test"):
        if not st.session_state.data_tables:
            st.warning("⚠️ No data loaded for performance testing")
        else:
            # Test with largest table
            largest_table = max(st.session_state.data_tables.items(), key=lambda x: x[1]['row_count'])
            table_name, table_info = largest_table
            
            st.info(f"Testing with table: {table_name} ({table_info['row_count']:,} rows)")
            
            try:
                import time
                
                # Simple query test
                start_time = time.time()
                
                conn = get_duckdb_connection()
                test_query = f"SELECT COUNT(*) FROM {table_name}"
                result = conn.execute(test_query).fetchone()
                
                end_time = time.time()
                execution_time = end_time - start_time
                
                st.success(f"✅ Basic query executed in {execution_time:.3f} seconds")
                st.metric("Result", result[0])
                
                # Data scan test
                start_time = time.time()
                
                scan_query = f"SELECT * FROM {table_name} LIMIT 1000"
                scan_result = conn.execute(scan_query).df()
                
                end_time = time.time()
                scan_time = end_time - start_time
                
                st.success(f"✅ Data scan (1000 rows) in {scan_time:.3f} seconds")
                st.metric("Rows Scanned", len(scan_result))
                
                # Performance summary
                st.subheader("📊 Performance Summary")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if execution_time < 0.1:
                        st.success("🟢 Excellent")
                    elif execution_time < 1:
                        st.warning("🟡 Good")
                    else:
                        st.error("🔴 Needs optimization")
                
                with col2:
                    if scan_time < 0.5:
                        st.success("🟢 Excellent")
                    elif scan_time < 2:
                        st.warning("🟡 Good")
                    else:
                        st.error("🔴 Needs optimization")
                
                with col3:
                    mem_usage = scan_result.memory_usage(deep=True).sum() / 1024 / 1024
                    if mem_usage < 10:
                        st.success("🟢 Efficient")
                    elif mem_usage < 50:
                        st.warning("🟡 Moderate")
                    else:
                        st.error("🔴 High memory")
                
                st.metric("Memory Usage", f"{mem_usage:.2f} MB")
            
            except Exception as e:
                st.error(f"❌ Performance test failed: {str(e)}")

def show_settings_admin_page():
    """Enhanced settings and administration"""
    st.header("🛠️ Settings & Administration")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.subheader("⚙️ Application Settings")
        
        # Data settings
        with st.expander("📁 Data Settings", expanded=True):
            col1, col2 = st.columns(2)
            
            with col1:
                max_file_size = st.number_input("Max File Size (MB)", min_value=10, max_value=1000, value=100)
                max_rows_query = st.number_input("Max Rows per Query", min_value=1000, max_value=10000000, value=1000000)
            
            with col2:
                auto_cache = st.checkbox("Enable Query Caching", value=True)
                cache_ttl = st.number_input("Cache TTL (seconds)", min_value=60, max_value=86400, value=3600, disabled=not auto_cache)
        
        # Visualization settings
        with st.expander("📊 Visualization Settings"):
            col1, col2 = st.columns(2)
            
            with col1:
                default_chart_width = st.number_input("Default Chart Width", min_value=400, max_value=2000, value=800)
                default_chart_height = st.number_input("Default Chart Height", min_value=300, max_value=1200, value=500)
            
            with col2:
                enable_animations = st.checkbox("Enable Chart Animations", value=True)
                max_data_points = st.number_input("Max Data Points per Chart", min_value=1000, max_value=100000, value=10000)
        
        # Performance settings
        with st.expander("⚡ Performance Settings"):
            col1, col2 = st.columns(2)
            
            with col1:
                duckdb_memory_limit = st.selectbox("DuckDB Memory Limit", ["1GB", "2GB", "4GB", "8GB"], index=1)
                enable_parallel_processing = st.checkbox("Enable Parallel Processing", value=True)
            
            with col2:
                max_concurrent_queries = st.number_input("Max Concurrent Queries", min_value=1, max_value=20, value=5)
                query_timeout = st.number_input("Query Timeout (seconds)", min_value=10, max_value=300, value=60)
    
    with col2:
        st.subheader("📊 System Information")
        
        # System stats
        if st.session_state.data_tables:
            total_rows = sum(info['row_count'] for info in st.session_state.data_tables.values())
            st.metric("Total Data Rows", f"{total_rows:,}")
        
        if st.session_state.vql_queries:
            st.metric("Saved Queries", len(st.session_state.vql_queries))
        
        if st.session_state.dashboards:
            st.metric("Dashboards", len(st.session_state.dashboards))
        
        if st.session_state.database_connections:
            st.metric("Database Connections", len(st.session_state.database_connections))
        
        # Session info
        st.markdown("### 🔧 Session Information")
        st.write(f"**Enhanced Features:** {'✅ Enabled' if st.session_state.enhanced_features_enabled else '❌ Disabled'}")
        st.write(f"**Session ID:** {id(st.session_state)}")
        st.write(f"**Last Updated:** {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Data management
    st.subheader("💾 Data Management")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("📤 Export All Data", type="secondary"):
            export_data = {
                'data_tables': st.session_state.data_tables,
                'vql_queries': st.session_state.vql_queries,
                'dashboards': st.session_state.dashboards,
                'database_connections': st.session_state.database_connections,
                'exported_at': datetime.now().isoformat(),
                'version': '2.0'
            }
            
            st.download_button(
                label="💾 Download Export",
                data=json.dumps(export_data, indent=2),
                file_name=f"powerpy_enhanced_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    with col2:
        # Import functionality
        uploaded_config = st.file_uploader("📥 Import Configuration", type=['json'], key="import_config")
        
        if uploaded_config is not None:
            try:
                config_data = json.loads(uploaded_config.getvalue().decode())
                
                if st.button("🔄 Import Configuration", type="secondary"):
                    if 'data_tables' in config_data:
                        st.session_state.data_tables.update(config_data['data_tables'])
                    if 'vql_queries' in config_data:
                        st.session_state.vql_queries.update(config_data['vql_queries'])
                    if 'dashboards' in config_data:
                        st.session_state.dashboards.update(config_data['dashboards'])
                    if 'database_connections' in config_data:
                        st.session_state.database_connections.update(config_data['database_connections'])
                    
                    st.success("✅ Configuration imported successfully!")
                    st.rerun()
            
            except Exception as e:
                st.error(f"❌ Import failed: {str(e)}")
    
    with col3:
        if st.button("🧹 Clear All Data", type="secondary"):
            if st.checkbox("Confirm deletion"):
                st.session_state.data_tables.clear()
                st.session_state.vql_queries.clear()
                st.session_state.dashboards.clear()
                st.session_state.database_connections.clear()
                st.success("✅ All data cleared!")
                st.rerun()
    
    # System maintenance
    st.subheader("🔧 System Maintenance")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        if st.button("🔄 Refresh Cache"):
            st.cache_data.clear()
            st.success("✅ Cache cleared!")
    
    with col2:
        if st.button("📊 Generate Report"):
            report = generate_system_report()
            st.download_button(
                label="📥 Download Report",
                data=report,
                file_name=f"powerpy_system_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt",
                mime="text/plain"
            )
    
    with col3:
        if st.button("🧪 Run Diagnostics"):
            diagnostics = run_system_diagnostics()
            
            if diagnostics['status'] == 'ok':
                st.success("✅ System diagnostics passed")
            else:
                st.warning("⚠️ System issues detected")
            
            with st.expander("📋 Diagnostic Details"):
                st.json(diagnostics)

def generate_system_report():
    """Generate system report"""
    report = f"""
PowerPy Enhanced System Report
Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{'='*50}

DATA SUMMARY:
- Total Data Tables: {len(st.session_state.data_tables)}
- Total Saved Queries: {len(st.session_state.vql_queries)}
- Total Dashboards: {len(st.session_state.dashboards)}
- Database Connections: {len(st.session_state.database_connections)}

ENHANCED FEATURES:
- Status: {'Enabled' if st.session_state.enhanced_features_enabled else 'Disabled'}

PERFORMANCE:
- DuckDB Connection: {'Active' if get_duckdb_connection() else 'Inactive'}
- VQL Executor: {'Available' if get_vql_executor() else 'Not Available'}
"""
    
    return report

def run_system_diagnostics():
    """Run system diagnostics"""
    diagnostics = {
        'status': 'ok',
        'timestamp': datetime.now().isoformat(),
        'checks': {}
    }
    
    # Check DuckDB connection
    try:
        conn = get_duckdb_connection()
        conn.execute("SELECT 1").fetchone()
        diagnostics['checks']['duckdb'] = {'status': 'ok', 'message': 'DuckDB connection working'}
    except Exception as e:
        diagnostics['checks']['duckdb'] = {'status': 'error', 'message': str(e)}
        diagnostics['status'] = 'error'
    
    # Check enhanced features
    diagnostics['checks']['enhanced_features'] = {
        'status': 'ok' if st.session_state.enhanced_features_enabled else 'warning',
        'message': 'Enhanced features available' if st.session_state.enhanced_features_enabled else 'Enhanced features not available'
    }
    
    # Check data integrity
    if st.session_state.data_tables:
        for table_name, table_info in st.session_state.data_tables.items():
            try:
                conn = get_duckdb_connection()
                count = conn.execute(f"SELECT COUNT(*) FROM {table_name}").fetchone()[0]
                if count != table_info['row_count']:
                    diagnostics['checks'][f'data_integrity_{table_name}'] = {
                        'status': 'warning',
                        'message': f'Row count mismatch: expected {table_info["row_count"]}, found {count}'
                    }
            except Exception as e:
                diagnostics['checks'][f'data_integrity_{table_name}'] = {
                    'status': 'error',
                    'message': str(e)
                }
                diagnostics['status'] = 'error'
    
    return diagnostics

if __name__ == "__main__":
    main()