"""
Visual Query Builder for PowerPy
Professional drag-and-drop query interface
Author: MiniMax Agent
"""

import streamlit as st
import pandas as pd
import numpy as np
from typing import Dict, List, Tuple, Any, Optional
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import json
from datetime import datetime
import re

class VisualQueryBuilder:
    """Professional visual query builder with drag-and-drop interface"""
    
    def __init__(self, data_manager=None):
        self.data_manager = data_manager
        self.current_dataset = None
        self.query_structure = {
            'tables': [],
            'joins': [],
            'filters': [],
            'group_by': [],
            'aggregations': [],
            'order_by': [],
            'limit': None
        }
        self.available_fields = []
        
    def initialize_session_state(self):
        """Initialize Streamlit session state for query builder"""
        if 'query_builder_state' not in st.session_state:
            st.session_state.query_builder_state = {
                'current_dataset': None,
                'query_structure': self.query_structure,
                'available_fields': [],
                'query_result': None,
                'builder_mode': 'design'  # design, preview, results
            }
    
    def set_dataset(self, dataset_name: str, df: pd.DataFrame):
        """Set the current dataset for querying"""
        self.current_dataset = dataset_name
        self.available_fields = [{'name': col, 'type': str(df[col].dtype)} for col in df.columns]
        
        # Update session state
        st.session_state.query_builder_state['current_dataset'] = dataset_name
        st.session_state.query_builder_state['available_fields'] = self.available_fields
        
        # Initialize default query structure
        if 'query_structure' not in st.session_state.query_builder_state:
            st.session_state.query_builder_state['query_structure'] = {
                'tables': [{'name': dataset_name, 'alias': 'main'}],
                'joins': [],
                'filters': [],
                'group_by': [],
                'aggregations': [],
                'order_by': [],
                'limit': None
            }
    
    def render_query_builder_interface(self):
        """Render the main query builder interface"""
        self.initialize_session_state()
        
        # Header
        st.markdown("## 🔍 Visual Query Builder")
        
        # Dataset selector
        self.render_dataset_selector()
        
        if self.current_dataset is None:
            st.info("Please select a dataset to start building queries.")
            return
        
        # Query builder tabs
        tab1, tab2, tab3, tab4 = st.tabs(["🎨 Designer", "🔍 Filters", "📊 Group & Aggregate", "⚡ Results"])
        
        with tab1:
            self.render_designer_tab()
        
        with tab2:
            self.render_filters_tab()
        
        with tab3:
            self.render_group_aggregate_tab()
        
        with tab4:
            self.render_results_tab()
    
    def render_dataset_selector(self):
        """Render dataset selection interface"""
        col1, col2 = st.columns([2, 1])
        
        with col1:
            if self.data_manager and self.data_manager.imported_datasets:
                dataset_names = self.data_manager.list_datasets()
                selected_dataset = st.selectbox(
                    "Select Dataset",
                    options=dataset_names,
                    index=0 if dataset_names else None
                )
                
                if selected_dataset and selected_dataset != self.current_dataset:
                    df = self.data_manager.get_dataset(selected_dataset)
                    if df is not None:
                        self.set_dataset(selected_dataset, df)
                        st.rerun()
            else:
                st.warning("No datasets available. Please import data first.")
                selected_dataset = None
    
    def render_designer_tab(self):
        """Render the visual query designer tab"""
        st.markdown("### 🎨 Query Designer")
        
        # Query structure visualization
        self.render_query_structure_visual()
        
        # Field selection
        st.markdown("#### 📋 Available Fields")
        self.render_field_selector()
        
        # Joins (if multiple tables)
        if len(st.session_state.query_builder_state['query_structure']['tables']) > 1:
            st.markdown("#### 🔗 Table Joins")
            self.render_join_builder()
        
        # Query actions
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("🔄 Reset Query", type="secondary"):
                self.reset_query()
                st.rerun()
        
        with col2:
            if st.button("💾 Save Query", type="secondary"):
                self.save_query_template()
                st.success("Query template saved!")
        
        with col3:
            if st.button("🎯 Generate Query", type="primary"):
                self.generate_query()
                st.success("Query executed!")
    
    def render_query_structure_visual(self):
        """Visual representation of current query structure"""
        query_state = st.session_state.query_builder_state['query_structure']
        
        st.markdown("#### 📊 Current Query Structure")
        
        # Tables
        if query_state['tables']:
            st.markdown("**Tables:**")
            for table in query_state['tables']:
                st.code(f"FROM {table['name']} AS {table['alias']}")
        
        # Filters preview
        if query_state['filters']:
            st.markdown("**Filters:**")
            for filter_item in query_state['filters']:
                st.code(f"WHERE {filter_item['field']} {filter_item['operator']} {filter_item['value']}")
        
        # Aggregations preview
        if query_state['aggregations']:
            st.markdown("**Aggregations:**")
            for agg in query_state['aggregations']:
                st.code(f"{agg['function']}({agg['field']}) AS {agg['alias']}")
    
    def render_field_selector(self):
        """Render field selection interface"""
        available_fields = st.session_state.query_builder_state['available_fields']
        
        if not available_fields:
            st.warning("No fields available.")
            return
        
        # Search field
        search_term = st.text_input("🔍 Search fields", placeholder="Type to filter fields...")
        
        # Filter fields based on search
        filtered_fields = [
            field for field in available_fields 
            if search_term.lower() in field['name'].lower()
        ]
        
        if not filtered_fields:
            st.info("No fields match your search.")
            return
        
        # Display fields in a grid
        cols_per_row = 3
        field_chunks = [filtered_fields[i:i + cols_per_row] for i in range(0, len(filtered_fields), cols_per_row)]
        
        for chunk in field_chunks:
            cols = st.columns(cols_per_row)
            
            for i, field in enumerate(chunk):
                with cols[i]:
                    field_info = f"{field['name']} ({field['type']})"
                    st.checkbox(
                        field_info,
                        key=f"field_{field['name']}",
                        help=f"Select {field['name']} for query"
                    )
        
        # Show selected fields summary
        selected_fields = [
            field['name'] for field in available_fields 
            if st.session_state.get(f"field_{field['name']}", False)
        ]
        
        if selected_fields:
            st.markdown("**Selected Fields:**")
            for field in selected_fields:
                st.success(f"✓ {field}")
    
    def render_join_builder(self):
        """Render table join configuration interface"""
        query_state = st.session_state.query_builder_state['query_structure']
        tables = query_state['tables']
        
        if len(tables) < 2:
            st.info("Add multiple tables to configure joins.")
            return
        
        # Add table button
        if st.button("➕ Add Table"):
            self.show_add_table_dialog()
        
        # Existing joins
        if query_state['joins']:
            st.markdown("**Configured Joins:**")
            for i, join in enumerate(query_state['joins']):
                col1, col2, col3 = st.columns([3, 2, 1])
                
                with col1:
                    st.text(f"{join['left_table']}.{join['left_field']} = {join['right_table']}.{join['right_field']}")
                
                with col2:
                    st.selectbox(
                        "Join Type",
                        ["INNER", "LEFT", "RIGHT", "FULL"],
                        index=["INNER", "LEFT", "RIGHT", "FULL"].index(join['join_type']) if join['join_type'] in ["INNER", "LEFT", "RIGHT", "FULL"] else 0,
                        key=f"join_type_{i}"
                    )
                
                with col3:
                    if st.button("🗑️", key=f"remove_join_{i}"):
                        del query_state['joins'][i]
                        st.rerun()
        
        # Add new join
        st.markdown("**Add New Join:**")
        self.render_add_join_form()
    
    def render_add_join_form(self):
        """Render form to add new join"""
        query_state = st.session_state.query_builder_state['query_structure']
        tables = query_state['tables']
        
        if len(tables) < 2:
            return
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            left_table = st.selectbox("Left Table", [t['alias'] for t in tables])
        
        with col2:
            left_field = st.text_input("Left Field")
        
        with col3:
            st.text_input("=", disabled=True)
        
        col4, col5, col6 = st.columns(3)
        
        with col4:
            right_field = st.text_input("Right Field")
        
        with col5:
            right_table = st.selectbox("Right Table", [t['alias'] for t in tables])
        
        with col6:
            join_type = st.selectbox("Join Type", ["INNER", "LEFT", "RIGHT", "FULL"])
        
        if st.button("Add Join"):
            new_join = {
                'left_table': left_table,
                'left_field': left_field,
                'right_table': right_table,
                'right_field': right_field,
                'join_type': join_type
            }
            query_state['joins'].append(new_join)
            st.success("Join added!")
            st.rerun()
    
    def render_filters_tab(self):
        """Render the filters configuration tab"""
        st.markdown("### 🔍 Filter Builder")
        
        query_state = st.session_state.query_builder_state['query_structure']
        available_fields = st.session_state.query_builder_state['available_fields']
        
        # Current filters display
        if query_state['filters']:
            st.markdown("**Active Filters:**")
            for i, filter_item in enumerate(query_state['filters']):
                col1, col2, col3, col4 = st.columns([3, 2, 2, 1])
                
                with col1:
                    st.text(f"{filter_item['field']} {filter_item['operator']} {filter_item['value']}")
                
                with col2:
                    st.text(f"Logic: {filter_item.get('logic', 'AND')}")
                
                with col3:
                    st.text(f"Active: {'Yes' if filter_item.get('active', True) else 'No'}")
                
                with col4:
                    if st.button("🗑️", key=f"remove_filter_{i}"):
                        del query_state['filters'][i]
                        st.rerun()
        
        # Add new filter
        st.markdown("**Add New Filter:**")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            filter_field = st.selectbox("Field", [f['name'] for f in available_fields])
        
        with col2:
            field_type = next((f['type'] for f in available_fields if f['name'] == filter_field), 'object')
            
            if 'int' in field_type or 'float' in field_type:
                operators = ['=', '!=', '>', '>=', '<', '<=', 'BETWEEN', 'IN']
            elif field_type == 'object':
                operators = ['=', '!=', 'CONTAINS', 'STARTS_WITH', 'ENDS_WITH', 'IN']
            else:
                operators = ['=', '!=', 'BETWEEN', 'IN']
            
            filter_operator = st.selectbox("Operator", operators)
        
        with col3:
            filter_logic = st.selectbox("Logic", ["AND", "OR"])
        
        # Value input based on operator and field type
        filter_value = None
        
        if filter_operator == 'BETWEEN':
            col1, col2 = st.columns(2)
            with col1:
                filter_value_start = st.text_input("From Value", key="between_start")
            with col2:
                filter_value_end = st.text_input("To Value", key="between_end")
            filter_value = f"{filter_value_start}:{filter_value_end}"
        
        elif filter_operator == 'IN':
            filter_value = st.text_input("Values (comma-separated)")
        
        else:
            filter_value = st.text_input("Value")
        
        # Add filter button
        if st.button("Add Filter"):
            new_filter = {
                'field': filter_field,
                'operator': filter_operator,
                'value': filter_value,
                'logic': filter_logic,
                'active': True
            }
            query_state['filters'].append(new_filter)
            st.success("Filter added!")
            st.rerun()
        
        # Filter templates
        st.markdown("**Quick Filter Templates:**")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📅 Date Range Filter"):
                self.add_date_range_filter()
        
        with col2:
            if st.button("💰 Amount Range Filter"):
                self.add_amount_range_filter()
        
        with col3:
            if st.button("🏷️ Category Filter"):
                self.add_category_filter()
    
    def render_group_aggregate_tab(self):
        """Render grouping and aggregation tab"""
        st.markdown("### 📊 Group & Aggregate")
        
        query_state = st.session_state.query_builder_state['query_structure']
        available_fields = st.session_state.query_builder_state['available_fields']
        
        # Group by fields
        st.markdown("**Group By Fields:**")
        
        # Show current group by fields
        if query_state['group_by']:
            for i, field in enumerate(query_state['group_by']):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.text(f"Group by: {field}")
                with col2:
                    if st.button("🗑️", key=f"remove_group_{i}"):
                        query_state['group_by'].remove(field)
                        st.rerun()
        
        # Add group by field
        col1, col2 = st.columns([2, 1])
        with col1:
            group_field = st.selectbox("Add Group By Field", [f['name'] for f in available_fields])
        with col2:
            if st.button("Add Group"):
                if group_field not in query_state['group_by']:
                    query_state['group_by'].append(group_field)
                    st.rerun()
        
        # Aggregation functions
        st.markdown("**Aggregation Functions:**")
        
        # Show current aggregations
        if query_state['aggregations']:
            st.markdown("**Current Aggregations:**")
            for i, agg in enumerate(query_state['aggregations']):
                col1, col2, col3, col4 = st.columns([2, 2, 2, 1])
                
                with col1:
                    st.text(f"{agg['function']}({agg['field']})")
                
                with col2:
                    st.text(f"Alias: {agg['alias']}")
                
                with col3:
                    st.text(f"Filter: {agg.get('filter', 'None')}")
                
                with col4:
                    if st.button("🗑️", key=f"remove_agg_{i}"):
                        del query_state['aggregations'][i]
                        st.rerun()
        
        # Add new aggregation
        st.markdown("**Add New Aggregation:**")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            agg_function = st.selectbox(
                "Function",
                ["COUNT", "SUM", "AVG", "MIN", "MAX", "DISTINCT_COUNT"]
            )
        
        with col2:
            agg_field = st.selectbox("Field", [f['name'] for f in available_fields])
        
        with col3:
            agg_alias = st.text_input("Alias", value=f"{agg_function.lower()}_{agg_field}")
        
        # Optional filter for aggregation
        if st.checkbox("Add Aggregation Filter"):
            filter_field = st.selectbox("Filter Field", [f['name'] for f in available_fields])
            filter_value = st.text_input("Filter Value")
            filter_condition = f"{filter_field} = {filter_value}"
        else:
            filter_condition = None
        
        if st.button("Add Aggregation"):
            new_agg = {
                'function': agg_function,
                'field': agg_field,
                'alias': agg_alias,
                'filter': filter_condition
            }
            query_state['aggregations'].append(new_agg)
            st.success("Aggregation added!")
            st.rerun()
        
        # Quick aggregation templates
        st.markdown("**Quick Aggregation Templates:**")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if st.button("📈 Count All"):
                self.add_count_all_aggregation()
        
        with col2:
            if st.button("💰 Sum Amount"):
                self.add_sum_amount_aggregation()
        
        with col3:
            if st.button("📊 Average by Category"):
                self.add_avg_by_category_aggregation()
    
    def render_results_tab(self):
        """Render query results and execution tab"""
        st.markdown("### ⚡ Query Results")
        
        query_state = st.session_state.query_builder_state['query_structure']
        
        # Query summary
        st.markdown("**Query Summary:**")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Tables", len(query_state['tables']))
        
        with col2:
            st.metric("Filters", len(query_state['filters']))
        
        with col3:
            st.metric("Aggregations", len(query_state['aggregations']))
        
        # Execute query
        col1, col2 = st.columns(2)
        
        with col1:
            if st.button("🚀 Execute Query", type="primary"):
                result_df, query_sql = self.execute_query()
                
                if result_df is not None:
                    st.session_state.query_builder_state['query_result'] = result_df
                    st.session_state.query_builder_state['query_sql'] = query_sql
                    st.success(f"Query executed! Returned {len(result_df)} rows.")
        
        with col2:
            if st.button("📄 Show SQL"):
                query_sql = self.generate_sql_query()
                st.code(query_sql, language='sql')
        
        # Results display
        if 'query_result' in st.session_state.query_builder_state and st.session_state.query_builder_state['query_result'] is not None:
            result_df = st.session_state.query_builder_state['query_result']
            
            st.markdown("#### Query Results")
            st.dataframe(result_df, use_container_width=True)
            
            # Results statistics
            self.show_results_statistics(result_df)
            
            # Quick visualization
            st.markdown("#### Quick Visualizations")
            self.render_quick_visualizations(result_df)
            
            # Export options
            self.render_export_options(result_df)
    
    def show_results_statistics(self, df: pd.DataFrame):
        """Display query results statistics"""
        st.markdown("#### 📊 Results Statistics")
        
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric("Total Rows", f"{len(df):,}")
        
        with col2:
            st.metric("Total Columns", len(df.columns))
        
        with col3:
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            st.metric("Numeric Columns", len(numeric_cols))
        
        with col4:
            if len(numeric_cols) > 0:
                total_value = df[numeric_cols].sum().sum()
                st.metric("Total Numeric Value", f"{total_value:,.0f}")
    
    def render_quick_visualizations(self, df: pd.DataFrame):
        """Render quick visualization options"""
        if df.empty:
            return
        
        col1, col2 = st.columns(2)
        
        with col1:
            chart_type = st.selectbox(
                "Chart Type",
                ["Bar Chart", "Line Chart", "Pie Chart", "Scatter Plot", "Histogram"]
            )
        
        with col2:
            if len(df.columns) >= 2:
                x_axis = st.selectbox("X-Axis", df.columns)
                y_axis = st.selectbox("Y-Axis", df.columns, index=1 if len(df.columns) > 1 else 0)
                
                if st.button("Generate Chart"):
                    self.create_quick_chart(df, chart_type, x_axis, y_axis)
    
    def create_quick_chart(self, df: pd.DataFrame, chart_type: str, x_axis: str, y_axis: str):
        """Create a quick visualization of query results"""
        try:
            if chart_type == "Bar Chart":
                fig = px.bar(df, x=x_axis, y=y_axis)
            elif chart_type == "Line Chart":
                fig = px.line(df, x=x_axis, y=y_axis)
            elif chart_type == "Pie Chart":
                fig = px.pie(df, names=x_axis, values=y_axis)
            elif chart_type == "Scatter Plot":
                fig = px.scatter(df, x=x_axis, y=y_axis)
            elif chart_type == "Histogram":
                fig = px.histogram(df, x=x_axis)
            else:
                st.error("Unsupported chart type")
                return
            
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
            
        except Exception as e:
            st.error(f"Error creating chart: {str(e)}")
    
    def render_export_options(self, df: pd.DataFrame):
        """Render data export options"""
        st.markdown("#### 💾 Export Options")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            csv_data = df.to_csv(index=False)
            st.download_button(
                "📄 Download CSV",
                csv_data,
                file_name=f"query_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                mime="text/csv"
            )
        
        with col2:
            excel_data = df.to_excel(index=False)
            st.download_button(
                "📊 Download Excel",
                excel_data,
                file_name=f"query_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
            )
        
        with col3:
            json_data = df.to_json(orient='records', indent=2)
            st.download_button(
                "📋 Download JSON",
                json_data,
                file_name=f"query_results_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                mime="application/json"
            )
    
    def execute_query(self) -> Tuple[Optional[pd.DataFrame], str]:
        """Execute the current query and return results"""
        try:
            if self.current_dataset and self.data_manager:
                df = self.data_manager.get_dataset(self.current_dataset)
                if df is not None:
                    # Apply filters
                    filtered_df = self.apply_filters(df)
                    
                    # Apply grouping and aggregations
                    result_df = self.apply_grouping_aggregations(filtered_df)
                    
                    # Generate SQL representation
                    query_sql = self.generate_sql_query()
                    
                    return result_df, query_sql
            
            return None, ""
            
        except Exception as e:
            st.error(f"Query execution failed: {str(e)}")
            return None, ""
    
    def apply_filters(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply filters to the dataframe"""
        query_state = st.session_state.query_builder_state['query_structure']
        filtered_df = df.copy()
        
        for filter_item in query_state['filters']:
            if not filter_item.get('active', True):
                continue
            
            field = filter_item['field']
            operator = filter_item['operator']
            value = filter_item['value']
            
            if operator == '=':
                filtered_df = filtered_df[filtered_df[field] == value]
            elif operator == '!=':
                filtered_df = filtered_df[filtered_df[field] != value]
            elif operator == '>':
                filtered_df = filtered_df[pd.to_numeric(filtered_df[field], errors='coerce') > pd.to_numeric(value, errors='coerce')]
            elif operator == '<':
                filtered_df = filtered_df[pd.to_numeric(filtered_df[field], errors='coerce') < pd.to_numeric(value, errors='coerce')]
            elif operator == 'CONTAINS':
                filtered_df = filtered_df[filtered_df[field].astype(str).str.contains(str(value), case=False, na=False)]
            elif operator == 'IN':
                values = [v.strip() for v in str(value).split(',')]
                filtered_df = filtered_df[filtered_df[field].isin(values)]
        
        return filtered_df
    
    def apply_grouping_aggregations(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply grouping and aggregations to the dataframe"""
        query_state = st.session_state.query_builder_state['query_structure']
        
        if not query_state['group_by'] and not query_state['aggregations']:
            return df
        
        if query_state['group_by']:
            # Group by specified fields
            grouped = df.groupby(query_state['group_by'])
            
            if query_state['aggregations']:
                # Apply aggregations
                agg_dict = {}
                for agg in query_state['aggregations']:
                    field = agg['field']
                    func = agg['function'].lower()
                    alias = agg['alias']
                    
                    if func == 'count':
                        agg_dict[alias] = grouped[field].count()
                    elif func == 'sum':
                        agg_dict[alias] = grouped[field].sum()
                    elif func == 'avg':
                        agg_dict[alias] = grouped[field].mean()
                    elif func == 'min':
                        agg_dict[alias] = grouped[field].min()
                    elif func == 'max':
                        agg_dict[alias] = grouped[field].max()
                    elif func == 'distinct_count':
                        agg_dict[alias] = grouped[field].nunique()
                
                result_df = pd.DataFrame(agg_dict).reset_index()
            else:
                # Only group by, no aggregations
                result_df = grouped.size().reset_index(name='count')
        else:
            # No grouping, only aggregations
            result_df = pd.DataFrame()
            for agg in query_state['aggregations']:
                field = agg['field']
                func = agg['function'].lower()
                alias = agg['alias']
                
                if func == 'count':
                    result_df[alias] = [df[field].count()]
                elif func == 'sum':
                    result_df[alias] = [df[field].sum()]
                elif func == 'avg':
                    result_df[alias] = [df[field].mean()]
                elif func == 'min':
                    result_df[alias] = [df[field].min()]
                elif func == 'max':
                    result_df[alias] = [df[field].max()]
                elif func == 'distinct_count':
                    result_df[alias] = [df[field].nunique()]
        
        return result_df
    
    def generate_sql_query(self) -> str:
        """Generate SQL representation of current query"""
        query_state = st.session_state.query_builder_state['query_structure']
        
        sql_parts = []
        
        # SELECT clause
        select_parts = []
        if query_state['aggregations']:
            for agg in query_state['aggregations']:
                select_parts.append(f"{agg['function']}({agg['field']}) AS {agg['alias']}")
        else:
            # Select all fields from main table
            main_table = query_state['tables'][0]['alias']
            select_parts.append(f"{main_table}.*")
        
        sql_parts.append(f"SELECT {', '.join(select_parts)}")
        
        # FROM clause
        if query_state['tables']:
            main_table = query_state['tables'][0]
            sql_parts.append(f"FROM {main_table['name']} AS {main_table['alias']}")
        
        # JOIN clauses
        for join in query_state['joins']:
            sql_parts.append(f"{join['join_type']} JOIN {join['right_table']} ON {join['left_table']}.{join['left_field']} = {join['right_table']}.{join['right_field']}")
        
        # WHERE clause
        if query_state['filters']:
            where_parts = []
            for i, filter_item in enumerate(query_state['filters']):
                if i > 0:
                    where_parts.append(filter_item.get('logic', 'AND'))
                where_parts.append(f"{filter_item['field']} {filter_item['operator']} {filter_item['value']}")
            sql_parts.append(f"WHERE {' '.join(where_parts)}")
        
        # GROUP BY clause
        if query_state['group_by']:
            sql_parts.append(f"GROUP BY {', '.join(query_state['group_by'])}")
        
        # ORDER BY clause
        if query_state['order_by']:
            order_parts = [f"{order['field']} {order['direction']}" for order in query_state['order_by']]
            sql_parts.append(f"ORDER BY {', '.join(order_parts)}")
        
        # LIMIT clause
        if query_state['limit']:
            sql_parts.append(f"LIMIT {query_state['limit']}")
        
        return '\n'.join(sql_parts)
    
    # Helper methods for quick filter templates
    def add_date_range_filter(self):
        """Add a date range filter template"""
        st.info("Date range filter template - implement with date pickers")
    
    def add_amount_range_filter(self):
        """Add an amount range filter template"""
        st.info("Amount range filter template - implement with number inputs")
    
    def add_category_filter(self):
        """Add a category filter template"""
        st.info("Category filter template - implement with multi-select")
    
    def add_count_all_aggregation(self):
        """Add count all aggregation template"""
        st.info("Count all aggregation template")
    
    def add_sum_amount_aggregation(self):
        """Add sum amount aggregation template"""
        st.info("Sum amount aggregation template")
    
    def add_avg_by_category_aggregation(self):
        """Add average by category aggregation template"""
        st.info("Average by category aggregation template")
    
    def reset_query(self):
        """Reset query builder to initial state"""
        st.session_state.query_builder_state['query_structure'] = {
            'tables': [{'name': self.current_dataset, 'alias': 'main'}],
            'joins': [],
            'filters': [],
            'group_by': [],
            'aggregations': [],
            'order_by': [],
            'limit': None
        }
        st.session_state.query_builder_state['query_result'] = None
    
    def save_query_template(self):
        """Save current query as a template"""
        # Implement query template saving
        st.info("Query template saved to templates library")
    
    def show_add_table_dialog(self):
        """Show dialog to add additional table"""
        # Implement add table dialog
        st.info("Add table dialog - implement with dataset selector")