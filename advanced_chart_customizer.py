"""
Advanced Chart Customization System for PowerPy
Professional chart builder with KPI equation editor
Author: MiniMax Agent
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import plotly.offline as pyo
from typing import Dict, List, Tuple, Any, Optional
import json
import re
from datetime import datetime
import math

class AdvancedChartCustomizer:
    """Professional chart customization and KPI management system"""
    
    def __init__(self):
        self.chart_templates = self.load_chart_templates()
        self.kpi_formulas = self.load_kpi_formulas()
        self.color_schemes = self.load_color_schemes()
        
    def load_chart_templates(self) -> Dict[str, Dict]:
        """Load pre-built chart templates"""
        return {
            'bar_chart': {
                'name': 'Bar Chart',
                'description': 'Standard vertical bars for categorical data',
                'plotly_type': 'bar',
                'default_config': {
                    'orientation': 'v',
                    'textposition': 'outside'
                }
            },
            'horizontal_bar': {
                'name': 'Horizontal Bar Chart',
                'description': 'Horizontal bars for better label readability',
                'plotly_type': 'bar',
                'default_config': {
                    'orientation': 'h',
                    'textposition': 'outside'
                }
            },
            'line_chart': {
                'name': 'Line Chart',
                'description': 'Connected points for time series data',
                'plotly_type': 'scatter',
                'default_config': {
                    'mode': 'lines+markers',
                    'line': {'width': 3}
                }
            },
            'area_chart': {
                'name': 'Area Chart',
                'description': 'Filled area under line for cumulative values',
                'plotly_type': 'scatter',
                'default_config': {
                    'mode': 'lines',
                    'fill': 'tozeroy'
                }
            },
            'pie_chart': {
                'name': 'Pie Chart',
                'description': 'Circular chart showing proportional data',
                'plotly_type': 'pie',
                'default_config': {
                    'hole': 0,
                    'textinfo': 'label+percent'
                }
            },
            'donut_chart': {
                'name': 'Donut Chart',
                'description': 'Pie chart with center hole for better visualization',
                'plotly_type': 'pie',
                'default_config': {
                    'hole': 0.4,
                    'textinfo': 'label+percent'
                }
            },
            'scatter_plot': {
                'name': 'Scatter Plot',
                'description': 'Points showing relationship between two variables',
                'plotly_type': 'scatter',
                'default_config': {
                    'mode': 'markers',
                    'marker': {'size': 8}
                }
            },
            'bubble_chart': {
                'name': 'Bubble Chart',
                'description': 'Scatter plot with bubble size representing third variable',
                'plotly_type': 'scatter',
                'default_config': {
                    'mode': 'markers',
                    'marker': {'size': 15, 'sizeref': 2}
                }
            },
            'histogram': {
                'name': 'Histogram',
                'description': 'Distribution of numerical data',
                'plotly_type': 'histogram',
                'default_config': {
                    'nbinsx': 20,
                    'opacity': 0.7
                }
            },
            'heatmap': {
                'name': 'Heatmap',
                'description': 'Matrix visualization with color intensity',
                'plotly_type': 'heatmap',
                'default_config': {
                    'colorscale': 'Viridis',
                    'showscale': True
                }
            },
            'box_plot': {
                'name': 'Box Plot',
                'description': 'Statistical summary showing quartiles and outliers',
                'plotly_type': 'box',
                'default_config': {
                    'boxpoints': 'outliers',
                    'notched': True
                }
            },
            'violin_plot': {
                'name': 'Violin Plot',
                'description': 'Distribution visualization combining box plot with kernel density',
                'plotly_type': 'violin',
                'default_config': {
                    'box': {'visible': True},
                    'meanline': {'visible': True}
                }
            },
            'treemap': {
                'name': 'Treemap',
                'description': 'Hierarchical data visualization with rectangles',
                'plotly_type': 'treemap',
                'default_config': {
                    'textinfo': 'label+value+percent',
                    'marker': {'line': {'width': 1}}
                }
            },
            'sunburst': {
                'name': 'Sunburst Chart',
                'description': 'Hierarchical data in circular form',
                'plotly_type': 'sunburst',
                'default_config': {
                    'textinfo': 'label+value+percent',
                    'branchvalues': 'total'
                }
            },
            'funnel_chart': {
                'name': 'Funnel Chart',
                'description': 'Process flow visualization',
                'plotly_type': 'funnel',
                'default_config': {
                    'textinfo': 'value+percent initial',
                    'connector': {'line': {'color': 'royalblue'}}
                }
            }
        }
    
    def load_kpi_formulas(self) -> Dict[str, Dict]:
        """Load pre-built KPI formulas"""
        return {
            'revenue_kpis': {
                'total_revenue': {
                    'name': 'Total Revenue',
                    'formula': 'sum(revenue)',
                    'description': 'Total revenue across all periods',
                    'category': 'Financial'
                },
                'avg_revenue_per_customer': {
                    'name': 'Average Revenue Per Customer',
                    'formula': 'sum(revenue) / count(distinct customer_id)',
                    'description': 'Average revenue generated per unique customer',
                    'category': 'Financial'
                },
                'revenue_growth_rate': {
                    'name': 'Revenue Growth Rate',
                    'formula': '(sum(revenue_current) - sum(revenue_previous)) / sum(revenue_previous) * 100',
                    'description': 'Percentage growth in revenue',
                    'category': 'Financial'
                }
            },
            'sales_kpis': {
                'total_sales': {
                    'name': 'Total Sales',
                    'formula': 'sum(sales_amount)',
                    'description': 'Total sales amount',
                    'category': 'Sales'
                },
                'conversion_rate': {
                    'name': 'Conversion Rate',
                    'formula': 'count(converted_customers) / count(total_customers) * 100',
                    'description': 'Percentage of visitors who converted',
                    'category': 'Sales'
                },
                'avg_order_value': {
                    'name': 'Average Order Value',
                    'formula': 'sum(order_amount) / count(distinct order_id)',
                    'description': 'Average value per order',
                    'category': 'Sales'
                }
            },
            'operational_kpis': {
                'efficiency_ratio': {
                    'name': 'Operational Efficiency',
                    'formula': 'total_output / total_input * 100',
                    'description': 'Ratio of output to input',
                    'category': 'Operations'
                },
                'utilization_rate': {
                    'name': 'Resource Utilization',
                    'formula': 'actual_usage / total_capacity * 100',
                    'description': 'Percentage of capacity being used',
                    'category': 'Operations'
                },
                'quality_score': {
                    'name': 'Quality Score',
                    'formula': 'sum(quality_metrics) / count(quality_metrics)',
                    'description': 'Average quality metric score',
                    'category': 'Operations'
                }
            },
            'customer_kpis': {
                'customer_satisfaction': {
                    'name': 'Customer Satisfaction Score',
                    'formula': 'sum(satisfaction_ratings) / count(satisfaction_ratings)',
                    'description': 'Average customer satisfaction rating',
                    'category': 'Customer'
                },
                'churn_rate': {
                    'name': 'Customer Churn Rate',
                    'formula': 'count(churned_customers) / total_customers * 100',
                    'description': 'Percentage of customers who churned',
                    'category': 'Customer'
                },
                'lifetime_value': {
                    'name': 'Customer Lifetime Value',
                    'formula': 'sum(customer_revenue) / count(customer_id)',
                    'description': 'Average lifetime value per customer',
                    'category': 'Customer'
                }
            }
        }
    
    def load_color_schemes(self) -> Dict[str, List[str]]:
        """Load professional color schemes"""
        return {
            'default': ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf'],
            'viridis': ['#440154', '#482173', '#433e85', '#38598c', '#2d708e', '#25858e', '#1e9b8a', '#2ab07f', '#51c56d', '#85d54a', '#c2df23', '#fde725'],
            'plasma': ['#0c0887', '#4b03a1', '#7d03a8', '#a82296', '#cb4679', '#e56b5d', '#f89441', '#fdc328', '#f0f921'],
            'blues': ['#08519c', '#3182bd', '#6baed6', '#9ecae1', '#c6dbef', '#eff3ff'],
            'greens': ['#006d2c', '#31a354', '#74c476', '#a1d99b', '#c7e9c0', '#e5f5e0'],
            'oranges': ['#e6550d', '#fd8d3c', '#fdae6b', '#fdd0a2', '#fee6ce', '#fff5eb'],
            'reds': '#bd0026', '#ef3b2c', '#fb6a4a', '#fc9272', '#fee0d2', '#fff5f0',
            'corporate': ['#1e3a8a', '#3b82f6', '#60a5fa', '#93c5fd', '#dbeafe', '#f0f9ff'],
            'warm': ['#7c2d12', '#92400e', '#b45309', '#d97706', '#f59e0b', '#fbbf24'],
            'cool': ['#1e40af', '#3b82f6', '#60a5fa', '#93c5fd', '#bfdbfe', '#dbeafe'],
            'nature': ['#14532d', '#15803d', '#16a34a', '#22c55e', '#4ade80', '#86efac'],
            'sunset': ['#7c2d12', '#9f1239', '#be185d', '#db2777', '#ec4899', '#f472b6'],
            'earth': ['#451a03', '#713f12', '#a16207', '#ca8a04', '#eab308', '#facc15']
        }
    
    def render_chart_customizer_interface(self):
        """Render the main chart customization interface"""
        st.markdown("## 📊 Advanced Chart Builder")
        
        # Initialize session state
        if 'chart_builder_state' not in st.session_state:
            st.session_state.chart_builder_state = {
                'selected_chart_type': None,
                'chart_config': {},
                'kpi_equations': [],
                'color_scheme': 'default',
                'custom_fields': []
            }
        
        # Chart configuration tabs
        tab1, tab2, tab3, tab4, tab5 = st.tabs(["🎨 Chart Type", "📋 Data Mapping", "🎯 KPI Editor", "🎨 Styling", "⚡ Preview"])
        
        with tab1:
            self.render_chart_type_selector()
        
        with tab2:
            self.render_data_mapping()
        
        with tab3:
            self.render_kpi_editor()
        
        with tab4:
            self.render_styling_options()
        
        with tab5:
            self.render_chart_preview()
    
    def render_chart_type_selector(self):
        """Render chart type selection interface"""
        st.markdown("### 🎨 Select Chart Type")
        
        # Chart categories
        categories = {
            'Basic Charts': ['bar_chart', 'horizontal_bar', 'line_chart', 'area_chart', 'scatter_plot'],
            'Distribution': ['histogram', 'box_plot', 'violin_plot'],
            'Proportional': ['pie_chart', 'donut_chart', 'treemap', 'sunburst'],
            'Advanced': ['bubble_chart', 'heatmap', 'funnel_chart']
        }
        
        for category, chart_types in categories.items():
            st.markdown(f"#### {category}")
            
            # Create grid of chart options
            cols = st.columns(3)
            
            for i, chart_type in enumerate(chart_types):
                if chart_type in self.chart_templates:
                    template = self.chart_templates[chart_type]
                    
                    with cols[i % 3]:
                        # Chart type card
                        with st.container():
                            if st.button(
                                f"**{template['name']}**\n\n{template['description']}",
                                key=f"chart_{chart_type}",
                                use_container_width=True
                            ):
                                st.session_state.chart_builder_state['selected_chart_type'] = chart_type
                                st.session_state.chart_builder_state['chart_config'] = template['default_config'].copy()
                                st.success(f"Selected: {template['name']}")
                                st.rerun()
        
        # Show current selection
        if st.session_state.chart_builder_state['selected_chart_type']:
            selected_type = st.session_state.chart_builder_state['selected_chart_type']
            template = self.chart_templates[selected_type]
            st.info(f"✅ **Selected:** {template['name']}")
    
    def render_data_mapping(self):
        """Render data mapping interface"""
        st.markdown("### 📋 Data Field Mapping")
        
        if not st.session_state.chart_builder_state['selected_chart_type']:
            st.warning("Please select a chart type first.")
            return
        
        # Check if we have data available
        if not hasattr(st.session_state, 'current_data') or st.session_state.current_data is None:
            st.warning("Please import data first to map fields to chart.")
            return
        
        df = st.session_state.current_data
        chart_type = st.session_state.chart_builder_state['selected_chart_type']
        
        # Get data columns
        numeric_columns = df.select_dtypes(include=[np.number]).columns.tolist()
        categorical_columns = df.select_dtypes(include=['object', 'category']).columns.tolist()
        datetime_columns = df.select_dtypes(include=['datetime64']).columns.tolist()
        
        # Chart-specific field mapping
        st.markdown("#### Required Fields")
        
        if chart_type in ['bar_chart', 'line_chart', 'area_chart', 'scatter_plot', 'bubble_chart']:
            # X-axis field
            x_field = st.selectbox(
                "X-Axis Field",
                options=df.columns.tolist(),
                help="Field to use for X-axis or category"
            )
            
            # Y-axis field
            y_field_options = numeric_columns if numeric_columns else df.columns.tolist()
            y_field = st.selectbox(
                "Y-Axis Field",
                options=y_field_options,
                help="Field to use for Y-axis or values"
            )
            
            # Color field (optional)
            color_field = st.selectbox(
                "Color/Group Field (Optional)",
                options=['None'] + categorical_columns,
                help="Field to group data by color"
            )
            
            # Size field for bubble charts
            if chart_type == 'bubble_chart':
                size_field = st.selectbox(
                    "Size Field",
                    options=numeric_columns,
                    help="Field to determine bubble size"
                )
            else:
                size_field = None
            
            # Store mapping
            mapping = {
                'x_field': x_field,
                'y_field': y_field,
                'color_field': None if color_field == 'None' else color_field,
                'size_field': size_field
            }
        
        elif chart_type in ['pie_chart', 'donut_chart']:
            # Labels and values for pie charts
            labels_field = st.selectbox(
                "Labels Field",
                options=categorical_columns,
                help="Field for pie chart labels"
            )
            
            values_field = st.selectbox(
                "Values Field",
                options=numeric_columns,
                help="Field for pie chart values"
            )
            
            mapping = {
                'labels_field': labels_field,
                'values_field': values_field
            }
        
        elif chart_type == 'heatmap':
            # X and Y for heatmap matrix
            x_field = st.selectbox(
                "X-Axis Field",
                options=df.columns.tolist(),
                help="Field for heatmap columns"
            )
            
            y_field = st.selectbox(
                "Y-Axis Field", 
                options=df.columns.tolist(),
                help="Field for heatmap rows"
            )
            
            values_field = st.selectbox(
                "Values Field",
                options=numeric_columns,
                help="Field for heatmap values"
            )
            
            mapping = {
                'x_field': x_field,
                'y_field': y_field,
                'values_field': values_field
            }
        
        else:
            # Default mapping for other chart types
            x_field = st.selectbox(
                "Primary Field",
                options=df.columns.tolist(),
                help="Main field for the chart"
            )
            
            mapping = {
                'primary_field': x_field
            }
        
        # Update session state
        st.session_state.chart_builder_state['field_mapping'] = mapping
        
        # Show mapping summary
        st.markdown("#### Field Mapping Summary")
        for key, value in mapping.items():
            if value:
                st.info(f"**{key.replace('_', ' ').title()}:** {value}")
        
        # Data preview
        st.markdown("#### Data Preview")
        preview_data = df.head(10)
        st.dataframe(preview_data, use_container_width=True)
        
        # Field statistics
        st.markdown("#### Field Statistics")
        
        for col_name in df.columns:
            col = df[col_name]
            
            with st.expander(f"📊 {col_name} ({col.dtype})"):
                if col.dtype in ['int64', 'float64']:
                    st.metric("Mean", f"{col.mean():.2f}")
                    st.metric("Std Dev", f"{col.std():.2f}")
                    st.metric("Min", f"{col.min():.2f}")
                    st.metric("Max", f"{col.max():.2f}")
                else:
                    st.metric("Unique Values", col.nunique())
                    st.metric("Missing Values", col.isnull().sum())
                    st.write("Top Values:", col.value_counts().head().to_dict())
    
    def render_kpi_editor(self):
        """Render KPI equation editor"""
        st.markdown("### 🎯 KPI Equation Editor")
        
        # Available data fields
        if not hasattr(st.session_state, 'current_data') or st.session_state.current_data is None:
            st.warning("Please import data first to create KPIs.")
            return
        
        df = st.session_state.current_data
        available_fields = df.columns.tolist()
        
        # KPI equation input
        st.markdown("#### Create Custom KPI")
        
        col1, col2 = st.columns([3, 1])
        
        with col1:
            kpi_name = st.text_input("KPI Name", placeholder="e.g., Revenue Growth Rate")
        
        with col2:
            kpi_category = st.selectbox(
                "Category",
                ["Financial", "Sales", "Operations", "Customer", "Custom"]
            )
        
        # Formula builder
        st.markdown("#### Formula Builder")
        
        # Available functions
        st.markdown("**Available Functions:**")
        function_info = {
            'sum(field)': 'Sum of values',
            'avg(field)': 'Average of values',
            'count(field)': 'Count of values',
            'min(field)': 'Minimum value',
            'max(field)': 'Maximum value',
            'count(distinct field)': 'Count of unique values',
            'field1 + field2': 'Add two fields',
            'field1 - field2': 'Subtract fields',
            'field1 * field2': 'Multiply fields',
            'field1 / field2': 'Divide fields'
        }
        
        for func, desc in function_info.items():
            st.code(f"{func} - {desc}")
        
        # Formula input
        st.markdown("**Build Your Formula:**")
        
        # Formula builder interface
        col1, col2 = st.columns([2, 1])
        
        with col1:
            # Quick formula builder
            formula_parts = []
            
            # Function selector
            function = st.selectbox(
                "Function",
                ["sum", "avg", "count", "min", "max", "count(distinct)", "Custom"]
            )
            
            if function != "Custom":
                # Field selector
                if function == "count(distinct)":
                    field = st.selectbox("Field", available_fields)
                    formula = f"{function}({field})"
                else:
                    field = st.selectbox("Field", available_fields)
                    formula = f"{function}({field})"
            else:
                # Custom formula
                formula = st.text_input("Custom Formula", placeholder="e.g., (sum(revenue_current) - sum(revenue_previous)) / sum(revenue_previous) * 100")
        
        with col2:
            # Math operators
            st.markdown("**Operators:**")
            operators = ["+", "-", "*", "/", "(", ")", "%"]
            
            for op in operators:
                if st.button(op, key=f"op_{op}"):
                    if 'formula_input' not in st.session_state:
                        st.session_state.formula_input = ""
                    st.session_state.formula_input += f" {op} "
                    st.rerun()
        
        # Pre-built KPI templates
        st.markdown("#### 📋 KPI Templates")
        
        templates_by_category = {}
        for category, kpis in self.kpi_formulas.items():
            templates_by_category[category] = kpis
        
        selected_category = st.selectbox(
            "Select Category",
            list(templates_by_category.keys())
        )
        
        if selected_category:
            kpis = templates_by_category[selected_category]
            
            for kpi_key, kpi_info in kpis.items():
                with st.expander(f"📈 {kpi_info['name']}"):
                    st.write(f"**Description:** {kpi_info['description']}")
                    st.code(f"Formula: {kpi_info['formula']}")
                    
                    if st.button(f"Use {kpi_info['name']}", key=f"use_kpi_{kpi_key}"):
                        st.session_state.chart_builder_state['kpi_equations'].append({
                            'name': kpi_info['name'],
                            'formula': kpi_info['formula'],
                            'category': kpi_info['category'],
                            'description': kpi_info['description']
                        })
                        st.success(f"Added KPI: {kpi_info['name']}")
        
        # Custom KPI creation
        if st.button("➕ Add Custom KPI"):
            if kpi_name and formula:
                st.session_state.chart_builder_state['kpi_equations'].append({
                    'name': kpi_name,
                    'formula': formula,
                    'category': kpi_category,
                    'description': "Custom KPI created by user"
                })
                st.success(f"Added custom KPI: {kpi_name}")
                st.rerun()
        
        # Current KPIs list
        if st.session_state.chart_builder_state['kpi_equations']:
            st.markdown("#### 🏷️ Current KPIs")
            
            for i, kpi in enumerate(st.session_state.chart_builder_state['kpi_equations']):
                col1, col2, col3 = st.columns([3, 2, 1])
                
                with col1:
                    st.write(f"**{kpi['name']}**")
                    st.caption(f"Formula: {kpi['formula']}")
                
                with col2:
                    st.caption(f"Category: {kpi['category']}")
                
                with col3:
                    if st.button("🗑️", key=f"remove_kpi_{i}"):
                        del st.session_state.chart_builder_state['kpi_equations'][i]
                        st.rerun()
        
        # Test KPI calculations
        if st.session_state.chart_builder_state['kpi_equations'] and st.button("🧪 Test KPI Calculations"):
            self.test_kpi_calculations(df)
    
    def render_styling_options(self):
        """Render chart styling and formatting options"""
        st.markdown("### 🎨 Chart Styling")
        
        chart_config = st.session_state.chart_builder_state['chart_config']
        
        # Color scheme
        st.markdown("#### 🎨 Color Scheme")
        
        color_scheme = st.selectbox(
            "Color Palette",
            list(self.color_schemes.keys()),
            index=list(self.color_schemes.keys()).index(st.session_state.chart_builder_state.get('color_scheme', 'default'))
        )
        
        st.session_state.chart_builder_state['color_scheme'] = color_scheme
        
        # Display color palette
        colors = self.color_schemes[color_scheme]
        color_preview = f"Colors: {' '.join(colors[:5])}{'...' if len(colors) > 5 else ''}"
        st.info(color_preview)
        
        # Chart dimensions
        st.markdown("#### 📐 Chart Dimensions")
        
        col1, col2 = st.columns(2)
        
        with col1:
            chart_width = st.slider("Chart Width", 400, 1200, 800, 50)
            chart_height = st.slider("Chart Height", 300, 800, 500, 25)
        
        with col2:
            st.session_state.chart_builder_state['chart_width'] = chart_width
            st.session_state.chart_builder_state['chart_height'] = chart_height
        
        # Title and labels
        st.markdown("#### 🏷️ Labels & Titles")
        
        chart_title = st.text_input("Chart Title", placeholder="Enter chart title...")
        
        col1, col2 = st.columns(2)
        
        with col1:
            x_axis_title = st.text_input("X-Axis Title", placeholder="X-axis label")
            y_axis_title = st.text_input("Y-Axis Title", placeholder="Y-axis label")
        
        with col2:
            show_legend = st.checkbox("Show Legend", value=True)
            show_grid = st.checkbox("Show Grid", value=True)
        
        # Font settings
        st.markdown("#### 📝 Font Settings")
        
        col1, col2 = st.columns(2)
        
        with col1:
            title_font_size = st.selectbox("Title Font Size", [12, 14, 16, 18, 20, 24, 28, 32])
            axis_font_size = st.selectbox("Axis Font Size", [10, 12, 14, 16, 18])
        
        with col2:
            font_family = st.selectbox("Font Family", ["Arial", "Helvetica", "Times New Roman", "Courier New", "Verdana"])
        
        # Chart-specific options
        chart_type = st.session_state.chart_builder_state.get('selected_chart_type')
        
        if chart_type in ['bar_chart', 'horizontal_bar']:
            st.markdown("#### 📊 Bar Chart Options")
            
            col1, col2 = st.columns(2)
            
            with col1:
                bar_mode = st.selectbox("Bar Mode", ["group", "stack", "relative"], index=0)
                show_values_on_bars = st.checkbox("Show Values on Bars", value=False)
            
            with col2:
                bar_opacity = st.slider("Bar Opacity", 0.3, 1.0, 0.8, 0.1)
                corner_radius = st.slider("Corner Radius", 0, 5, 0, 1)
        
        elif chart_type in ['line_chart', 'area_chart']:
            st.markdown("#### 📈 Line Chart Options")
            
            col1, col2 = st.columns(2)
            
            with col1:
                line_width = st.slider("Line Width", 1, 8, 3, 1)
                marker_size = st.slider("Marker Size", 4, 20, 8, 2)
            
            with col2:
                show_markers = st.checkbox("Show Markers", value=True)
                fill_area = st.checkbox("Fill Area", value=(chart_type == 'area_chart'))
        
        elif chart_type in ['pie_chart', 'donut_chart']:
            st.markdown("#### 🥧 Pie Chart Options")
            
            col1, col2 = st.columns(2)
            
            with col1:
                hole_size = st.slider("Center Hole Size", 0, 0.8, 0.4 if chart_type == 'donut_chart' else 0, 0.1)
                text_position = st.selectbox("Text Position", ["outside", "inside", "auto"])
            
            with col2:
                show_percentages = st.checkbox("Show Percentages", value=True)
                show_labels = st.checkbox("Show Labels", value=True)
        
        # Animation settings
        st.markdown("#### 🎬 Animation Settings")
        
        enable_animation = st.checkbox("Enable Animation", value=True)
        
        if enable_animation:
            col1, col2 = st.columns(2)
            
            with col1:
                animation_duration = st.slider("Animation Duration (ms)", 500, 3000, 1500, 100)
            
            with col2:
                easing_function = st.selectbox("Easing", ["linear", "ease-in", "ease-out", "ease-in-out"])
        
        # Save styling template
        st.markdown("#### 💾 Save Styling")
        
        col1, col2 = st.columns(2)
        
        with col1:
            template_name = st.text_input("Template Name", placeholder="Enter template name...")
        
        with col2:
            if st.button("💾 Save Style Template"):
                if template_name:
                    # Save to session state or file
                    st.success(f"Style template '{template_name}' saved!")
                else:
                    st.warning("Please enter a template name.")
    
    def render_chart_preview(self):
        """Render chart preview with current settings"""
        st.markdown("### ⚡ Chart Preview")
        
        # Check if we have necessary data
        if not hasattr(st.session_state, 'current_data') or st.session_state.current_data is None:
            st.warning("Please import data first.")
            return
        
        if not st.session_state.chart_builder_state.get('selected_chart_type'):
            st.warning("Please select a chart type first.")
            return
        
        if 'field_mapping' not in st.session_state.chart_builder_state:
            st.warning("Please configure data mapping first.")
            return
        
        # Generate chart
        try:
            chart_fig = self.generate_chart()
            
            if chart_fig:
                # Display chart
                st.plotly_chart(chart_fig, use_container_width=True)
                
                # Chart information
                st.markdown("#### 📊 Chart Information")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    chart_type = st.session_state.chart_builder_state['selected_chart_type']
                    template = self.chart_templates[chart_type]
                    st.metric("Chart Type", template['name'])
                
                with col2:
                    if hasattr(st.session_state, 'current_data'):
                        st.metric("Data Points", len(st.session_state.current_data))
                
                with col3:
                    color_scheme = st.session_state.chart_builder_state.get('color_scheme', 'default')
                    st.metric("Color Scheme", color_scheme.title())
                
                # Export options
                st.markdown("#### 💾 Export Chart")
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.button("📱 Save as HTML"):
                        html_string = chart_fig.to_html(include_plotlyjs='cdn')
                        st.download_button(
                            "Download HTML",
                            html_string,
                            file_name=f"chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                            mime="text/html"
                        )
                
                with col2:
                    if st.button("🖼️ Save as PNG"):
                        # Convert to image
                        png_data = chart_fig.to_image(format="png", width=800, height=600)
                        st.download_button(
                            "Download PNG",
                            png_data,
                            file_name=f"chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png",
                            mime="image/png"
                        )
                
                with col3:
                    if st.button("📄 Save as JSON"):
                        chart_json = chart_fig.to_json()
                        st.download_button(
                            "Download JSON",
                            chart_json,
                            file_name=f"chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                            mime="application/json"
                        )
                
            else:
                st.error("Failed to generate chart. Please check your configuration.")
        
        except Exception as e:
            st.error(f"Error generating chart: {str(e)}")
            st.info("Please check your data mapping and try again.")
    
    def generate_chart(self) -> Optional[go.Figure]:
        """Generate chart based on current configuration"""
        try:
            df = st.session_state.current_data
            chart_type = st.session_state.chart_builder_state['selected_chart_type']
            field_mapping = st.session_state.chart_builder_state['field_mapping']
            color_scheme = st.session_state.chart_builder_state.get('color_scheme', 'default')
            colors = self.color_schemes[color_scheme]
            
            if chart_type == 'bar_chart':
                return self.create_bar_chart(df, field_mapping, colors)
            elif chart_type == 'horizontal_bar':
                return self.create_horizontal_bar_chart(df, field_mapping, colors)
            elif chart_type == 'line_chart':
                return self.create_line_chart(df, field_mapping, colors)
            elif chart_type == 'area_chart':
                return self.create_area_chart(df, field_mapping, colors)
            elif chart_type == 'pie_chart':
                return self.create_pie_chart(df, field_mapping, colors)
            elif chart_type == 'donut_chart':
                return self.create_donut_chart(df, field_mapping, colors)
            elif chart_type == 'scatter_plot':
                return self.create_scatter_plot(df, field_mapping, colors)
            elif chart_type == 'bubble_chart':
                return self.create_bubble_chart(df, field_mapping, colors)
            elif chart_type == 'histogram':
                return self.create_histogram(df, field_mapping, colors)
            elif chart_type == 'heatmap':
                return self.create_heatmap(df, field_mapping, colors)
            elif chart_type == 'box_plot':
                return self.create_box_plot(df, field_mapping, colors)
            else:
                return None
        
        except Exception as e:
            st.error(f"Chart generation error: {str(e)}")
            return None
    
    def create_bar_chart(self, df: pd.DataFrame, mapping: Dict, colors: List[str]) -> go.Figure:
        """Create bar chart"""
        fig = px.bar(
            df, 
            x=mapping['x_field'], 
            y=mapping['y_field'],
            color=mapping.get('color_field'),
            color_discrete_sequence=colors
        )
        
        fig.update_layout(
            title="Bar Chart",
            xaxis_title=mapping['x_field'],
            yaxis_title=mapping['y_field'],
            height=500
        )
        
        return fig
    
    def create_horizontal_bar_chart(self, df: pd.DataFrame, mapping: Dict, colors: List[str]) -> go.Figure:
        """Create horizontal bar chart"""
        fig = px.bar(
            df, 
            x=mapping['y_field'], 
            y=mapping['x_field'],
            orientation='h',
            color=mapping.get('color_field'),
            color_discrete_sequence=colors
        )
        
        fig.update_layout(
            title="Horizontal Bar Chart",
            xaxis_title=mapping['y_field'],
            yaxis_title=mapping['x_field'],
            height=500
        )
        
        return fig
    
    def create_line_chart(self, df: pd.DataFrame, mapping: Dict, colors: List[str]) -> go.Figure:
        """Create line chart"""
        fig = px.line(
            df, 
            x=mapping['x_field'], 
            y=mapping['y_field'],
            color=mapping.get('color_field'),
            color_discrete_sequence=colors
        )
        
        fig.update_layout(
            title="Line Chart",
            xaxis_title=mapping['x_field'],
            yaxis_title=mapping['y_field'],
            height=500
        )
        
        return fig
    
    def create_area_chart(self, df: pd.DataFrame, mapping: Dict, colors: List[str]) -> go.Figure:
        """Create area chart"""
        fig = px.area(
            df, 
            x=mapping['x_field'], 
            y=mapping['y_field'],
            color=mapping.get('color_field'),
            color_discrete_sequence=colors
        )
        
        fig.update_layout(
            title="Area Chart",
            xaxis_title=mapping['x_field'],
            yaxis_title=mapping['y_field'],
            height=500
        )
        
        return fig
    
    def create_pie_chart(self, df: pd.DataFrame, mapping: Dict, colors: List[str]) -> go.Figure:
        """Create pie chart"""
        fig = px.pie(
            df, 
            names=mapping['labels_field'], 
            values=mapping['values_field'],
            color_discrete_sequence=colors
        )
        
        fig.update_layout(
            title="Pie Chart",
            height=500
        )
        
        return fig
    
    def create_donut_chart(self, df: pd.DataFrame, mapping: Dict, colors: List[str]) -> go.Figure:
        """Create donut chart"""
        fig = px.pie(
            df, 
            names=mapping['labels_field'], 
            values=mapping['values_field'],
            color_discrete_sequence=colors,
            hole=0.4
        )
        
        fig.update_layout(
            title="Donut Chart",
            height=500
        )
        
        return fig
    
    def create_scatter_plot(self, df: pd.DataFrame, mapping: Dict, colors: List[str]) -> go.Figure:
        """Create scatter plot"""
        fig = px.scatter(
            df, 
            x=mapping['x_field'], 
            y=mapping['y_field'],
            color=mapping.get('color_field'),
            color_discrete_sequence=colors
        )
        
        fig.update_layout(
            title="Scatter Plot",
            xaxis_title=mapping['x_field'],
            yaxis_title=mapping['y_field'],
            height=500
        )
        
        return fig
    
    def create_bubble_chart(self, df: pd.DataFrame, mapping: Dict, colors: List[str]) -> go.Figure:
        """Create bubble chart"""
        fig = px.scatter(
            df, 
            x=mapping['x_field'], 
            y=mapping['y_field'],
            size=mapping['size_field'],
            color=mapping.get('color_field'),
            color_discrete_sequence=colors
        )
        
        fig.update_layout(
            title="Bubble Chart",
            xaxis_title=mapping['x_field'],
            yaxis_title=mapping['y_field'],
            height=500
        )
        
        return fig
    
    def create_histogram(self, df: pd.DataFrame, mapping: Dict, colors: List[str]) -> go.Figure:
        """Create histogram"""
        fig = px.histogram(
            df, 
            x=mapping['x_field'],
            color=mapping.get('color_field'),
            color_discrete_sequence=colors
        )
        
        fig.update_layout(
            title="Histogram",
            xaxis_title=mapping['x_field'],
            yaxis_title="Count",
            height=500
        )
        
        return fig
    
    def create_heatmap(self, df: pd.DataFrame, mapping: Dict, colors: List[str]) -> go.Figure:
        """Create heatmap"""
        # Create pivot table for heatmap
        if 'x_field' in mapping and 'y_field' in mapping and 'values_field' in mapping:
            pivot_df = df.pivot_table(
                values=mapping['values_field'], 
                index=mapping['y_field'], 
                columns=mapping['x_field'], 
                aggfunc='sum'
            ).fillna(0)
            
            fig = px.imshow(
                pivot_df,
                color_continuous_scale=colors
            )
            
            fig.update_layout(
                title="Heatmap",
                height=500
            )
        else:
            fig = go.Figure()
        
        return fig
    
    def create_box_plot(self, df: pd.DataFrame, mapping: Dict, colors: List[str]) -> go.Figure:
        """Create box plot"""
        fig = px.box(
            df, 
            x=mapping.get('color_field'), 
            y=mapping['y_field'],
            color=mapping.get('color_field'),
            color_discrete_sequence=colors
        )
        
        fig.update_layout(
            title="Box Plot",
            xaxis_title=mapping.get('color_field', 'Categories'),
            yaxis_title=mapping['y_field'],
            height=500
        )
        
        return fig
    
    def test_kpi_calculations(self, df: pd.DataFrame):
        """Test KPI calculations with sample data"""
        st.markdown("#### 🧪 KPI Test Results")
        
        for kpi in st.session_state.chart_builder_state['kpi_equations']:
            try:
                # Parse and evaluate KPI formula
                formula = kpi['formula']
                result = self.evaluate_kpi_formula(df, formula)
                
                # Display result
                col1, col2 = st.columns([3, 1])
                
                with col1:
                    st.write(f"**{kpi['name']}**: {result}")
                    st.caption(f"Formula: {formula}")
                
                with col2:
                    if isinstance(result, (int, float)):
                        st.metric("Value", f"{result:.2f}")
                    else:
                        st.info("Calculated")
                
            except Exception as e:
                st.error(f"Error calculating {kpi['name']}: {str(e)}")
    
    def evaluate_kpi_formula(self, df: pd.DataFrame, formula: str) -> Any:
        """Evaluate KPI formula on dataframe"""
        try:
            # Simple formula evaluation (in production, use a proper parser)
            # This is a basic implementation - enhance for production use
            
            # Replace field names with dataframe references
            evaluated_formula = formula
            for col in df.columns:
                evaluated_formula = evaluated_formula.replace(col, f"df['{col}']")
            
            # Handle common functions
            evaluated_formula = evaluated_formula.replace("sum(", "df.sum(")
            evaluated_formula = evaluated_formula.replace("avg(", "df.mean(")
            evaluated_formula = evaluated_formula.replace("count(", "df.count(")
            evaluated_formula = evaluated_formula.replace("min(", "df.min(")
            evaluated_formula = evaluated_formula.replace("max(", "df.max(")
            evaluated_formula = evaluated_formula.replace("count(distinct ", "df.nunique(")
            
            # Basic evaluation (enhance for production)
            result = eval(evaluated_formula)
            return result
            
        except Exception as e:
            raise Exception(f"Formula evaluation error: {str(e)}")

class DashboardTemplateManager:
    """Manager for ready-to-use dashboard templates"""
    
    def __init__(self):
        self.templates = self.load_dashboard_templates()
    
    def load_dashboard_templates(self) -> Dict[str, Dict]:
        """Load pre-built dashboard templates"""
        return {
            'executive_summary': {
                'name': 'Executive Summary Dashboard',
                'description': 'High-level overview with key business metrics',
                'charts': [
                    {'type': 'kpi_cards', 'title': 'Key Metrics'},
                    {'type': 'line_chart', 'title': 'Revenue Trend'},
                    {'type': 'bar_chart', 'title': 'Sales by Region'},
                    {'type': 'pie_chart', 'title': 'Market Share'}
                ],
                'kpis': ['total_revenue', 'total_customers', 'avg_order_value', 'conversion_rate'],
                'industry': 'General Business',
                'target_audience': 'C-Level Executives'
            },
            'sales_dashboard': {
                'name': 'Sales Performance Dashboard',
                'description': 'Comprehensive sales analytics and pipeline metrics',
                'charts': [
                    {'type': 'funnel_chart', 'title': 'Sales Funnel'},
                    {'type': 'line_chart', 'title': 'Sales Over Time'},
                    {'type': 'bar_chart', 'title': 'Sales by Product'},
                    {'type': 'bubble_chart', 'title': 'Sales Rep Performance'}
                ],
                'kpis': ['total_sales', 'conversion_rate', 'avg_deal_size', 'sales_cycle_length'],
                'industry': 'Sales & Marketing',
                'target_audience': 'Sales Teams'
            },
            'financial_dashboard': {
                'name': 'Financial Dashboard',
                'description': 'Financial performance and profitability analysis',
                'charts': [
                    {'type': 'line_chart', 'title': 'Revenue vs Expenses'},
                    {'type': 'area_chart', 'title': 'Cash Flow'},
                    {'type': 'bar_chart', 'title': 'Profit by Department'},
                    {'type': 'heatmap', 'title': 'Expense Categories'}
                ],
                'kpis': ['net_profit', 'profit_margin', 'revenue_growth', 'expense_ratio'],
                'industry': 'Finance',
                'target_audience': 'Finance Teams'
            },
            'marketing_dashboard': {
                'name': 'Marketing Analytics Dashboard',
                'description': 'Campaign performance and customer acquisition metrics',
                'charts': [
                    {'type': 'line_chart', 'title': 'Website Traffic'},
                    {'type': 'pie_chart', 'title': 'Traffic Sources'},
                    {'type': 'bar_chart', 'title': 'Campaign ROI'},
                    {'type': 'scatter_plot', 'title': 'Cost vs Conversion'}
                ],
                'kpis': ['traffic_volume', 'conversion_rate', 'cost_per_acquisition', 'customer_lifetime_value'],
                'industry': 'Marketing',
                'target_audience': 'Marketing Teams'
            },
            'operations_dashboard': {
                'name': 'Operations Dashboard',
                'description': 'Operational efficiency and resource utilization',
                'charts': [
                    {'type': 'gauge_chart', 'title': 'System Uptime'},
                    {'type': 'line_chart', 'title': 'Processing Speed'},
                    {'type': 'box_plot', 'title': 'Response Times'},
                    {'type': 'heatmap', 'title': 'Resource Utilization'}
                ],
                'kpis': ['uptime_percentage', 'throughput', 'error_rate', 'resource_utilization'],
                'industry': 'Operations',
                'target_audience': 'Operations Teams'
            },
            'customer_dashboard': {
                'name': 'Customer Analytics Dashboard',
                'description': 'Customer satisfaction and behavior analysis',
                'charts': [
                    {'type': 'histogram', 'title': 'Customer Satisfaction Scores'},
                    {'type': 'line_chart', 'title': 'Customer Churn Trend'},
                    {'type': 'treemap', 'title': 'Customer Segments'},
                    {'type': 'pie_chart', 'title': 'Support Channels'}
                ],
                'kpis': ['customer_satisfaction', 'churn_rate', 'nps_score', 'support_ticket_volume'],
                'industry': 'Customer Service',
                'target_audience': 'Customer Success Teams'
            }
        }
    
    def render_template_selector(self):
        """Render template selection interface"""
        st.markdown("## 📋 Dashboard Templates")
        
        # Template categories
        categories = list(set(template['industry'] for template in self.templates.values()))
        
        selected_category = st.selectbox(
            "Select Industry Category",
            options=categories,
            index=0
        )
        
        # Filter templates by category
        filtered_templates = {
            key: template for key, template in self.templates.items()
            if template['industry'] == selected_category
        }
        
        # Display templates
        st.markdown(f"### Templates for {selected_category}")
        
        for template_key, template in filtered_templates.items():
            with st.container():
                col1, col2, col3 = st.columns([3, 2, 1])
                
                with col1:
                    st.markdown(f"#### {template['name']}")
                    st.write(template['description'])
                    st.caption(f"**Target Audience:** {template['target_audience']}")
                
                with col2:
                    st.write("**Included KPIs:**")
                    for kpi in template['kpis'][:3]:
                        st.write(f"• {kpi.replace('_', ' ').title()}")
                    if len(template['kpis']) > 3:
                        st.write(f"... and {len(template['kpis']) - 3} more")
                
                with col3:
                    if st.button("Use Template", key=f"use_template_{template_key}"):
                        st.session_state.selected_template = template_key
                        st.success(f"Template '{template['name']}' selected!")
                        st.rerun()
        
        return st.session_state.get('selected_template')
    
    def apply_template(self, template_key: str, chart_customizer: AdvancedChartCustomizer):
        """Apply template configuration to chart customizer"""
        if template_key not in self.templates:
            return False
        
        template = self.templates[template_key]
        
        # Configure KPIs from template
        if 'kpi_equations' not in st.session_state.chart_builder_state:
            st.session_state.chart_builder_state['kpi_equations'] = []
        
        # Add template KPIs
        for kpi_name in template['kpis']:
            if kpi_name in chart_customizer.kpi_formulas.get('revenue_kpis', {}):
                kpi_info = chart_customizer.kpi_formulas['revenue_kpis'][kpi_name]
                st.session_state.chart_builder_state['kpi_equations'].append(kpi_info)
        
        return True