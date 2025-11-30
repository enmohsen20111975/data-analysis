"""
Advanced Data Operations Module for PowerPy
Handles cross-sheet calculations, data merging, comparison, and advanced analytics
"""

import pandas as pd
import numpy as np
import streamlit as st
from typing import Dict, List, Any, Optional, Tuple
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import json
import re
from pathlib import Path

class AdvancedDataOperations:
    """Advanced data manipulation and analysis operations"""
    
    def __init__(self):
        self.sheet_operations = {}
        self.cross_sheet_formulas = {}
        
    def compare_sheets(self, sheet1: pd.DataFrame, sheet2: pd.DataFrame, 
                      sheet1_name: str, sheet2_name: str) -> Dict[str, Any]:
        """
        Compare two sheets and identify differences
        
        Args:
            sheet1, sheet2: DataFrames to compare
            sheet1_name, sheet2_name: Names for identification
            
        Returns:
            Dictionary with comparison results
        """
        try:
            # Find common columns
            common_cols = list(set(sheet1.columns) & set(sheet2.columns))
            unique_to_sheet1 = list(set(sheet1.columns) - set(sheet2.columns))
            unique_to_sheet2 = list(set(sheet2.columns) - set(sheet1.columns))
            
            # Compare data types for common columns
            dtype_differences = {}
            for col in common_cols:
                if str(sheet1[col].dtype) != str(sheet2[col].dtype):
                    dtype_differences[col] = {
                        'sheet1': str(sheet1[col].dtype),
                        'sheet2': str(sheet2[col].dtype)
                    }
            
            # Compare data values (only for common columns)
            data_differences = {}
            row_differences = []
            
            if len(common_cols) > 0:
                # Find rows with differences
                common_data1 = sheet1[common_cols].reset_index(drop=True)
                common_data2 = sheet2[common_cols].reset_index(drop=True)
                
                # Pad shorter dataframe with NaN
                max_rows = max(len(common_data1), len(common_data2))
                if len(common_data1) < max_rows:
                    for col in common_cols:
                        common_data1.loc[len(common_data1):max_rows-1, col] = np.nan
                if len(common_data2) < max_rows:
                    for col in common_cols:
                        common_data2.loc[len(common_data2):max_rows-1, col] = np.nan
                
                # Compare each row
                for i in range(max_rows):
                    row1 = common_data1.iloc[i]
                    row2 = common_data2.iloc[i]
                    
                    if not row1.equals(row2):
                        differences = {}
                        for col in common_cols:
                            val1 = row1[col]
                            val2 = row2[col]
                            if pd.isna(val1) and pd.isna(val2):
                                continue
                            elif pd.isna(val1) or pd.isna(val2) or val1 != val2:
                                differences[col] = {
                                    'sheet1_value': val1,
                                    'sheet2_value': val2
                                }
                        
                        if differences:
                            row_differences.append({
                                'row_index': i,
                                'differences': differences
                            })
            
            # Summary statistics
            comparison_summary = {
                'sheets_compared': [sheet1_name, sheet2_name],
                'total_columns_sheet1': len(sheet1.columns),
                'total_columns_sheet2': len(sheet2.columns),
                'common_columns': len(common_cols),
                'unique_columns_sheet1': len(unique_to_sheet1),
                'unique_columns_sheet2': len(unique_to_sheet2),
                'total_rows_sheet1': len(sheet1),
                'total_rows_sheet2': len(sheet2),
                'rows_with_differences': len(row_differences),
                'data_type_differences': dtype_differences,
                'unique_to_sheet1': unique_to_sheet1,
                'unique_to_sheet2': unique_to_sheet2,
                'detailed_row_differences': row_differences
            }
            
            return comparison_summary
            
        except Exception as e:
            st.error(f"Error comparing sheets: {str(e)}")
            return {}
    
    def merge_sheets(self, sheet1: pd.DataFrame, sheet2: pd.DataFrame, 
                    merge_type: str = 'outer', key_columns: List[str] = None) -> pd.DataFrame:
        """
        Merge two sheets using various merge strategies
        
        Args:
            sheet1, sheet2: DataFrames to merge
            merge_type: 'inner', 'outer', 'left', 'right'
            key_columns: Columns to use for merging
            
        Returns:
            Merged DataFrame
        """
        try:
            if key_columns is None:
                # Find common columns as potential keys
                common_cols = list(set(sheet1.columns) & set(sheet2.columns))
                if common_cols:
                    key_columns = common_cols[:1]  # Use first common column
                else:
                    st.warning("No common columns found. Cannot perform merge with keys.")
                    return pd.DataFrame()
            
            # Perform merge
            merged_df = pd.merge(sheet1, sheet2, how=merge_type, on=key_columns, suffixes=('_sheet1', '_sheet2'))
            
            return merged_df
            
        except Exception as e:
            st.error(f"Error merging sheets: {str(e)}")
            return pd.DataFrame()
    
    def create_cross_sheet_formula(self, formula_text: str, sheets_data: Dict[str, pd.DataFrame]) -> Any:
        """
        Create and execute formulas that reference multiple sheets
        
        Args:
            formula_text: Formula string (e.g., "Sheet1.Revenue + Sheet2.Costs")
            sheets_data: Dictionary of sheet name -> DataFrame mapping
            
        Returns:
            Result of formula execution
        """
        try:
            # Parse formula to identify sheet references
            sheet_refs = re.findall(r'([A-Za-z0-9_]+)\.([A-Za-z0-9_]+)', formula_text)
            
            if not sheet_refs:
                # Try to parse without sheet prefix (assume first sheet)
                if len(sheets_data) > 0:
                    first_sheet = list(sheets_data.keys())[0]
                    formula_text = f"{first_sheet}.{formula_text}"
                    sheet_refs = [(first_sheet, formula_text)]
            
            # Build evaluation context
            eval_context = {}
            
            for sheet_name, col_name in sheet_refs:
                if sheet_name in sheets_data and col_name in sheets_data[sheet_name].columns:
                    # Calculate sum of the column
                    eval_context[f"{sheet_name}_{col_name}"] = sheets_data[sheet_name][col_name].sum()
                else:
                    st.error(f"Sheet '{sheet_name}' or column '{col_name}' not found")
                    return None
            
            # Replace dot notation with underscore notation
            formula_eval = formula_text
            for sheet_name, col_name in sheet_refs:
                formula_eval = formula_eval.replace(f"{sheet_name}.{col_name}", f"{sheet_name}_{col_name}")
            
            # Execute formula safely
            result = eval(formula_eval, {"__builtins__": {}}, eval_context)
            
            return result
            
        except Exception as e:
            st.error(f"Error executing formula: {str(e)}")
            return None
    
    def generate_summary_statistics(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Generate comprehensive summary statistics for a DataFrame
        
        Args:
            df: Input DataFrame
            
        Returns:
            Dictionary with summary statistics
        """
        try:
            summary = {
                'basic_info': {
                    'rows': len(df),
                    'columns': len(df.columns),
                    'memory_usage_mb': df.memory_usage(deep=True).sum() / (1024**2)
                },
                'column_types': df.dtypes.to_dict(),
                'missing_values': df.isnull().sum().to_dict(),
                'missing_percentage': (df.isnull().sum() / len(df) * 100).round(2).to_dict()
            }
            
            # Numeric columns statistics
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 0:
                summary['numeric_summary'] = df[numeric_cols].describe().to_dict()
            
            # Categorical columns statistics
            categorical_cols = df.select_dtypes(include=['object']).columns
            if len(categorical_cols) > 0:
                summary['categorical_summary'] = {}
                for col in categorical_cols:
                    summary['categorical_summary'][col] = {
                        'unique_values': df[col].nunique(),
                        'most_frequent': df[col].mode().iloc[0] if not df[col].mode().empty else None,
                        'frequency_distribution': df[col].value_counts().head(5).to_dict()
                    }
            
            return summary
            
        except Exception as e:
            st.error(f"Error generating summary statistics: {str(e)}")
            return {}
    
    def detect_data_anomalies(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Detect anomalies and outliers in the data
        
        Args:
            df: Input DataFrame
            
        Returns:
            Dictionary with anomaly detection results
        """
        try:
            anomalies = {}
            
            # Detect outliers in numeric columns using IQR method
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            for col in numeric_cols:
                if df[col].notna().sum() > 0:
                    Q1 = df[col].quantile(0.25)
                    Q3 = df[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    
                    outliers = df[(df[col] < lower_bound) | (df[col] > upper_bound)]
                    anomalies[col] = {
                        'outlier_count': len(outliers),
                        'outlier_percentage': (len(outliers) / len(df)) * 100,
                        'lower_bound': lower_bound,
                        'upper_bound': upper_bound,
                        'outlier_indices': outliers.index.tolist()
                    }
            
            # Detect duplicate rows
            duplicates = df.duplicated()
            anomalies['duplicate_rows'] = {
                'count': duplicates.sum(),
                'percentage': (duplicates.sum() / len(df)) * 100,
                'duplicate_indices': df[duplicates].index.tolist()
            }
            
            # Detect missing data patterns
            missing_patterns = {}
            for col in df.columns:
                if df[col].isnull().sum() > 0:
                    missing_patterns[col] = {
                        'missing_count': df[col].isnull().sum(),
                        'missing_percentage': (df[col].isnull().sum() / len(df)) * 100
                    }
            
            anomalies['missing_data_patterns'] = missing_patterns
            
            return anomalies
            
        except Exception as e:
            st.error(f"Error detecting anomalies: {str(e)}")
            return {}
    
    def create_data_validation_rules(self, df: pd.DataFrame) -> Dict[str, Any]:
        """
        Create data validation rules based on data analysis
        
        Args:
            df: Input DataFrame
            
        Returns:
            Dictionary with validation rules
        """
        try:
            rules = {}
            
            for col in df.columns:
                col_rules = {}
                
                # Data type validation
                col_rules['data_type'] = str(df[col].dtype)
                
                # Required field validation
                if df[col].isnull().sum() == 0:
                    col_rules['is_required'] = True
                else:
                    col_rules['is_required'] = False
                    col_rules['null_count'] = df[col].isnull().sum()
                
                # Numeric range validation (for numeric columns)
                if df[col].dtype in ['int64', 'float64']:
                    if df[col].notna().sum() > 0:
                        col_rules['min_value'] = float(df[col].min())
                        col_rules['max_value'] = float(df[col].max())
                
                # String length validation (for text columns)
                if df[col].dtype == 'object':
                    if df[col].notna().sum() > 0:
                        col_rules['min_length'] = df[col].astype(str).str.len().min()
                        col_rules['max_length'] = df[col].astype(str).str.len().max()
                
                # Unique value validation
                unique_count = df[col].nunique()
                total_count = len(df[col])
                if unique_count == total_count:
                    col_rules['is_unique'] = True
                else:
                    col_rules['is_unique'] = False
                    col_rules['duplicate_count'] = total_count - unique_count
                
                rules[col] = col_rules
            
            return rules
            
        except Exception as e:
            st.error(f"Error creating validation rules: {str(e)}")
            return {}

# Streamlit UI Functions
def render_advanced_data_operations(sheets_data: Dict[str, pd.DataFrame]):
    """Render advanced data operations interface"""
    
    st.header("🔧 Advanced Data Operations")
    
    if not sheets_data:
        st.warning("Please upload and process data sheets first.")
        return
    
    # Sheet comparison
    st.subheader("📊 Compare Sheets")
    sheet_names = list(sheets_data.keys())
    
    col1, col2 = st.columns(2)
    with col1:
        sheet1_name = st.selectbox("Select First Sheet:", sheet_names, key="sheet1_select")
        sheet1 = sheets_data[sheet1_name]
    
    with col2:
        available_sheets = [s for s in sheet_names if s != sheet1_name]
        if available_sheets:
            sheet2_name = st.selectbox("Select Second Sheet:", available_sheets, key="sheet2_select")
            sheet2 = sheets_data[sheet2_name]
            
            if st.button("🔍 Compare Sheets"):
                operations = AdvancedDataOperations()
                comparison = operations.compare_sheets(sheet1, sheet2, sheet1_name, sheet2_name)
                
                if comparison:
                    st.success("Comparison completed!")
                    
                    # Display comparison summary
                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Common Columns", comparison['common_columns'])
                    with col2:
                        st.metric("Total Rows", f"{comparison['total_rows_sheet1']} vs {comparison['total_rows_sheet2']}")
                    with col3:
                        st.metric("Different Rows", comparison['rows_with_differences'])
                    
                    # Detailed results
                    with st.expander("📋 Detailed Comparison Results"):
                        st.json(comparison)
        else:
            st.info("Upload another sheet to compare")
    
    # Sheet merging
    st.subheader("🔗 Merge Sheets")
    
    merge_col1, merge_col2 = st.columns(2)
    with merge_col1:
        merge_sheet1 = st.selectbox("First Sheet:", sheet_names, key="merge_sheet1")
        merge_key = st.selectbox("Key Column:", list(sheets_data[merge_sheet1].columns), key="merge_key")
    
    with merge_col2:
        merge_sheet2_options = [s for s in sheet_names if s != merge_sheet1]
        if merge_sheet2_options:
            merge_sheet2 = st.selectbox("Second Sheet:", merge_sheet2_options, key="merge_sheet2")
            merge_type = st.selectbox("Merge Type:", ['inner', 'outer', 'left', 'right'], key="merge_type")
            
            if st.button("🔗 Merge Sheets"):
                operations = AdvancedDataOperations()
                merged_data = operations.merge_sheets(
                    sheets_data[merge_sheet1], 
                    sheets_data[merge_sheet2], 
                    merge_type, 
                    [merge_key]
                )
                
                if not merged_data.empty:
                    st.success(f"Successfully merged sheets! Shape: {merged_data.shape}")
                    st.dataframe(merged_data.head(10))
                    
                    # Add merged sheet to main data
                    merged_sheet_name = f"{merge_sheet1}_{merge_type}_{merge_sheet2}"
                    sheets_data[merged_sheet_name] = merged_data
                    
                    st.session_state['sheets_data'] = sheets_data
                else:
                    st.error("Merge failed - check your data and key columns")
    
    # Cross-sheet formulas
    st.subheader("🧮 Cross-Sheet Formulas")
    
    formula_text = st.text_input("Enter Formula (e.g., 'Revenue + Costs'):")
    
    if st.button("⚡ Calculate Formula"):
        if formula_text:
            operations = AdvancedDataOperations()
            result = operations.create_cross_sheet_formula(formula_text, sheets_data)
            
            if result is not None:
                st.success(f"Formula Result: {result}")
            else:
                st.error("Formula calculation failed")
        else:
            st.warning("Please enter a formula")
    
    # Data analysis
    st.subheader("📈 Data Analysis")
    
    analysis_sheet = st.selectbox("Select Sheet for Analysis:", sheet_names, key="analysis_sheet")
    
    if st.button("📊 Generate Analysis"):
        operations = AdvancedDataOperations()
        df = sheets_data[analysis_sheet]
        
        # Summary statistics
        st.markdown("### 📋 Summary Statistics")
        summary = operations.generate_summary_statistics(df)
        st.json(summary)
        
        # Anomaly detection
        st.markdown("### 🔍 Anomaly Detection")
        anomalies = operations.detect_data_anomalies(df)
        st.json(anomalies)
        
        # Validation rules
        st.markdown("### ✅ Data Validation Rules")
        validation_rules = operations.create_data_validation_rules(df)
        st.json(validation_rules)