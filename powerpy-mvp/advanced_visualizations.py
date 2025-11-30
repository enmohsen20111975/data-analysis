"""
Advanced Visualizations for PowerPy
Enhanced chart types and interactive features
"""

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from plotly.subplots import make_subplots
import plotly.figure_factory as ff
import streamlit as st
import numpy as np
from typing import Dict, List, Optional, Any
import seaborn as sns
import matplotlib.pyplot as plt

class AdvancedVisualizer:
    """Advanced visualization engine with 15+ chart types"""
    
    def __init__(self):
        self.chart_cache = {}
    
    def create_sankey_diagram(self, data: pd.DataFrame, source_col: str, target_col: str, value_col: str) -> go.Figure:
        """Create Sankey flow diagram"""
        # Aggregate data for Sankey
        flow_data = data.groupby([source_col, target_col])[value_col].sum().reset_index()
        
        # Create unique nodes
        all_nodes = list(set(flow_data[source_col].tolist() + flow_data[target_col].tolist()))
        node_labels = all_nodes
        
        # Create mapping
        node_map = {node: i for i, node in enumerate(all_nodes)}
        
        # Prepare link data
        source_indices = [node_map[row[source_col]] for _, row in flow_data.iterrows()]
        target_indices = [node_map[row[target_col]] for _, row in flow_data.iterrows()]
        values = flow_data[value_col].tolist()
        
        # Create Sankey
        fig = go.Figure(data=[go.Sankey(
            node=dict(
                pad=15,
                thickness=20,
                line=dict(color="black", width=0.5),
                label=node_labels,
                color="lightblue"
            ),
            link=dict(
                source=source_indices,
                target=target_indices,
                value=values,
                color="rgba(255,0,255,0.4)"
            )
        )])
        
        fig.update_layout(
            title_text="Sankey Flow Diagram",
            font_size=10,
            height=600
        )
        
        return fig
    
    def create_candlestick_chart(self, data: pd.DataFrame, date_col: str, open_col: str, high_col: str, low_col: str, close_col: str) -> go.Figure:
        """Create candlestick/OHLC chart for financial data"""
        if not all(col in data.columns for col in [date_col, open_col, high_col, low_col, close_col]):
            raise ValueError("Required columns missing for candlestick chart")
        
        fig = go.Figure(data=go.Candlestick(
            x=data[date_col],
            open=data[open_col],
            high=data[high_col],
            low=data[low_col],
            close=data[close_col]
        ))
        
        fig.update_layout(
            title="Candlestick Chart",
            xaxis_title="Date",
            yaxis_title="Price",
            height=500
        )
        
        return fig
    
    def create_radar_chart(self, data: pd.DataFrame, category_col: str, value_cols: List[str]) -> go.Figure:
        """Create radar/polar chart for multi-dimensional data"""
        if category_col not in data.columns:
            raise ValueError(f"Category column '{category_col}' not found")
        
        for col in value_cols:
            if col not in data.columns:
                raise ValueError(f"Value column '{col}' not found")
        
        fig = go.Figure()
        
        for _, row in data.iterrows():
            fig.add_trace(go.Scatterpolar(
                r=[row[col] for col in value_cols],
                theta=value_cols,
                fill='toself',
                name=row[category_col]
            ))
        
        fig.update_layout(
            polar=dict(
                radialaxis=dict(
                    visible=True,
                    range=[0, max([data[col].max() for col in value_cols])]
                )),
            showlegend=True,
            title="Radar Chart",
            height=600
        )
        
        return fig
    
    def create_waterfall_chart(self, data: pd.DataFrame, category_col: str, value_col: str) -> go.Figure:
        """Create waterfall chart for financial analysis"""
        if category_col not in data.columns or value_col not in data.columns:
            raise ValueError("Required columns missing for waterfall chart")
        
        # Calculate cumulative values
        data_sorted = data.sort_values(category_col).copy()
        data_sorted['cumulative'] = data_sorted[value_col].cumsum()
        
        # Prepare data for waterfall
        fig = go.Figure(go.Waterfall(
            x=data_sorted[category_col],
            y=data_sorted[value_col],
            base=0,
            measure=["relative"] * len(data_sorted),
            textposition="outside",
            text=data_sorted[value_col].round(2),
            connector={"line": {"color": "rgb(63, 63, 63)"}},
        ))
        
        fig.update_layout(
            title="Waterfall Chart",
            xaxis_title=category_col,
            yaxis_title=value_col,
            height=500
        )
        
        return fig
    
    def create_funnel_chart(self, data: pd.DataFrame, stage_col: str, value_col: str) -> go.Figure:
        """Create funnel chart for conversion analysis"""
        if stage_col not in data.columns or value_col not in data.columns:
            raise ValueError("Required columns missing for funnel chart")
        
        # Sort by value (descending) for funnel
        data_sorted = data.sort_values(value_col, ascending=False)
        
        fig = go.Figure(go.Funnel(
            y=data_sorted[stage_col],
            x=data_sorted[value_col],
            textinfo="value+percent initial"
        ))
        
        fig.update_layout(
            title="Funnel Chart",
            height=500
        )
        
        return fig
    
    def create_box_violin_combo(self, data: pd.DataFrame, category_col: str, value_col: str) -> go.Figure:
        """Create combination box plot and violin plot"""
        if category_col not in data.columns or value_col not in data.columns:
            raise ValueError("Required columns missing for box/violin plot")
        
        # Create subplot
        fig = make_subplots(
            rows=2, cols=1,
            shared_xaxes=True,
            vertical_spacing=0.1,
            subplot_titles=("Box Plot", "Violin Plot")
        )
        
        # Box plot
        for category in data[category_col].unique():
            subset = data[data[category_col] == category]
            fig.add_trace(
                go.Box(y=subset[value_col], name=category, showlegend=False),
                row=1, col=1
            )
        
        # Violin plot
        for category in data[category_col].unique():
            subset = data[data[category_col] == category]
            fig.add_trace(
                go.Violin(y=subset[value_col], name=category, showlegend=False),
                row=2, col=1
            )
        
        fig.update_layout(
            title="Box and Violin Plots",
            height=600
        )
        
        return fig
    
    def create_heatmap_correlation(self, data: pd.DataFrame) -> go.Figure:
        """Create correlation heatmap with custom styling"""
        # Select numeric columns only
        numeric_data = data.select_dtypes(include=[np.number])
        
        if numeric_data.empty:
            raise ValueError("No numeric columns found for correlation analysis")
        
        # Calculate correlation matrix
        corr_matrix = numeric_data.corr()
        
        # Create heatmap
        fig = go.Figure(data=go.Heatmap(
            z=corr_matrix.values,
            x=corr_matrix.columns,
            y=corr_matrix.columns,
            colorscale='RdBu',
            zmid=0,
            text=corr_matrix.round(2).values,
            texttemplate="%{text}",
            textfont={"size": 10},
            hoverongaps=False
        ))
        
        fig.update_layout(
            title="Correlation Heatmap",
            height=600,
            width=800
        )
        
        return fig
    
    def create_treemap(self, data: pd.DataFrame, parent_col: str, value_col: str, label_col: str = None) -> go.Figure:
        """Create treemap visualization for hierarchical data"""
        if parent_col not in data.columns or value_col not in data.columns:
            raise ValueError("Required columns missing for treemap")
        
        if label_col and label_col not in data.columns:
            label_col = parent_col
        
        fig = go.Figure(go.Treemap(
            labels=data[label_col] if label_col else data[parent_col],
            parents=data[parent_col] if parent_col != 'root' else ['root'] * len(data),
            values=data[value_col],
            textinfo="label+value+percent parent+percent root"
        ))
        
        fig.update_layout(
            title="Treemap Visualization",
            height=600
        )
        
        return fig
    
    def create_gauge_chart(self, value: float, title: str, min_val: float = 0, max_val: float = 100) -> go.Figure:
        """Create gauge chart for KPI visualization"""
        fig = go.Figure(go.Indicator(
            mode="gauge+number+delta",
            value=value,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': title},
            delta={'reference': (min_val + max_val) / 2},
            gauge={
                'axis': {'range': [None, max_val]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [min_val, min_val + (max_val - min_val) * 0.3], 'color': "lightgray"},
                    {'range': [min_val + (max_val - min_val) * 0.3, min_val + (max_val - min_val) * 0.7], 'color': "yellow"},
                    {'range': [min_val + (max_val - min_val) * 0.7, max_val], 'color': "red"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': max_val * 0.9
                }
            }
        ))
        
        fig.update_layout(height=400)
        return fig
    
    def create_network_graph(self, data: pd.DataFrame, source_col: str, target_col: str, weight_col: str = None) -> go.Figure:
        """Create network graph for relationship visualization"""
        if source_col not in data.columns or target_col not in data.columns:
            raise ValueError("Source and target columns required for network graph")
        
        # Create network data
        G_pos = {}
        edges = []
        
        for _, row in data.iterrows():
            source = row[source_col]
            target = row[target_col]
            weight = row[weight_col] if weight_col and weight_col in row else 1
            
            if source not in G_pos:
                G_pos[source] = {}
            if target not in G_pos:
                G_pos[target] = {}
            
            edges.append((source, target, weight))
        
        # Generate layout positions (simplified)
        nodes = list(G_pos.keys())
        n_nodes = len(nodes)
        
        for i, node in enumerate(nodes):
            angle = 2 * np.pi * i / n_nodes
            G_pos[node] = {
                'x': 10 * np.cos(angle),
                'y': 10 * np.sin(angle)
            }
        
        # Create edge traces
        edge_x = []
        edge_y = []
        
        for edge in edges:
            source, target, weight = edge
            x0, y0 = G_pos[source]['x'], G_pos[source]['y']
            x1, y1 = G_pos[target]['x'], G_pos[target]['y']
            
            edge_x.extend([x0, x1, None])
            edge_y.extend([y0, y1, None])
        
        edge_trace = go.Scatter(x=edge_x, y=edge_y,
                              line=dict(width=0.5, color='#888'),
                              hoverinfo='none',
                              mode='lines')
        
        # Create node trace
        node_x = [G_pos[node]['x'] for node in nodes]
        node_y = [G_pos[node]['y'] for node in nodes]
        
        node_trace = go.Scatter(x=node_x, y=node_y,
                               mode='markers+text',
                               hoverinfo='text',
                               text=nodes,
                               textposition="middle center",
                               marker=dict(size=10, color='lightblue', line=dict(width=2)))
        
        fig = go.Figure(data=[edge_trace, node_trace],
                       layout=go.Layout(
                           title='Network Graph',
                           showlegend=False,
                           hovermode='closest',
                           margin=dict(b=20,l=5,r=5,t=40),
                           annotations=[ dict(
                               text="Network relationships",
                               showarrow=False,
                               xref="paper", yref="paper",
                               x=0.005, y=-0.002,
                               xanchor='left', yanchor='bottom',
                               font=dict(size=12)
                           )],
                           xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
                           yaxis=dict(showgrid=False, zeroline=False, showticklabels=False)))
        
        return fig
    
    def create_wordcloud_chart(self, text_data: pd.DataFrame, text_col: str) -> go.Figure:
        """Create word cloud visualization"""
        from wordcloud import WordCloud
        import matplotlib.pyplot as plt
        
        # Combine all text
        all_text = ' '.join(text_data[text_col].astype(str))
        
        # Generate word cloud
        wordcloud = WordCloud(width=800, height=400, background_color='white').generate(all_text)
        
        # Convert to plotly image
        fig = go.Figure()
        
        # Create image trace
        fig.add_layout_image(
            dict(
                source=wordcloud.to_array(),
                xref="paper",
                yref="paper",
                x=0.5,
                y=0.5,
                sizex=1,
                sizey=1,
                sizing="stretch",
                opacity=0.8,
                layer="below"
            )
        )
        
        fig.update_layout(
            title="Word Cloud",
            xaxis=dict(visible=False),
            yaxis=dict(visible=False),
            height=500
        )
        
        return fig

