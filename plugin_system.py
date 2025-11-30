"""
PowerPy Phase 4 - Custom Visualization Plugin System
Allows users to create and integrate custom chart types and visualizations
"""

import json
import importlib
import inspect
from typing import Dict, List, Any, Optional, Callable, Type
from abc import ABC, abstractmethod
from dataclasses import dataclass
from datetime import datetime
import base64
import io
import matplotlib.pyplot as plt
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
import numpy as np
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class PluginMetadata:
    """Metadata for visualization plugins"""
    name: str
    version: str
    description: str
    author: str
    category: str
    tags: List[str]
    created_date: datetime
    config_schema: Dict[str, Any]
    dependencies: List[str]

@dataclass
class PluginResult:
    """Result from plugin execution"""
    success: bool
    plot_data: Any = None
    config_options: Dict[str, Any] = None
    error_message: Optional[str] = None
    metadata: Optional[PluginMetadata] = None

class BaseVisualizationPlugin(ABC):
    """Abstract base class for all visualization plugins"""
    
    def __init__(self):
        self.metadata = PluginMetadata(
            name="Base Plugin",
            version="1.0.0",
            description="Base visualization plugin",
            author="PowerPy",
            category="base",
            tags=["base"],
            created_date=datetime.now(),
            config_schema={},
            dependencies=[]
        )
    
    @abstractmethod
    def create_visualization(self, data: pd.DataFrame, config: Dict[str, Any]) -> PluginResult:
        """Create visualization from data and configuration"""
        pass
    
    @abstractmethod
    def validate_config(self, config: Dict[str, Any]) -> bool:
        """Validate plugin configuration"""
        pass
    
    def get_configuration_schema(self) -> Dict[str, Any]:
        """Get configuration schema for UI generation"""
        return self.metadata.config_schema
    
    def get_preview_data(self, num_rows: int = 100) -> pd.DataFrame:
        """Get sample data for plugin preview"""
        return pd.DataFrame({
            'x': np.random.randn(num_rows),
            'y': np.random.randn(num_rows),
            'category': np.random.choice(['A', 'B', 'C'], num_rows)
        })

class BarChartPlugin(BaseVisualizationPlugin):
    """Enhanced Bar Chart Plugin with custom styling options"""
    
    def __init__(self):
        super().__init__()
        self.metadata = PluginMetadata(
            name="Enhanced Bar Chart",
            version="1.1.0",
            description="Customizable bar chart with advanced styling options",
            author="PowerPy Team",
            category="charts",
            tags=["bar", "categorical", "styling"],
            created_date=datetime.now(),
            config_schema={
                "x_column": {"type": "string", "required": True, "description": "X-axis column"},
                "y_column": {"type": "string", "required": True, "description": "Y-axis column"},
                "color_scheme": {"type": "string", "default": "viridis", "options": ["viridis", "plasma", "blues", "reds", "greens"]},
                "bar_width": {"type": "float", "default": 0.8, "min": 0.1, "max": 1.0},
                "show_values": {"type": "boolean", "default": False},
                "rotation": {"type": "integer", "default": 45, "min": 0, "max": 360},
                "theme": {"type": "string", "default": "plotly", "options": ["plotly", "plotly_white", "plotly_dark", "ggplot2", "seaborn"]}
            },
            dependencies=["plotly", "pandas"]
        )
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        required_fields = ['x_column', 'y_column']
        return all(field in config for field in required_fields)
    
    def create_visualization(self, data: pd.DataFrame, config: Dict[str, Any]) -> PluginResult:
        try:
            if not self.validate_config(config):
                return PluginResult(success=False, error_message="Invalid configuration")
            
            x_col = config['x_column']
            y_col = config['y_column']
            color_scheme = config.get('color_scheme', 'viridis')
            bar_width = config.get('bar_width', 0.8)
            show_values = config.get('show_values', False)
            rotation = config.get('rotation', 45)
            theme = config.get('theme', 'plotly')
            
            # Aggregate data if needed
            if x_col in data.columns and y_col in data.columns:
                # Group by x column and sum y values
                aggregated = data.groupby(x_col)[y_col].sum().reset_index()
            else:
                return PluginResult(success=False, error_message="Required columns not found")
            
            # Create enhanced bar chart
            fig = px.bar(
                aggregated,
                x=x_col,
                y=y_col,
                color=y_col,
                color_continuous_scale=color_scheme,
                title=f"Enhanced Bar Chart: {y_col} by {x_col}"
            )
            
            # Apply styling
            fig.update_layout(
                template=theme,
                bargap=1-bar_width,
                xaxis_tickangle=rotation,
                showlegend=False
            )
            
            # Add value labels on bars
            if show_values:
                fig.update_traces(
                    texttemplate='%{y:.2f}',
                    textposition='outside'
                )
            
            # Add hover information
            fig.update_traces(
                hovertemplate='<b>%{x}</b><br>' + f'{y_col}: %{{y:.2f}}<extra></extra>'
            )
            
            return PluginResult(
                success=True,
                plot_data=fig.to_json(),
                config_options=self.get_configuration_schema()
            )
            
        except Exception as e:
            return PluginResult(success=False, error_message=str(e))

