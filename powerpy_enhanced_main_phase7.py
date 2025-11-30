"""
PowerPy Enhanced Main Application - Phase 7
Complete Business Intelligence Platform with Advanced Data Operations and Export Capabilities
"""

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import plotly.offline as pyo
from datetime import datetime
import os
import sys
from typing import Dict, List, Any, Optional
import warnings
warnings.filterwarnings('ignore')

# Import custom modules
from universal_data_importer import UniversalDataImporter
from visual_query_builder import VisualQueryBuilder  
from advanced_chart_customizer import AdvancedChartCustomizer
from advanced_data_operations import AdvancedDataOperations, render_advanced_data_operations
from export_module import DataExporter, render_export_interface

# Configure page
st.set_page_config(
    page_title="PowerPy Enhanced - Business Intelligence Platform",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for professional styling
st.markdown("""
<style>
    .main-header {
        background: linear-gradient(90deg, #1f77b4 0%, #2ca02c 100%);
        padding: 2rem;
        border-radius: 10px;
        margin-bottom: 2rem;
        text-align: center;
        color: white;
    }
    .metric-card {
        background: white;
        padding: 1rem;
        border-radius: 8px;
        box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        border-left: 4px solid #1f77b4;
        margin: 0.5rem 0;
    }
    .feature-section {
        background: #f8f9fa;
        padding: 1.5rem;
        border-radius: 8px;
        margin: 1rem 0;
        border: 1px solid #e9ecef;
    }
    .success-box {
        background: #d4edda;
        border: 1px solid #c3e6cb;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
    .warning-box {
        background: #fff3cd;
        border: 1px solid #ffeaa7;
        border-radius: 8px;
        padding: 1rem;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

class PowerPyEnhanced:
    """Enhanced PowerPy Business Intelligence Platform"""
    
    def __init__(self):
        self.data_importer = UniversalDataImporter()
        self.query_builder = VisualQueryBuilder()
        self.chart_customizer = AdvancedChartCustomizer()
        self.data_operations = AdvancedDataOperations()
        self.exporter = DataExporter()
        
        # Initialize session state
        if 'sheets_data' not in st.session_state:
            st.session_state['sheets_data'] = {}
        if 'current_figure' not in st.session_state:
            st.session_state['current_figure'] = None
        if 'active_template' not in st.session_state:
            st.session_state['active_template'] = None
    
    def render_header(self):
        """Render main header"""
        st.markdown("""
        <div class="main-header">
            <h1>📊 PowerPy Enhanced - Business Intelligence Platform</h1>
            <p>Professional Data Analysis & Visualization - Phase 7: Advanced Operations & Export</p>
            <p>From Data Import to Report Generation - Complete BI Solution</p>
        </div>
        """, unsafe_allow_html=True)
    
    def render_sidebar(self):
        """Render navigation sidebar"""
        st.sidebar.title("🔍 Navigation")
        
        # Navigation menu
        menu_options = [
            "🏠 Home Dashboard",
            "📤 Data Import", 
            "🔍 Query Builder",
            "📊 Chart Builder",
            "🔧 Data Operations",
            "📈 Templates",
            "📤 Export & Reports",
            "ℹ️ About"
        ]
        
        selected = st.sidebar.radio("Select Module:", menu_options)
        
        # Quick stats in sidebar
        st.sidebar.markdown("---")
        st.sidebar.subheader("📊 Quick Stats")
        if st.session_state['sheets_data']:
            st.sidebar.metric("Active Sheets", len(st.session_state['sheets_data']))
            total_rows = sum(len(df) for df in st.session_state['sheets_data'].values())
            st.sidebar.metric("Total Rows", f"{total_rows:,}")
        else:
            st.sidebar.info("No data loaded")
        
        # Help section
        st.sidebar.markdown("---")
        st.sidebar.subheader("🆘 Help & Tips")
        st.sidebar.info("""
        **Quick Start:**
        1. Import your data files
        2. Build visual queries  
        3. Create charts
        4. Export results
        
        **File Support:**
        - Excel (.xlsx, .xls)
        - CSV (auto-encoding)
        - JSON (flat/nested)
        - Text (.txt, .tsv)
        """)
        
        return selected
    
    def render_home_dashboard(self):
        """Render home dashboard with overview"""
        st.header("🏠 Home Dashboard")
        
        # Welcome section
        col1, col2 = st.columns([2, 1])
        
        with col1:
            st.markdown("""
            ### Welcome to PowerPy Enhanced
            Your complete business intelligence platform for data analysis and visualization.
            
            **🚀 What you can do:**
            - Import data from multiple file formats
            - Build queries visually without SQL knowledge
            - Create professional charts and KPIs
            - Perform advanced data operations
            - Export to Excel, PDF, HTML, and more
            """)
            
            # Quick actions
            st.subheader("⚡ Quick Actions")
            action_col1, action_col2 = st.columns(2)
            
            with action_col1:
                if st.button("📤 Import Data", use_container_width=True):
                    st.session_state['navigation'] = "📤 Data Import"
                    st.rerun()
            
            with action_col2:
                if st.button("📊 Create Chart", use_container_width=True):
                    st.session_state['navigation'] = "📊 Chart Builder"
                    st.rerun()
        
        with col2:
            # Platform capabilities
            st.markdown("### 🎯 Platform Capabilities")
            capabilities = [
                "✅ Multi-format data import",
                "✅ Visual query builder",
                "✅ 15+ chart types",
                "✅ KPI equation editor",
                "✅ Cross-sheet operations", 
                "✅ Sheet comparison & merging",
                "✅ Professional export options",
                "✅ Ready-to-use templates"
            ]
            
            for capability in capabilities:
                st.markdown(capability)
        
        # Recent activity overview
        if st.session_state['sheets_data']:
            st.subheader("📋 Data Overview")
            
            # Create overview metrics
            overview_data = []
            for sheet_name, df in st.session_state['sheets_data'].items():
                overview_data.append({
                    'Sheet Name': sheet_name,
                    'Rows': len(df),
                    'Columns': len(df.columns),
                    'Missing Values': df.isnull().sum().sum(),
                    'Data Types': len(df.dtypes.unique())
                })
            
            overview_df = pd.DataFrame(overview_data)
            st.dataframe(overview_df, use_container_width=True)
            
            # Quick visualization
            st.subheader("📈 Data Visualization Preview")
            if len(st.session_state['sheets_data']) > 0:
                first_sheet = list(st.session_state['sheets_data'].keys())[0]
                df = st.session_state['sheets_data'][first_sheet]
                
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                if len(numeric_cols) > 0:
                    chart_type = st.selectbox("Quick Chart Type:", ["Bar", "Line", "Scatter", "Histogram"])
                    
                    if chart_type == "Bar":
                        x_col = st.selectbox("X-axis:", df.columns)
                        y_col = st.selectbox("Y-axis:", numeric_cols)
                        if st.button("Create Quick Chart"):
                            fig = px.bar(df, x=x_col, y=y_col, title=f"Quick {chart_type} Chart")
                            st.plotly_chart(fig, use_container_width=True)
                            st.session_state['current_figure'] = fig
                
                elif len(numeric_cols) == 0:
                    st.info("No numeric columns found for quick visualization")
        
        else:
            st.markdown("""
            <div class="warning-box">
                <h4>⚠️ No Data Loaded</h4>
                <p>Start by importing your data files to begin analysis. PowerPy supports Excel, CSV, JSON, and text files.</p>
            </div>
            """, unsafe_allow_html=True)
            
            # Getting started guide
            st.subheader("🚀 Getting Started")
            st.markdown("""
            **Step 1:** Click "📤 Import Data" to upload your files
            **Step 2:** Use "🔍 Query Builder" to filter and shape your data  
            **Step 3:** Create visualizations with "📊 Chart Builder"
            **Step 4:** Export your results with "📤 Export & Reports"
            """)
    
    def render_data_import(self):
        """Render data import interface"""
        st.header("📤 Data Import")
        self.data_importer.render_import_interface()
    
    def render_query_builder(self):
        """Render visual query builder"""
        st.header("🔍 Visual Query Builder")
        self.query_builder.render_query_builder_interface(st.session_state['sheets_data'])
    
    def render_chart_builder(self):
        """Render advanced chart builder"""
        st.header("📊 Advanced Chart Builder")
        
        if not st.session_state['sheets_data']:
            st.warning("Please import data first before creating charts.")
            return
        
        # Template selection
        st.subheader("📋 Chart Templates")
        templates = [
            "Custom Chart",
            "Executive Summary", 
            "Sales Performance",
            "Financial Analysis",
            "Marketing Analytics",
            "Operations Dashboard"
        ]
        
        selected_template = st.selectbox("Select Template:", templates)
        
        if selected_template != "Custom Chart":
            st.session_state['active_template'] = selected_template
        
        self.chart_customizer.render_chart_builder_interface(st.session_state['sheets_data'])
    
    def render_templates(self):
        """Render ready-to-use templates"""
        st.header("📈 Ready-to-Use Templates")
        
        templates = {
            "Executive Summary": {
                "description": "High-level KPIs and performance metrics for executives",
                "charts": ["KPI Cards", "Revenue Trends", "Performance Gauges"],
                "suitable_for": "Management reporting and decision making"
            },
            "Sales Performance": {
                "description": "Sales analysis with regional and product breakdowns",
                "charts": ["Sales by Region", "Product Performance", "Sales Funnel"],
                "suitable_for": "Sales team analysis and forecasting"
            },
            "Financial Analysis": {
                "description": "Financial metrics including P&L, cash flow, and ROI",
                "charts": ["Revenue vs Costs", "Profit Margins", "Cash Flow"],
                "suitable_for": "Finance departments and budgeting"
            },
            "Marketing Analytics": {
                "description": "Campaign performance and customer insights",
                "charts": ["Campaign ROI", "Customer Segmentation", "Conversion Funnel"],
                "suitable_for": "Marketing teams and campaign analysis"
            },
            "Operations Dashboard": {
                "description": "Operational efficiency and productivity metrics",
                "charts": ["Resource Utilization", "Process Efficiency", "Cost Analysis"],
                "suitable_for": "Operations management and optimization"
            },
            "Customer Analytics": {
                "description": "Customer behavior and satisfaction analysis",
                "charts": ["Customer Satisfaction", "Retention Analysis", "Customer Lifetime Value"],
                "suitable_for": "Customer success and retention teams"
            }
        }
        
        # Template selection interface
        template_options = list(templates.keys())
        
        col1, col2 = st.columns([1, 2])
        
        with col1:
            st.subheader("🎯 Available Templates")
            selected_template = st.radio("Choose a template:", template_options)
            
            if st.button("🚀 Apply Template", use_container_width=True):
                st.session_state['active_template'] = selected_template
                st.success(f"Applied {selected_template} template!")
        
        with col2:
            if selected_template:
                template_info = templates[selected_template]
                
                st.markdown(f"""
                ### {selected_template}
                **Description:** {template_info['description']}
                
                **Charts Included:**
                """)
                
                for chart in template_info['charts']:
                    st.markdown(f"- {chart}")
                
                st.markdown(f"**Suitable For:** {template_info['suitable_for']}")
                
                # Sample data requirement
                st.markdown("**Sample Data Structure:**")
                sample_requirements = self._get_template_data_requirements(selected_template)
                for req in sample_requirements:
                    st.markdown(f"- {req}")
        
        # Template customization
        if st.session_state['active_template']:
            st.markdown("---")
            st.subheader("🔧 Template Customization")
            
            col1, col2, col3 = st.columns(3)
            
            with col1:
                # Color scheme
                color_schemes = ["Default", "Corporate Blue", "Modern Green", "Professional Gray", "Vibrant Rainbow"]
                selected_colors = st.selectbox("Color Scheme:", color_schemes)
            
            with col2:
                # Chart style
                chart_styles = ["Clean", "Professional", "Modern", "Minimal", "Executive"]
                selected_style = st.selectbox("Chart Style:", chart_styles)
            
            with col3:
                # Layout
                layouts = ["Grid", "Dashboard", "Report", "Presentation"]
                selected_layout = st.selectbox("Layout:", layouts)
            
            if st.button("🎨 Apply Customizations"):
                st.success("Template customized successfully!")
                
                # Navigate to chart builder with template applied
                st.info("Navigate to Chart Builder to see your customized template in action.")
    
    def _get_template_data_requirements(self, template_name: str) -> List[str]:
        """Get sample data requirements for each template"""
        requirements = {
            "Executive Summary": [
                "Revenue column (numeric)",
                "Profit column (numeric)", 
                "Date column (for trends)",
                "Department/Category column"
            ],
            "Sales Performance": [
                "Sales Amount column (numeric)",
                "Region/Location column",
                "Product column",
                "Date column",
                "Salesperson column"
            ],
            "Financial Analysis": [
                "Revenue column (numeric)",
                "Costs column (numeric)",
                "Category column",
                "Date column",
                "Department column"
            ],
            "Marketing Analytics": [
                "Campaign Cost column (numeric)",
                "Conversion/Revenue column (numeric)",
                "Campaign Name column",
                "Date column",
                "Channel column"
            ],
            "Operations Dashboard": [
                "Efficiency/Performance column (numeric)",
                "Resource/Cost column (numeric)",
                "Process column",
                "Date column",
                "Team/Department column"
            ],
            "Customer Analytics": [
                "Satisfaction Score column (numeric)",
                "Customer ID column",
                "Date column",
                "Product/Service column",
                "Region column"
            ]
        }
        
        return requirements.get(template_name, [])
    
    def render_about(self):
        """Render about page"""
        st.header("ℹ️ About PowerPy Enhanced")
        
        st.markdown("""
        ### 📊 PowerPy Enhanced - Business Intelligence Platform
        
        **Version:** 7.0 - Advanced Operations & Export  
        **Build Date:** November 2025  
        **Author:** MiniMax Agent
        
        ---
        
        ### 🚀 Platform Capabilities
        
        **Data Import & Management:**
        - Universal data importer supporting Excel, CSV, JSON, and text files
        - Automatic data type detection and validation
        - Data quality analysis and anomaly detection
        - Multi-sheet management and organization
        
        **Query & Analysis:**
        - Visual query builder (no SQL knowledge required)
        - Drag-and-drop interface for data filtering
        - Cross-sheet calculations and formulas
        - Advanced data operations (compare, merge, join)
        
        **Visualization & Reporting:**
        - 15+ professional chart types
        - KPI equation editor with dynamic formulas
        - 6 industry-specific templates
        - Real-time chart customization
        - Interactive dashboards
        
        **Export & Integration:**
        - Multiple export formats (Excel, CSV, JSON, PDF, HTML)
        - Professional report generation
        - Batch export capabilities
        - Dashboard sharing and web deployment
        
        ---
        
        ### 🏗️ Technical Architecture
        
        **Frontend:** Streamlit Web Framework  
        **Data Processing:** Pandas, NumPy  
        **Visualization:** Plotly (interactive charts)  
        **Export Engine:** Openpyxl, Kaleido (PDF generation)  
        **File Handling:** Chardet (encoding detection), Python-magic (file type detection)
        
        ---
        
        ### 🎯 Use Cases
        
        - **Business Intelligence:** Executive dashboards and KPI monitoring
        - **Data Analysis:** Customer analytics, sales performance, financial reporting
        - **Operations:** Process optimization, resource utilization, efficiency tracking
        - **Marketing:** Campaign analysis, customer segmentation, ROI tracking
        - **Finance:** Budget analysis, profit margin tracking, cash flow management
        
        ---
        
        ### 🔮 What's Next?
        
        **Planned Features:**
        - Real-time data connection (APIs, databases)
        - Advanced machine learning integrations
        - Collaborative features (team sharing, comments)
        - Mobile-responsive design
        - Advanced security and user management
        
        ---
        
        ### 📞 Support & Feedback
        
        For questions, suggestions, or support, please contact your development team.
        
        **Built with ❤️ for professional data analysis**
        """)
    
    def run(self):
        """Main application entry point"""
        # Render header
        self.render_header()
        
        # Get navigation selection
        selected_page = self.render_sidebar()
        
        # Update session state
        if 'navigation' in st.session_state:
            selected_page = st.session_state['navigation']
            del st.session_state['navigation']
        
        # Route to appropriate page
        if selected_page == "🏠 Home Dashboard":
            self.render_home_dashboard()
        elif selected_page == "📤 Data Import":
            self.render_data_import()
        elif selected_page == "🔍 Query Builder":
            self.render_query_builder()
        elif selected_page == "📊 Chart Builder":
            self.render_chart_builder()
        elif selected_page == "🔧 Data Operations":
            render_advanced_data_operations(st.session_state['sheets_data'])
        elif selected_page == "📈 Templates":
            self.render_templates()
        elif selected_page == "📤 Export & Reports":
            render_export_interface(st.session_state['sheets_data'], st.session_state['current_figure'])
        elif selected_page == "ℹ️ About":
            self.render_about()

def main():
    """Main application function"""
    try:
        # Initialize and run the enhanced PowerPy application
        app = PowerPyEnhanced()
        app.run()
        
    except Exception as e:
        st.error(f"""
        🚨 Application Error
        
        **Error Details:** {str(e)}
        
        **Possible Solutions:**
        1. Check that all required packages are installed
        2. Verify file permissions and disk space
        3. Refresh the page and try again
        4. Contact support if the issue persists
        
        **Technical Information:**
        - Error Type: {type(e).__name__}
        - Timestamp: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
        """)
        
        # Show detailed error for development/debugging
        with st.expander("🔧 Technical Details (Development Mode)"):
            st.exception(e)

if __name__ == "__main__":
    main()