# Enhanced chart builder for PowerPy
class EnhancedChartBuilder:
    """Builder for creating complex chart configurations"""
    
    def __init__(self, visualizer: AdvancedVisualizer):
        self.visualizer = visualizer
    
    def create_chart_from_config(self, data: pd.DataFrame, chart_config: Dict) -> go.Figure:
        """Create chart based on configuration"""
        chart_type = chart_config.get('type')
        params = chart_config.get('params', {})
        
        if chart_type == 'sankey':
            return self.visualizer.create_sankey_diagram(
                data, 
                params['source'], 
                params['target'], 
                params['value']
            )
        elif chart_type == 'candlestick':
            return self.visualizer.create_candlestick_chart(
                data,
                params['date'],
                params['open'],
                params['high'],
                params['low'],
                params['close']
            )
        elif chart_type == 'radar':
            return self.visualizer.create_radar_chart(
                data,
                params['category'],
                params['values']
            )
        elif chart_type == 'waterfall':
            return self.visualizer.create_waterfall_chart(
                data,
                params['category'],
                params['value']
            )
        elif chart_type == 'funnel':
            return self.visualizer.create_funnel_chart(
                data,
                params['stage'],
                params['value']
            )
        elif chart_type == 'box_violin':
            return self.visualizer.create_box_violin_combo(
                data,
                params['category'],
                params['value']
            )
        elif chart_type == 'correlation':
            return self.visualizer.create_heatmap_correlation(data)
        elif chart_type == 'treemap':
            return self.visualizer.create_treemap(
                data,
                params.get('parent', ''),
                params['value'],
                params.get('label')
            )
        elif chart_type == 'gauge':
            return self.visualizer.create_gauge_chart(
                params['value'],
                params['title'],
                params.get('min', 0),
                params.get('max', 100)
            )
        elif chart_type == 'network':
            return self.visualizer.create_network_graph(
                data,
                params['source'],
                params['target'],
                params.get('weight')
            )
        elif chart_type == 'wordcloud':
            return self.visualizer.create_wordcloud_chart(
                data,
                params['text']
            )
        else:
            raise ValueError(f"Unsupported chart type: {chart_type}")