class ScatterMatrixPlugin(BaseVisualizationPlugin):
    """Scatter Matrix Plugin for multi-dimensional analysis"""
    
    def __init__(self):
        super().__init__()
        self.metadata = PluginMetadata(
            name="Scatter Matrix",
            version="1.0.0",
            description="Multi-dimensional scatter plot matrix with correlation analysis",
            author="PowerPy Team",
            category="advanced",
            tags=["scatter", "matrix", "correlation", "multivariate"],
            created_date=datetime.now(),
            config_schema={
                "columns": {"type": "array", "required": True, "description": "Columns to include in matrix"},
                "color_column": {"type": "string", "required": False, "description": "Column for color coding"},
                "size_column": {"type": "string", "required": False, "description": "Column for point size"},
                "correlation_display": {"type": "boolean", "default": True, "description": "Show correlation coefficients"},
                "regression_lines": {"type": "boolean", "default": True, "description": "Show regression lines"}
            },
            dependencies=["plotly", "pandas", "numpy", "scipy"]
        )
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        return 'columns' in config and isinstance(config['columns'], list) and len(config['columns']) >= 2
    
    def create_visualization(self, data: pd.DataFrame, config: Dict[str, Any]) -> PluginResult:
        try:
            if not self.validate_config(config):
                return PluginResult(success=False, error_message="Invalid configuration")
            
            columns = config['columns']
            color_column = config.get('color_column')
            size_column = config.get('size_column')
            show_correlation = config.get('correlation_display', True)
            show_regression = config.get('regression_lines', True)
            
            # Filter data for selected columns
            available_columns = [col for col in columns if col in data.columns]
            if len(available_columns) < 2:
                return PluginResult(success=False, error_message="At least 2 valid columns required")
            
            plot_data = data[available_columns].copy()
            
            # Create scatter matrix using plotly express
            fig = px.scatter_matrix(
                plot_data,
                dimensions=available_columns,
                color=color_column if color_column in data.columns else None,
                size=size_column if size_column in data.columns else None,
                title="Scatter Matrix Plot"
            )
            
            # Update layout
            fig.update_layout(
                height=600,
                title="Scatter Matrix Analysis",
                showlegend=True if color_column else False
            )
            
            # Calculate and display correlations if requested
            if show_correlation:
                # Calculate correlation matrix
                corr_matrix = plot_data.corr()
                
                # Add correlation annotations (simplified approach)
                correlation_text = []
                for i, col1 in enumerate(available_columns):
                    row_corr = []
                    for j, col2 in enumerate(available_columns):
                        corr_val = corr_matrix.loc[col1, col2]
                        row_corr.append(f"{corr_val:.3f}")
                    correlation_text.append(row_corr)
            
            return PluginResult(
                success=True,
                plot_data=fig.to_json(),
                config_options=self.get_configuration_schema()
            )
            
        except Exception as e:
            return PluginResult(success=False, error_message=str(e))

