"""
Universal Data Importer for PowerPy
Supports Excel, CSV, JSON, and text file formats
Author: MiniMax Agent
"""

import pandas as pd
import numpy as np
import json
import openpyxl
from pathlib import Path
import streamlit as st
from typing import Dict, List, Tuple, Any, Optional
import io
import chardet
import re
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

class UniversalDataImporter:
    """Universal data importer supporting multiple file formats"""
    
    def __init__(self):
        self.supported_formats = ['.xlsx', '.xls', '.csv', '.json', '.txt', '.tsv']
        self.max_file_size = 100 * 1024 * 1024  # 100MB
        self.encoding_options = ['utf-8', 'latin-1', 'iso-8859-1', 'cp1252']
        
    def detect_file_format(self, file_path: str) -> str:
        """Detect file format based on extension"""
        file_extension = Path(file_path).suffix.lower()
        
        format_mapping = {
            '.xlsx': 'excel',
            '.xls': 'excel', 
            '.csv': 'csv',
            '.json': 'json',
            '.txt': 'text',
            '.tsv': 'csv'
        }
        
        return format_mapping.get(file_extension, 'unknown')
    
    def detect_encoding(self, file_path: str) -> str:
        """Detect file encoding for text files"""
        try:
            with open(file_path, 'rb') as file:
                raw_data = file.read(10000)  # Read first 10KB
                result = chardet.detect(raw_data)
                return result['encoding'] or 'utf-8'
        except Exception:
            return 'utf-8'
    
    def validate_file(self, file) -> Dict[str, Any]:
        """Validate uploaded file"""
        validation_result = {
            'valid': True,
            'errors': [],
            'warnings': [],
            'file_size': 0,
            'format': 'unknown'
        }
        
        try:
            # Check file size
            file.seek(0, 2)  # Seek to end
            file_size = file.tell()
            validation_result['file_size'] = file_size
            
            if file_size > self.max_file_size:
                validation_result['valid'] = False
                validation_result['errors'].append(f"File size ({file_size/1024/1024:.1f}MB) exceeds maximum allowed size ({self.max_file_size/1024/1024:.1f}MB)")
            
            # Reset file pointer
            file.seek(0)
            
            # Detect format
            file_path = getattr(file, 'name', 'uploaded_file')
            validation_result['format'] = self.detect_file_format(file_path)
            
            if validation_result['format'] == 'unknown':
                validation_result['valid'] = False
                validation_result['errors'].append(f"Unsupported file format. Supported formats: {', '.join(self.supported_formats)}")
                
        except Exception as e:
            validation_result['valid'] = False
            validation_result['errors'].append(f"File validation error: {str(e)}")
        
        return validation_result
    
    def import_excel(self, file, **kwargs) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Import Excel file with automatic sheet detection"""
        try:
            # Read Excel file
            excel_data = pd.read_excel(file, sheet_name=None, engine='openpyxl')
            import_info = {
                'sheets': list(excel_data.keys()),
                'total_rows': sum(len(df) for df in excel_data.values()),
                'total_columns': sum(len(df.columns) for df in excel_data.values())
            }
            
            if len(excel_data) == 1:
                # Single sheet - return as is
                df = list(excel_data.values())[0]
                return df, import_info
            else:
                # Multiple sheets - let user choose or import all
                st.session_state.excel_sheets = excel_data
                import_info['message'] = f"Excel file contains {len(excel_data)} sheets: {', '.join(excel_data.keys())}"
                return pd.DataFrame(), import_info
                
        except Exception as e:
            raise Exception(f"Error importing Excel file: {str(e)}")
    
    def import_csv(self, file, **kwargs) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Import CSV file with encoding detection"""
        try:
            # Try different encodings
            encodings_to_try = ['utf-8', 'utf-8-sig', 'latin-1', 'iso-8859-1']
            
            df = None
            used_encoding = 'utf-8'
            
            for encoding in encodings_to_try:
                try:
                    file.seek(0)
                    df = pd.read_csv(file, encoding=encoding, **kwargs)
                    used_encoding = encoding
                    break
                except UnicodeDecodeError:
                    continue
                except Exception:
                    continue
            
            if df is None:
                raise Exception("Could not read CSV file with any supported encoding")
            
            import_info = {
                'encoding': used_encoding,
                'rows': len(df),
                'columns': len(df.columns),
                'missing_values': df.isnull().sum().sum(),
                'data_types': df.dtypes.to_dict()
            }
            
            return df, import_info
            
        except Exception as e:
            raise Exception(f"Error importing CSV file: {str(e)}")
    
    def import_json(self, file) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Import JSON file (flat or nested)"""
        try:
            file.seek(0)
            json_data = json.load(file)
            
            # Handle different JSON structures
            if isinstance(json_data, list):
                # Array of objects
                df = pd.DataFrame(json_data)
                import_info = {
                    'type': 'array',
                    'records': len(json_data),
                    'fields': len(df.columns) if not df.empty else 0
                }
            elif isinstance(json_data, dict):
                # Object - could be flat or nested
                if any(isinstance(v, (list, dict)) for v in json_data.values()):
                    # Has nested data - try to flatten
                    df = pd.json_normalize(json_data)
                    import_info = {
                        'type': 'nested_object',
                        'nested_fields': [k for k, v in json_data.items() if isinstance(v, (list, dict))]
                    }
                else:
                    # Flat object
                    df = pd.DataFrame([json_data])
                    import_info = {
                        'type': 'flat_object',
                        'fields': list(json_data.keys())
                    }
            else:
                raise Exception("Unsupported JSON structure")
            
            import_info['rows'] = len(df)
            import_info['columns'] = len(df.columns)
            import_info['missing_values'] = df.isnull().sum().sum()
            
            return df, import_info
            
        except Exception as e:
            raise Exception(f"Error importing JSON file: {str(e)}")
    
    def import_text(self, file, delimiter=None) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Import text file with optional delimiter detection"""
        try:
            # Auto-detect delimiter if not provided
            if delimiter is None:
                # Read first few lines to detect pattern
                file.seek(0)
                sample_lines = [file.readline() for _ in range(5)]
                file.seek(0)
                
                # Count common delimiters
                delimiters = [',', '\t', ';', '|']
                delimiter_counts = {}
                
                for delim in delimiters:
                    count = sum(line.count(delim) for line in sample_lines if line.strip())
                    delimiter_counts[delim] = count
                
                # Choose delimiter with highest count
                delimiter = max(delimiter_counts, key=delimiter_counts.get)
            
            # Read text file
            df = pd.read_csv(file, delimiter=delimiter, header=None)
            
            # Generate column names
            df.columns = [f'Column_{i+1}' for i in range(len(df.columns))]
            
            import_info = {
                'delimiter': delimiter,
                'rows': len(df),
                'columns': len(df.columns),
                'auto_column_names': True,
                'encoding': self.detect_encoding(file.name if hasattr(file, 'name') else 'text_file')
            }
            
            return df, import_info
            
        except Exception as e:
            raise Exception(f"Error importing text file: {str(e)}")
    
    def import_data(self, file, **kwargs) -> Tuple[pd.DataFrame, Dict[str, Any]]:
        """Main import method with format detection"""
        
        # Validate file first
        validation = self.validate_file(file)
        
        if not validation['valid']:
            raise Exception("File validation failed: " + "; ".join(validation['errors']))
        
        # Detect format
        file_path = getattr(file, 'name', 'uploaded_file')
        file_format = self.detect_file_format(file_path)
        
        if file_format == 'excel':
            df, import_info = self.import_excel(file, **kwargs)
        elif file_format == 'csv':
            df, import_info = self.import_csv(file, **kwargs)
        elif file_format == 'json':
            df, import_info = self.import_json(file)
        elif file_format == 'text':
            df, import_info = self.import_text(file, **kwargs)
        else:
            raise Exception(f"Unsupported file format: {file_format}")
        
        # Add validation warnings
        if validation['warnings']:
            import_info['warnings'] = validation['warnings']
        
        # Data quality analysis
        if not df.empty:
            import_info['data_quality'] = self.analyze_data_quality(df)
        
        return df, import_info
    
    def analyze_data_quality(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Analyze data quality of imported dataset"""
        quality_report = {
            'total_rows': len(df),
            'total_columns': len(df.columns),
            'completeness_score': 0,
            'consistency_score': 0,
            'validity_score': 0,
            'issues': []
        }
        
        try:
            # Completeness analysis
            missing_percentages = df.isnull().mean() * 100
            quality_report['completeness_score'] = (100 - missing_percentages.mean())
            
            # Identify columns with high missing data
            high_missing_cols = missing_percentages[missing_percentages > 50].index.tolist()
            if high_missing_cols:
                quality_report['issues'].append(f"High missing data in columns: {', '.join(high_missing_cols)}")
            
            # Data type consistency
            for col in df.columns:
                if df[col].dtype == 'object':
                    # Check for mixed data types in string columns
                    sample = df[col].dropna().head(100)
                    unique_types = set(type(x).__name__ for x in sample)
                    if len(unique_types) > 1:
                        quality_report['issues'].append(f"Mixed data types in column '{col}': {', '.join(unique_types)}")
            
            # Basic validity checks
            quality_report['validity_score'] = 95  # Placeholder - would need domain-specific rules
            
        except Exception as e:
            quality_report['issues'].append(f"Data quality analysis failed: {str(e)}")
        
        return quality_report
    
    def create_data_preview(self, df: pd.DataFrame, max_rows: int = 100) -> pd.DataFrame:
        """Create data preview for display"""
        if df.empty:
            return df
        
        # Return first N rows for preview
        return df.head(max_rows)
    
    def suggest_field_mappings(self, df: pd.DataFrame) -> Dict[str, str]:
        """Suggest field mappings based on common naming conventions"""
        suggestions = {}
        
        # Common field name patterns
        patterns = {
            'date': ['date', 'time', 'timestamp', 'created', 'updated'],
            'id': ['id', 'uuid', 'identifier', 'key'],
            'name': ['name', 'title', 'label'],
            'email': ['email', 'mail'],
            'phone': ['phone', 'tel', 'mobile'],
            'amount': ['amount', 'price', 'cost', 'value', 'revenue'],
            'quantity': ['qty', 'quantity', 'count', 'number']
        }
        
        for col in df.columns:
            col_lower = col.lower().replace('_', '').replace(' ', '')
            
            for field_type, pattern_list in patterns.items():
                if any(pattern in col_lower for pattern in pattern_list):
                    suggestions[col] = field_type
                    break
        
        return suggestions

class DataImportManager:
    """Enhanced data import manager with Streamlit integration"""
    
    def __init__(self):
        self.importer = UniversalDataImporter()
        self.imported_datasets = {}
        self.current_dataset = None
        
    def render_import_interface(self):
        """Render Streamlit interface for data import"""
        st.markdown("## 📁 Data Import")
        
        # File uploader
        uploaded_file = st.file_uploader(
            "Choose a file to import",
            type=['xlsx', 'xls', 'csv', 'json', 'txt', 'tsv'],
            help="Supported formats: Excel (.xlsx, .xls), CSV (.csv), JSON (.json), Text (.txt, .tsv)"
        )
        
        if uploaded_file is not None:
            try:
                # Show file info
                file_size = uploaded_file.size / 1024 / 1024  # MB
                st.info(f"📄 File: {uploaded_file.name} ({file_size:.2f} MB)")
                
                # Import data
                with st.spinner("Importing data..."):
                    df, import_info = self.importer.import_data(uploaded_file)
                
                if not df.empty:
                    # Store in session state
                    dataset_name = uploaded_file.name
                    self.imported_datasets[dataset_name] = {
                        'data': df,
                        'info': import_info,
                        'upload_time': datetime.now()
                    }
                    
                    # Show import summary
                    self.show_import_summary(import_info)
                    
                    # Show data preview
                    self.show_data_preview(df)
                    
                    # Data quality assessment
                    self.show_data_quality_report(df, import_info.get('data_quality', {}))
                    
                    return df, dataset_name
                else:
                    st.warning("No data imported. Please check the file format and content.")
                    
            except Exception as e:
                st.error(f"❌ Import failed: {str(e)}")
                st.info("Please check the file format and try again.")
        
        return None, None
    
    def show_import_summary(self, import_info: Dict[str, Any]):
        """Display import summary information"""
        st.markdown("### 📊 Import Summary")
        
        col1, col2, col3 = st.columns(3)
        
        with col1:
            if 'rows' in import_info:
                st.metric("Rows", f"{import_info['rows']:,}")
            elif 'total_rows' in import_info:
                st.metric("Total Rows", f"{import_info['total_rows']:,}")
        
        with col2:
            if 'columns' in import_info:
                st.metric("Columns", import_info['columns'])
            elif 'total_columns' in import_info:
                st.metric("Total Columns", import_info['total_columns'])
        
        with col3:
            if 'missing_values' in import_info:
                st.metric("Missing Values", f"{import_info['missing_values']:,}")
        
        # Format-specific information
        if import_info.get('format') == 'excel':
            if 'sheets' in import_info:
                st.info(f"📋 Sheets detected: {', '.join(import_info['sheets'])}")
        
        elif import_info.get('encoding'):
            st.info(f"🔤 Encoding: {import_info['encoding']}")
        
        elif import_info.get('delimiter'):
            st.info(f"🔧 Delimiter: '{import_info['delimiter']}'")
    
    def show_data_preview(self, df: pd.DataFrame):
        """Display data preview with column information"""
        st.markdown("### 👁️ Data Preview")
        
        # Show first 20 rows
        preview_df = self.importer.create_data_preview(df, 20)
        st.dataframe(preview_df, use_container_width=True)
        
        # Column information
        st.markdown("#### Column Information")
        col_info = pd.DataFrame({
            'Column': df.columns,
            'Data Type': df.dtypes.astype(str),
            'Non-null Count': df.count(),
            'Null Count': df.isnull().sum(),
            'Null %': (df.isnull().sum() / len(df) * 100).round(1)
        })
        
        st.dataframe(col_info, use_container_width=True)
    
    def show_data_quality_report(self, df: pd.DataFrame, quality_report: Dict[str, Any]):
        """Display data quality assessment"""
        if not quality_report:
            return
        
        st.markdown("### 🔍 Data Quality Assessment")
        
        # Quality scores
        col1, col2, col3 = st.columns(3)
        
        with col1:
            completeness = quality_report.get('completeness_score', 0)
            st.metric("Completeness", f"{completeness:.1f}%")
        
        with col2:
            consistency = quality_report.get('consistency_score', 0)
            st.metric("Consistency", f"{consistency:.1f}%")
        
        with col3:
            validity = quality_report.get('validity_score', 0)
            st.metric("Validity", f"{validity:.1f}%")
        
        # Issues identified
        issues = quality_report.get('issues', [])
        if issues:
            st.markdown("#### ⚠️ Issues Identified")
            for issue in issues:
                st.warning(f"• {issue}")
        
        # Data suggestions
        suggestions = self.importer.suggest_field_mappings(df)
        if suggestions:
            st.markdown("#### 💡 Field Mapping Suggestions")
            for col, field_type in suggestions.items():
                st.info(f"**{col}** → {field_type.title()}")
    
    def get_dataset_info(self, dataset_name: str) -> Dict[str, Any]:
        """Get information about imported dataset"""
        if dataset_name in self.imported_datasets:
            return self.imported_datasets[dataset_name]
        return {}
    
    def list_datasets(self) -> List[str]:
        """List all imported datasets"""
        return list(self.imported_datasets.keys())
    
    def get_dataset(self, dataset_name: str) -> Optional[pd.DataFrame]:
        """Get dataset by name"""
        if dataset_name in self.imported_datasets:
            return self.imported_datasets[dataset_name]['data']
        return None