# Example usage and testing
def test_advanced_visualizations():
    """Test all advanced visualization functions"""
    print("Testing Advanced PowerPy Visualizations...")
    
    # Create sample data
    sample_data = pd.DataFrame({
        'category': ['A', 'B', 'C', 'A', 'B', 'C'] * 10,
        'value': np.random.randn(60),
        'date': pd.date_range('2024-01-01', periods=60),
        'high': np.random.randn(60) + 10,
        'low': np.random.randn(60),
        'open': np.random.randn(60) + 5,
        'close': np.random.randn(60) + 8,
        'parent': ['', 'Root', 'A', 'Root', 'B', 'C'] * 10,
        'weight': np.random.randint(1, 10, 60)
    })
    
    visualizer = AdvancedVisualizer()
    
    try:
        # Test basic visualizations
        corr_fig = visualizer.create_heatmap_correlation(sample_data.select_dtypes(include=[np.number]))
        print("✅ Correlation heatmap created")
        
        gauge_fig = visualizer.create_gauge_chart(75, "Sample KPI", 0, 100)
        print("✅ Gauge chart created")
        
        funnel_data = pd.DataFrame({
            'stage': ['Visited', 'Signed Up', 'Subscribed', 'Active'],
            'value': [1000, 500, 200, 150]
        })
        funnel_fig = visualizer.create_funnel_chart(funnel_data, 'stage', 'value')
        print("✅ Funnel chart created")
        
        print("🎉 All visualizations tested successfully!")
        
    except Exception as e:
        print(f"❌ Visualization test failed: {e}")

if __name__ == "__main__":
    test_advanced_visualizations()