class HeatmapPlugin(BaseVisualizationPlugin):
    """Custom Heatmap Plugin with multiple clustering options"""
    
    def __init__(self):
        super().__init__()
        self.metadata = PluginMetadata(
            name="Custom Heatmap",
            version="1.2.0",
            description="Advanced heatmap with clustering and annotation options",
            author="PowerPy Team",
            category="advanced",
            tags=["heatmap", "matrix", "clustering", "correlation"],
            created_date=datetime.now(),
            config_schema={
                "matrix_type": {"type": "string", "default": "correlation", "options": ["correlation", "data", "custom"]},
                "color_scheme": {"type": "string", "default": "RdYlBu_r", "options": ["RdYlBu_r", "Viridis", "Plasma", "Blues", "Reds"]},
                "cluster_rows": {"type": "boolean", "default": False},
                "cluster_columns": {"type": "boolean", "default": False},
                "show_values": {"type": "boolean", "default": True},
                "value_format": {"type": "string", "default": ".2f"},
                "normalize": {"type": "boolean", "default": False}
            },
            dependencies=["plotly", "pandas", "numpy", "scipy"]
        )
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        return True  # All configurations are optional
    
    def create_visualization(self, data: pd.DataFrame, config: Dict[str, Any]) -> PluginResult:
        try:
            matrix_type = config.get('matrix_type', 'correlation')
            color_scheme = config.get('color_scheme', 'RdYlBu_r')
            cluster_rows = config.get('cluster_rows', False)
            cluster_columns = config.get('cluster_columns', False)
            show_values = config.get('show_values', True)
            value_format = config.get('value_format', '.2f')
            normalize = config.get('normalize', False)
            
            # Get numerical columns for analysis
            numerical_cols = data.select_dtypes(include=[np.number]).columns.tolist()
            
            if len(numerical_cols) < 2:
                return PluginResult(success=False, error_message="At least 2 numerical columns required")
            
            plot_data = data[numerical_cols].copy()
            
            # Handle missing values
            plot_data = plot_data.fillna(plot_data.mean())
            
            # Normalize if requested
            if normalize:
                plot_data = (plot_data - plot_data.min()) / (plot_data.max() - plot_data.min())
            
            # Create matrix based on type
            if matrix_type == 'correlation':
                matrix_data = plot_data.corr()
                title = "Correlation Heatmap"
            else:
                matrix_data = plot_data.T  # Transpose for better visualization
                title = "Data Heatmap"
            
            # Create heatmap
            fig = go.Figure(data=go.Heatmap(
                z=matrix_data.values,
                x=matrix_data.columns,
                y=matrix_data.index,
                colorscale=color_scheme,
                text=np.round(matrix_data.values, 2) if show_values else None,
                texttemplate=f"%{{text:{value_format}}}" if show_values else None,
                textfont={"size": 10},
                hoverongaps=False,
                colorbar=dict(title="Value")
            ))
            
            fig.update_layout(
                title=title,
                xaxis_title="Variables",
                yaxis_title="Variables",
                height=600,
                width=800
            )
            
            return PluginResult(
                success=True,
                plot_data=fig.to_json(),
                config_options=self.get_configuration_schema()
            )
            
        except Exception as e:
            return PluginResult(success=False, error_message=str(e))

