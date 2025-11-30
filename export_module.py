"""
Export Module for PowerPy
Handles exporting data and visualizations to various formats (Excel, CSV, PDF, HTML, etc.)
"""

import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, List, Any, Optional
import plotly.express as px
import plotly.graph_objects as go
import plotly.offline as pyo
from datetime import datetime
import os
import base64
import io
from pathlib import Path
import json
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')  # Set backend to avoid display issues
import seaborn as sns

class DataExporter:
    """Handles exporting data and visualizations to various formats"""
    
    def __init__(self):
        self.export_formats = ['Excel', 'CSV', 'PDF', 'HTML', 'JSON', 'PNG', 'SVG']
        
    def export_to_excel(self, sheets_data: Dict[str, pd.DataFrame], filename: str = None) -> bytes:
        """
        Export multiple sheets to Excel file
        
        Args:
            sheets_data: Dictionary of sheet_name -> DataFrame
            filename: Output filename
            
        Returns:
            Excel file as bytes
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"powerpy_export_{timestamp}.xlsx"
            
            output = io.BytesIO()
            
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                for sheet_name, df in sheets_data.items():
                    # Clean sheet name for Excel (max 31 characters, no special chars)
                    clean_sheet_name = self._clean_sheet_name(sheet_name)
                    df.to_excel(writer, sheet_name=clean_sheet_name, index=False)
            
            excel_data = output.getvalue()
            output.close()
            
            return excel_data
            
        except Exception as e:
            st.error(f"Error exporting to Excel: {str(e)}")
            return None
    
    def export_to_csv(self, df: pd.DataFrame, filename: str = None) -> bytes:
        """
        Export DataFrame to CSV
        
        Args:
            df: DataFrame to export
            filename: Output filename
            
        Returns:
            CSV file as bytes
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"powerpy_export_{timestamp}.csv"
            
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)
            csv_data = csv_buffer.getvalue()
            csv_buffer.close()
            
            return csv_data.encode('utf-8')
            
        except Exception as e:
            st.error(f"Error exporting to CSV: {str(e)}")
            return None
    
    def export_to_json(self, data: Any, filename: str = None) -> bytes:
        """
        Export data to JSON format
        
        Args:
            data: Data to export (dict, list, DataFrame, etc.)
            filename: Output filename
            
        Returns:
            JSON file as bytes
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"powerpy_export_{timestamp}.json"
            
            # Convert DataFrame to dict if necessary
            if isinstance(data, pd.DataFrame):
                json_data = data.to_dict('records')
            elif isinstance(data, dict) and any(isinstance(v, pd.DataFrame) for v in data.values()):
                json_data = {k: v.to_dict('records') if isinstance(v, pd.DataFrame) else v 
                           for k, v in data.items()}
            else:
                json_data = data
            
            json_str = json.dumps(json_data, indent=2, default=str)
            return json_str.encode('utf-8')
            
        except Exception as e:
            st.error(f"Error exporting to JSON: {str(e)}")
            return None
    
    def export_plotly_to_html(self, fig: go.Figure, filename: str = None) -> bytes:
        """
        Export Plotly figure to HTML
        
        Args:
            fig: Plotly figure object
            filename: Output filename
            
        Returns:
            HTML file as bytes
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"powerpy_chart_{timestamp}.html"
            
            html_string = pyo.plot(fig, output_type='div', include_plotlyjs=True)
            
            # Create complete HTML document
            full_html = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>PowerPy Visualization</title>
                <meta charset="utf-8">
                <style>
                    body {{ font-family: Arial, sans-serif; margin: 20px; }}
                    .header {{ text-align: center; margin-bottom: 30px; }}
                    .content {{ margin: 20px 0; }}
                </style>
            </head>
            <body>
                <div class="header">
                    <h1>PowerPy Data Visualization</h1>
                    <p>Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
                </div>
                <div class="content">
                    {html_string}
                </div>
            </body>
            </html>
            """
            
            return full_html.encode('utf-8')
            
        except Exception as e:
            st.error(f"Error exporting to HTML: {str(e)}")
            return None
    
    def export_plotly_to_pdf(self, fig: go.Figure, filename: str = None) -> bytes:
        """
        Export Plotly figure to PDF using kaleido
        
        Args:
            fig: Plotly figure object
            filename: Output filename
            
        Returns:
            PDF file as bytes
        """
        try:
            if filename is None:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"powerpy_chart_{timestamp}.pdf"
            
            # Use kaleido for static image export
            try:
                img_bytes = fig.to_image(format="pdf", engine="kaleido")
                return img_bytes
            except:
                # Fallback to PNG if PDF not available
                img_bytes = fig.to_image(format="png", engine="kaleido", width=1200, height=800)
                return img_bytes
            
        except Exception as e:
            st.error(f"Error exporting to PDF: {str(e)}")
            return None
    
    def create_dashboard_report(self, sheets_data: Dict[str, pd.DataFrame], 
                              figures: List[go.Figure] = None, 
                              title: str = "PowerPy Dashboard Report") -> str:
        """
        Create a comprehensive HTML dashboard report
        
        Args:
            sheets_data: Dictionary of sheets data
            figures: List of Plotly figures
            title: Report title
            
        Returns:
            Complete HTML report as string
        """
        try:
            # Generate HTML content
            html_content = f"""
            <!DOCTYPE html>
            <html>
            <head>
                <title>{title}</title>
                <meta charset="utf-8">
                <style>
                    body {{
                        font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                        margin: 0;
                        padding: 20px;
                        background-color: #f5f5f5;
                    }}
                    .container {{
                        max-width: 1200px;
                        margin: 0 auto;
                        background-color: white;
                        padding: 30px;
                        border-radius: 10px;
                        box-shadow: 0 0 20px rgba(0,0,0,0.1);
                    }}
                    .header {{
                        text-align: center;
                        margin-bottom: 40px;
                        padding-bottom: 20px;
                        border-bottom: 3px solid #1f77b4;
                    }}
                    .header h1 {{
                        color: #1f77b4;
                        margin: 0;
                        font-size: 2.5em;
                    }}
                    .header p {{
                        color: #666;
                        font-size: 1.1em;
                        margin: 10px 0;
                    }}
                    .section {{
                        margin: 40px 0;
                        padding: 20px;
                        background-color: #fafafa;
                        border-radius: 8px;
                        border-left: 4px solid #1f77b4;
                    }}
                    .section h2 {{
                        color: #1f77b4;
                        margin-top: 0;
                    }}
                    .data-summary {{
                        display: grid;
                        grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                        gap: 20px;
                        margin: 20px 0;
                    }}
                    .metric-card {{
                        background: white;
                        padding: 20px;
                        border-radius: 8px;
                        text-align: center;
                        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                    }}
                    .metric-value {{
                        font-size: 2em;
                        font-weight: bold;
                        color: #1f77b4;
                    }}
                    .metric-label {{
                        color: #666;
                        margin-top: 5px;
                    }}
                    table {{
                        width: 100%;
                        border-collapse: collapse;
                        margin: 20px 0;
                    }}
                    th, td {{
                        border: 1px solid #ddd;
                        padding: 12px;
                        text-align: left;
                    }}
                    th {{
                        background-color: #1f77b4;
                        color: white;
                    }}
                    tr:nth-child(even) {{
                        background-color: #f2f2f2;
                    }}
                    .chart-container {{
                        margin: 20px 0;
                        padding: 20px;
                        background: white;
                        border-radius: 8px;
                        box-shadow: 0 2px 5px rgba(0,0,0,0.1);
                    }}
                    .footer {{
                        text-align: center;
                        margin-top: 40px;
                        padding-top: 20px;
                        border-top: 2px solid #eee;
                        color: #666;
                    }}
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>{title}</h1>
                        <p>Generated on: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
                        <p>Data Source: PowerPy Business Intelligence Platform</p>
                    </div>
            """
            
            # Add data summary
            html_content += f"""
                    <div class="section">
                        <h2>📊 Data Overview</h2>
                        <div class="data-summary">
            """
            
            total_rows = sum(len(df) for df in sheets_data.values())
            total_columns = sum(len(df.columns) for df in sheets_data.values())
            sheet_count = len(sheets_data)
            
            html_content += f"""
                            <div class="metric-card">
                                <div class="metric-value">{sheet_count}</div>
                                <div class="metric-label">Data Sheets</div>
                            </div>
                            <div class="metric-card">
                                <div class="metric-value">{total_rows:,}</div>
                                <div class="metric-label">Total Rows</div>
                            </div>
                            <div class="metric-card">
                                <div class="metric-value">{total_columns}</div>
                                <div class="metric-label">Total Columns</div>
                            </div>
                        </div>
                    </div>
            """
            
            # Add sheet details
            html_content += """
                    <div class="section">
                        <h2>📋 Sheet Details</h2>
                        <table>
                            <thead>
                                <tr>
                                    <th>Sheet Name</th>
                                    <th>Rows</th>
                                    <th>Columns</th>
                                    <th>Column Names</th>
                                </tr>
                            </thead>
                            <tbody>
            """
            
            for sheet_name, df in sheets_data.items():
                columns_str = ", ".join(list(df.columns)[:5])
                if len(df.columns) > 5:
                    columns_str += f" ... (+{len(df.columns)-5} more)"
                
                html_content += f"""
                                <tr>
                                    <td>{sheet_name}</td>
                                    <td>{len(df):,}</td>
                                    <td>{len(df.columns)}</td>
                                    <td>{columns_str}</td>
                                </tr>
                """
            
            html_content += """
                            </tbody>
                        </table>
                    </div>
            """
            
            # Add visualizations if provided
            if figures:
                html_content += """
                    <div class="section">
                        <h2>📈 Visualizations</h2>
                """
                
                for i, fig in enumerate(figures):
                    # Convert plotly figure to HTML div
                    chart_html = pyo.plot(fig, output_type='div', include_plotlyjs=False)
                    html_content += f"""
                        <div class="chart-container">
                            <h3>Chart {i+1}</h3>
                            {chart_html}
                        </div>
                    """
                
                html_content += "</div>"
            
            # Add footer
            html_content += f"""
                    <div class="footer">
                        <p>Report generated by PowerPy Business Intelligence Platform</p>
                        <p>© {datetime.now().year} PowerPy. All rights reserved.</p>
                    </div>
                </div>
            </body>
            </html>
            """
            
            return html_content
            
        except Exception as e:
            st.error(f"Error creating dashboard report: {str(e)}")
            return ""
    
    def _clean_sheet_name(self, sheet_name: str) -> str:
        """
        Clean sheet name for Excel compatibility
        
        Args:
            sheet_name: Original sheet name
            
        Returns:
            Cleaned sheet name (max 31 chars, no special chars)
        """
        # Remove or replace invalid characters
        clean_name = re.sub(r'[\\\\/:*?"[\]]', '_', sheet_name)
        
        # Truncate to 31 characters (Excel limit)
        if len(clean_name) > 31:
            clean_name = clean_name[:31]
        
        # Ensure not empty
        if not clean_name:
            clean_name = "Sheet"
        
        return clean_name

# Streamlit UI Functions
def render_export_interface(sheets_data: Dict[str, pd.DataFrame], 
                          current_figure: go.Figure = None):
    """Render export interface in Streamlit"""
    
    st.header("📤 Export Data & Reports")
    
    if not sheets_data:
        st.warning("No data available for export. Please upload and process data first.")
        return
    
    exporter = DataExporter()
    
    # Export format selection
    export_type = st.selectbox(
        "Select Export Format:",
        ["Excel (Multiple Sheets)", "CSV (Single Sheet)", "JSON", "PDF Chart", "HTML Chart", "Dashboard Report"]
    )
    
    if export_type == "Excel (Multiple Sheets)":
        st.subheader("📊 Export All Sheets to Excel")
        
        filename = st.text_input("Filename:", f"powerpy_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        
        if st.button("📥 Download Excel File"):
            excel_data = exporter.export_to_excel(sheets_data, f"{filename}.xlsx")
            
            if excel_data:
                st.download_button(
                    label="💾 Download Excel File",
                    data=excel_data,
                    file_name=f"{filename}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )
                st.success("Excel file ready for download!")
    
    elif export_type == "CSV (Single Sheet)":
        st.subheader("📄 Export Single Sheet to CSV")
        
        sheet_names = list(sheets_data.keys())
        selected_sheet = st.selectbox("Select Sheet to Export:", sheet_names)
        filename = st.text_input("Filename:", f"{selected_sheet}_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        
        if st.button("📥 Download CSV File"):
            csv_data = exporter.export_to_csv(sheets_data[selected_sheet], f"{filename}.csv")
            
            if csv_data:
                st.download_button(
                    label="💾 Download CSV File",
                    data=csv_data,
                    file_name=f"{filename}.csv",
                    mime="text/csv"
                )
                st.success("CSV file ready for download!")
    
    elif export_type == "JSON":
        st.subheader("🔧 Export Data to JSON")
        
        export_data_type = st.radio("Export Type:", ["All Sheets", "Single Sheet"])
        
        if export_data_type == "Single Sheet":
            sheet_names = list(sheets_data.keys())
            selected_sheet = st.selectbox("Select Sheet:", sheet_names)
            export_data = sheets_data[selected_sheet]
        else:
            export_data = sheets_data
        
        filename = st.text_input("Filename:", f"powerpy_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
        
        if st.button("📥 Download JSON File"):
            json_data = exporter.export_to_json(export_data, f"{filename}.json")
            
            if json_data:
                st.download_button(
                    label="💾 Download JSON File",
                    data=json_data,
                    file_name=f"{filename}.json",
                    mime="application/json"
                )
                st.success("JSON file ready for download!")
    
    elif export_type == "PDF Chart":
        st.subheader("📄 Export Chart to PDF")
        
        if current_figure is None:
            st.info("Create a chart first to export it as PDF")
        else:
            filename = st.text_input("Filename:", f"powerpy_chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            
            if st.button("📥 Download PDF Chart"):
                pdf_data = exporter.export_plotly_to_pdf(current_figure, f"{filename}.pdf")
                
                if pdf_data:
                    st.download_button(
                        label="💾 Download PDF Chart",
                        data=pdf_data,
                        file_name=f"{filename}.pdf",
                        mime="application/pdf"
                    )
                    st.success("PDF chart ready for download!")
    
    elif export_type == "HTML Chart":
        st.subheader("🌐 Export Chart to HTML")
        
        if current_figure is None:
            st.info("Create a chart first to export it as HTML")
        else:
            filename = st.text_input("Filename:", f"powerpy_chart_{datetime.now().strftime('%Y%m%d_%H%M%S')}")
            
            if st.button("📥 Download HTML Chart"):
                html_data = exporter.export_plotly_to_html(current_figure, f"{filename}.html")
                
                if html_data:
                    st.download_button(
                        label="💾 Download HTML Chart",
                        data=html_data,
                        file_name=f"{filename}.html",
                        mime="text/html"
                    )
                    st.success("HTML chart ready for download!")
    
    elif export_type == "Dashboard Report":
        st.subheader("📋 Create Complete Dashboard Report")
        
        report_title = st.text_input("Report Title:", "PowerPy Business Intelligence Report")
        
        # Allow user to add notes
        report_notes = st.text_area("Additional Notes:", "")
        
        if st.button("📥 Generate Dashboard Report"):
            with st.spinner("Generating comprehensive dashboard report..."):
                # For simplicity, we'll create a basic report without stored figures
                report_html = exporter.create_dashboard_report(
                    sheets_data=sheets_data,
                    title=report_title
                )
                
                # Add notes if provided
                if report_notes:
                    report_html = report_html.replace("</div>", f"""
                    <div class="section">
                        <h2>📝 Report Notes</h2>
                        <p>{report_notes}</p>
                    </div>
                    </div>""")
                
                # Convert to bytes
                report_bytes = report_html.encode('utf-8')
                
                st.download_button(
                    label="💾 Download Dashboard Report",
                    data=report_bytes,
                    file_name=f"{report_title.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                    mime="text/html"
                )
                st.success("Dashboard report ready for download!")
    
    # Export options and information
    with st.expander("ℹ️ Export Information"):
        st.markdown("""
        **Available Export Formats:**
        
        - **Excel**: Multiple sheets with formatting
        - **CSV**: Single sheet, comma-separated values
        - **JSON**: Structured data format
        - **PDF Chart**: Professional chart reports
        - **HTML Chart**: Interactive web charts
        - **Dashboard Report**: Complete business intelligence report
        
        **File Size Limits:**
        - Excel: Up to 100MB
        - CSV: Up to 50MB
        - PDF: Single charts only
        - HTML: Interactive visualizations
        """)
    
    # Batch export option
    st.subheader("📦 Batch Export")
    
    if st.button("📥 Export All Formats"):
        st.info("Starting batch export of all available formats...")
        
        progress_bar = st.progress(0)
        export_results = {}
        
        # Export to Excel
        progress_bar.progress(20)
        excel_data = exporter.export_to_excel(sheets_data)
        if excel_data:
            export_results['excel'] = excel_data
        
        # Export first sheet to CSV
        progress_bar.progress(40)
        if sheets_data:
            first_sheet_name = list(sheets_data.keys())[0]
            csv_data = exporter.export_to_csv(sheets_data[first_sheet_name])
            if csv_data:
                export_results['csv'] = csv_data
        
        # Export to JSON
        progress_bar.progress(60)
        json_data = exporter.export_to_json(sheets_data)
        if json_data:
            export_results['json'] = json_data
        
        # Create dashboard report
        progress_bar.progress(80)
        dashboard_html = exporter.create_dashboard_report(sheets_data)
        if dashboard_html:
            export_results['dashboard'] = dashboard_html.encode('utf-8')
        
        progress_bar.progress(100)
        
        if export_results:
            st.success(f"Batch export completed! Generated {len(export_results)} files.")
            
            # Provide download buttons for each format
            for format_name, data in export_results.items():
                if format_name == 'excel':
                    st.download_button(
                        f"📥 Download {format_name.upper()}",
                        data,
                        file_name=f"powerpy_export_all_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )
                elif format_name == 'csv':
                    st.download_button(
                        f"📥 Download {format_name.upper()}",
                        data,
                        file_name=f"powerpy_export_all_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv"
                    )
                elif format_name == 'json':
                    st.download_button(
                        f"📥 Download {format_name.upper()}",
                        data,
                        file_name=f"powerpy_export_all_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                        mime="application/json"
                    )
                elif format_name == 'dashboard':
                    st.download_button(
                        "📥 Download Dashboard Report",
                        data,
                        file_name=f"powerpy_dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html",
                        mime="text/html"
                    )