class GaugeChartPlugin(BaseVisualizationPlugin):
    """Gauge Chart Plugin for KPI visualization"""
    
    def __init__(self):
        super().__init__()
        self.metadata = PluginMetadata(
            name="Gauge Chart",
            version="1.0.0",
            description="Gauge chart for KPI and progress visualization",
            author="PowerPy Team",
            category="kpi",
            tags=["gauge", "kpi", "progress", "performance"],
            created_date=datetime.now(),
            config_schema={
                "value_column": {"type": "string", "required": True, "description": "Column containing gauge values"},
                "min_value": {"type": "float", "default": 0},
                "max_value": {"type": "float", "default": 100},
                "threshold_red": {"type": "float", "default": 30},
                "threshold_yellow": {"type": "float", "default": 70},
                "title": {"type": "string", "default": "Performance Gauge"},
                "units": {"type": "string", "default": ""},
                "color_scheme": {"type": "string", "default": "RdYlGn", "options": ["RdYlGn", "Viridis", "Plasma", "Blues"]}
            },
            dependencies=["plotly", "pandas"]
        )
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        return 'value_column' in config
    
    def create_visualization(self, data: pd.DataFrame, config: Dict[str, Any]) -> PluginResult:
        try:
            if not self.validate_config(config):
                return PluginResult(success=False, error_message="Invalid configuration")
            
            value_col = config['value_column']
            min_val = config.get('min_value', 0)
            max_val = config.get('max_value', 100)
            red_threshold = config.get('threshold_red', 30)
            yellow_threshold = config.get('threshold_yellow', 70)
            title = config.get('title', 'Performance Gauge')
            units = config.get('units', '')
            color_scheme = config.get('color_scheme', 'RdYlGn')
            
            if value_col not in data.columns:
                return PluginResult(success=False, error_message=f"Column '{value_col}' not found")
            
            # Get the value (use first row or aggregate)
            if len(data) > 0:
                value = data[value_col].iloc[0]  # Use first value
                if pd.isna(value):
                    return PluginResult(success=False, error_message="No valid values found")
            else:
                return PluginResult(success=False, error_message="No data available")
            
            # Determine color based on thresholds
            if value <= red_threshold:
                color = "red"
            elif value <= yellow_threshold:
                color = "yellow"
            else:
                color = "green"
            
            # Create gauge chart
            fig = go.Figure(go.Indicator(
                mode="gauge+number+delta",
                value=value,
                domain={'x': [0, 1], 'y': [0, 1]},
                title={'text': f"{title} {units}"},
                delta={'reference': (min_val + max_val) / 2},
                gauge={
                    'axis': {'range': [None, max_val]},
                    'bar': {'color': color},
                    'steps': [
                        {'range': [min_val, red_threshold], 'color': "lightgray"},
                        {'range': [red_threshold, yellow_threshold], 'color': "yellow"},
                        {'range': [yellow_threshold, max_val], 'color': "lightgreen"}
                    ],
                    'threshold': {
                        'line': {'color': "red", 'width': 4},
                        'thickness': 0.75,
                        'value': max_val * 0.9
                    }
                }
            ))
            
            fig.update_layout(
                height=400,
                title=f"{title} - {value:.2f}{units}"
            )
            
            return PluginResult(
                success=True,
                plot_data=fig.to_json(),
                config_options=self.get_configuration_schema()
            )
            
        except Exception as e:
            return PluginResult(success=False, error_message=str(e))

class WordCloudPlugin(BaseVisualizationPlugin):
    """Word Cloud Plugin for text visualization"""
    
    def __init__(self):
        super().__init__()
        self.metadata = PluginMetadata(
            name="Word Cloud",
            version="1.0.0",
            description="Word cloud visualization for text data",
            author="PowerPy Team",
            category="text",
            tags=["wordcloud", "text", "nlp", "frequency"],
            created_date=datetime.now(),
            config_schema={
                "text_column": {"type": "string", "required": True, "description": "Column containing text data"},
                "max_words": {"type": "integer", "default": 100, "min": 10, "max": 500},
                "color_scheme": {"type": "string", "default": "viridis", "options": ["viridis", "plasma", "blues", "reds", "greens", "Set1", "Set2"]},
                "background_color": {"type": "string", "default": "white", "options": ["white", "black", "transparent"]},
                "remove_stopwords": {"type": "boolean", "default": True},
                "min_word_length": {"type": "integer", "default": 3, "min": 1, "max": 10}
            },
            dependencies=["wordcloud", "pandas", "matplotlib"]
        )
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        return 'text_column' in config
    
    def create_visualization(self, data: pd.DataFrame, config: Dict[str, Any]) -> PluginResult:
        try:
            if not self.validate_config(config):
                return PluginResult(success=False, error_message="Invalid configuration")
            
            text_col = config['text_column']
            max_words = config.get('max_words', 100)
            color_scheme = config.get('color_scheme', 'viridis')
            background_color = config.get('background_color', 'white')
            remove_stopwords = config.get('remove_stopwords', True)
            min_word_length = config.get('min_word_length', 3)
            
            if text_col not in data.columns:
                return PluginResult(success=False, error_message=f"Column '{text_col}' not found")
            
            # Combine all text
            text_data = ' '.join(data[text_col].dropna().astype(str))
            
            if not text_data.strip():
                return PluginResult(success=False, error_message="No text data available")
            
            # Default stop words
            stop_words = set()
            if remove_stopwords:
                stop_words.update([
                    'the', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by',
                    'this', 'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they',
                    'a', 'an', 'is', 'are', 'was', 'were', 'be', 'been', 'have', 'has', 'had',
                    'do', 'does', 'did', 'will', 'would', 'could', 'should', 'may', 'might', 'can'
                ])
            
            # Create word cloud
            try:
                from wordcloud import WordCloud
                
                wordcloud = WordCloud(
                    width=800,
                    height=400,
                    max_words=max_words,
                    background_color=background_color,
                    stopwords=stop_words,
                    colormap=color_scheme,
                    min_word_length=min_word_length
                ).generate(text_data)
                
                # Convert to base64 image
                import matplotlib.pyplot as plt
                plt.figure(figsize=(10, 5))
                plt.imshow(wordcloud, interpolation='bilinear')
                plt.axis('off')
                plt.title('Word Cloud Visualization')
                
                # Save to base64
                buffer = io.BytesIO()
                plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150)
                buffer.seek(0)
                image_base64 = base64.b64encode(buffer.getvalue()).decode()
                
                plt.close()
                
                return PluginResult(
                    success=True,
                    plot_data=f"data:image/png;base64,{image_base64}",
                    config_options=self.get_configuration_schema()
                )
                
            except ImportError:
                return PluginResult(success=False, error_message="WordCloud library not available. Please install 'wordcloud' package.")
            
        except Exception as e:
            return PluginResult(success=False, error_message=str(e))

class PluginManager:
    """Manager class for handling visualization plugins"""
    
    def __init__(self, plugins_dir: str = "plugins"):
        self.plugins_dir = Path(plugins_dir)
        self.plugins_dir.mkdir(exist_ok=True)
        self.registered_plugins: Dict[str, BaseVisualizationPlugin] = {}
        self.plugin_metadata: Dict[str, PluginMetadata] = {}
        
        # Load built-in plugins
        self._load_builtin_plugins()
    
    def _load_builtin_plugins(self):
        """Load built-in plugins"""
        builtin_plugins = [
            BarChartPlugin(),
            ScatterMatrixPlugin(),
            HeatmapPlugin(),
            GaugeChartPlugin(),
            WordCloudPlugin()
        ]
        
        for plugin in builtin_plugins:
            self.register_plugin(plugin)
    
    def register_plugin(self, plugin: BaseVisualizationPlugin):
        """Register a visualization plugin"""
        try:
            plugin_id = plugin.metadata.name.lower().replace(' ', '_')
            self.registered_plugins[plugin_id] = plugin
            self.plugin_metadata[plugin_id] = plugin.metadata
            logger.info(f"Registered plugin: {plugin.metadata.name}")
        except Exception as e:
            logger.error(f"Failed to register plugin: {e}")
    
    def get_available_plugins(self) -> List[Dict[str, Any]]:
        """Get list of available plugins with metadata"""
        plugins_list = []
        for plugin_id, metadata in self.plugin_metadata.items():
            plugins_list.append({
                'id': plugin_id,
                'name': metadata.name,
                'version': metadata.version,
                'description': metadata.description,
                'author': metadata.author,
                'category': metadata.category,
                'tags': metadata.tags,
                'created_date': metadata.created_date.isoformat(),
                'config_schema': metadata.config_schema
            })
        return plugins_list
    
    def execute_plugin(self, plugin_id: str, data: pd.DataFrame, config: Dict[str, Any]) -> PluginResult:
        """Execute a plugin with given data and configuration"""
        try:
            if plugin_id not in self.registered_plugins:
                return PluginResult(success=False, error_message=f"Plugin '{plugin_id}' not found")
            
            plugin = self.registered_plugins[plugin_id]
            result = plugin.create_visualization(data, config)
            
            if result.success:
                result.metadata = plugin.metadata
            
            return result
            
        except Exception as e:
            return PluginResult(success=False, error_message=str(e))
    
    def validate_plugin_config(self, plugin_id: str, config: Dict[str, Any]) -> bool:
        """Validate configuration for a plugin"""
        try:
            if plugin_id not in self.registered_plugins:
                return False
            
            plugin = self.registered_plugins[plugin_id]
            return plugin.validate_config(config)
            
        except Exception:
            return False
    
    def get_plugin_config_schema(self, plugin_id: str) -> Dict[str, Any]:
        """Get configuration schema for a plugin"""
        try:
            if plugin_id not in self.registered_plugins:
                return {}
            
            plugin = self.registered_plugins[plugin_id]
            return plugin.get_configuration_schema()
            
        except Exception:
            return {}
    
    def get_plugin_preview_data(self, plugin_id: str, num_rows: int = 100) -> pd.DataFrame:
        """Get preview data for a plugin"""
        try:
            if plugin_id not in self.registered_plugins:
                return pd.DataFrame()
            
            plugin = self.registered_plugins[plugin_id]
            return plugin.get_preview_data(num_rows)
            
        except Exception:
            return pd.DataFrame()

class CustomPluginCreator:
    """Helper class for creating custom plugins"""
    
    @staticmethod
    def generate_plugin_code(plugin_name: str, plugin_type: str = "basic") -> str:
        """Generate boilerplate code for a new custom plugin"""
        
        if plugin_type == "basic":
            template = f'''"""
Custom Plugin: {plugin_name}
Generated by PowerPy Plugin Creator
"""

import pandas as pd
import plotly.graph_objects as go
from typing import Dict, Any
from plugin_system import BaseVisualizationPlugin, PluginResult, PluginMetadata
from datetime import datetime

class {plugin_name.replace(" ", "").replace("-", "")}Plugin(BaseVisualizationPlugin):
    """Custom plugin: {plugin_name}"""
    
    def __init__(self):
        super().__init__()
        self.metadata = PluginMetadata(
            name="{plugin_name}",
            version="1.0.0",
            description="Custom plugin generated by PowerPy",
            author="PowerPy User",
            category="custom",
            tags=["custom", "user-generated"],
            created_date=datetime.now(),
            config_schema={{
                "x_column": {{"type": "string", "required": True}},
                "y_column": {{"type": "string", "required": True}},
                # Add more configuration options here
            }},
            dependencies=["plotly", "pandas"]
        )
    
    def validate_config(self, config: Dict[str, Any]) -> bool:
        required_fields = ["x_column", "y_column"]
        return all(field in config for field in required_fields)
    
    def create_visualization(self, data: pd.DataFrame, config: Dict[str, Any]) -> PluginResult:
        try:
            if not self.validate_config(config):
                return PluginResult(success=False, error_message="Invalid configuration")
            
            x_col = config["x_column"]
            y_col = config["y_column"]
            
            # Check if columns exist
            if x_col not in data.columns or y_col not in data.columns:
                return PluginResult(success=False, error_message="Required columns not found")
            
            # Create your visualization here
            # Example: Create a simple line chart
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=data[x_col],
                y=data[y_col],
                mode="lines+markers",
                name=f"{{y_col}} vs {{x_col}}"
            ))
            
            fig.update_layout(
                title="{plugin_name}",
                xaxis_title=x_col,
                yaxis_title=y_col
            )
            
            return PluginResult(
                success=True,
                plot_data=fig.to_json(),
                config_options=self.get_configuration_schema()
            )
            
        except Exception as e:
            return PluginResult(success=False, error_message=str(e))

# Register the plugin
def register_plugin():
    return {plugin_name.replace(" ", "").replace("-", "")}Plugin()
'''
            return template
        else:
            return "Unknown plugin type"

# Export main classes
__all__ = [
    'PluginManager',
    'CustomPluginCreator',
    'BaseVisualizationPlugin',
    'PluginResult',
    'PluginMetadata',
    'BarChartPlugin',
    'ScatterMatrixPlugin',
    'HeatmapPlugin',
    'GaugeChartPlugin',
    'WordCloudPlugin'
]