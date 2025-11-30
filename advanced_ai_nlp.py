"""
PowerPy Phase 5: Advanced AI & Natural Language Processing System
Natural language queries, automated insights, and AI-powered analytics
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any, Union
from datetime import datetime, timedelta
import json
import re
import logging
from dataclasses import dataclass, field
from enum import Enum
import asyncio
import openai
import anthropic
from transformers import pipeline, AutoTokenizer, AutoModel
import torch
import spacy
import langchain
from langchain.chains.question_answering import load_qa_chain
from langchain.llms import OpenAI
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain.vectorstores import FAISS
from langchain.embeddings import OpenAIEmbeddings
import sentence_transformers
import nltk
from textblob import TextBlob
import plotly.graph_objects as go
import plotly.express as px

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class InsightType(Enum):
    TREND = "trend"
    ANOMALY = "anomaly"
    CORRELATION = "correlation"
    PATTERN = "pattern"
    DISTRIBUTION = "distribution"
    COMPARISON = "comparison"
    PREDICTION = "prediction"
    RECOMMENDATION = "recommendation"

class QueryComplexity(Enum):
    SIMPLE = "simple"
    MODERATE = "moderate"
    COMPLEX = "complex"
    ADVANCED = "advanced"

@dataclass
class NaturalLanguageQuery:
    """Natural language query structure"""
    original_text: str
    intent: str
    entities: List[str]
    tables: List[str]
    metrics: List[str]
    filters: List[Dict]
    aggregations: List[str]
    complexity: QueryComplexity
    confidence: float
    generated_sql: Optional[str] = None
    execution_time: Optional[float] = None

@dataclass
class AutoInsight:
    """Automated insight structure"""
    insight_id: str
    insight_type: InsightType
    title: str
    description: str
    data_evidence: Dict[str, Any]
    confidence: float
    business_impact: str
    actionable_recommendations: List[str]
    created_at: datetime
    visualization_type: str
    related_metrics: List[str]

class AdvancedAIEngine:
    """Advanced AI and NLP engine for natural language processing and automated insights"""
    
    def __init__(self, openai_api_key: str = None, anthropic_api_key: str = None):
        self.openai_api_key = openai_api_key
        self.anthropic_api_key = anthropic_api_key
        
        # Initialize NLP models
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        # Initialize transformers for sentiment analysis and classification
        try:
            self.sentiment_analyzer = pipeline("sentiment-analysis")
            self.text_classifier = pipeline("text-classification", model="facebook/bart-large-mnli")
            self.summarizer = pipeline("summarization")
            self.qa_model = pipeline("question-answering")
        except Exception as e:
            logger.warning(f"Transformers models failed to load: {str(e)}")
            self.sentiment_analyzer = None
            self.text_classifier = None
            self.summarizer = None
            self.qa_model = None
        
        # Initialize sentence transformers
        try:
            self.sentence_model = sentence_transformers.SentenceTransformer('all-MiniLM-L6-v2')
        except Exception as e:
            logger.warning(f"Sentence transformers failed to load: {str(e)}")
            self.sentence_model = None
        
        # Initialize NLTK
        try:
            nltk.download('punkt', quiet=True)
            nltk.download('vader_lexicon', quiet=True)
            nltk.download('stopwords', quiet=True)
        except Exception as e:
            logger.warning(f"NLTK downloads failed: {str(e)}")
        
        # Initialize LLM clients
        if openai_api_key:
            self.openai_client = openai.OpenAI(api_key=openai_api_key)
        else:
            self.openai_client = None
        
        if anthropic_api_key:
            self.anthropic_client = anthropic.Anthropic(api_key=anthropic_api_key)
        else:
            self.anthropic_client = None
        
        # Knowledge base for business intelligence concepts
        self.bi_concepts = {
            "metrics": ["sales", "revenue", "profit", "margin", "growth", "retention", "conversion", "churn"],
            "dimensions": ["time", "region", "product", "customer", "channel", "segment"],
            "aggregations": ["sum", "average", "count", "min", "max", "median", "std", "variance"],
            "time_periods": ["day", "week", "month", "quarter", "year", "yesterday", "today", "last week", "last month"],
            "comparisons": ["increase", "decrease", "growth", "decline", "higher", "lower", "vs", "compare"],
            "trends": ["trend", "pattern", "seasonal", "cyclical", "progressive", "consistent"]
        }
        
        logger.info("Advanced AI Engine initialized")
    
    def process_natural_language_query(self, query_text: str, available_tables: List[str] = None) -> NaturalLanguageQuery:
        """Process natural language query and extract intent and entities"""
        try:
            # Clean and preprocess query
            cleaned_query = self._preprocess_query(query_text)
            
            # Extract intent and entities
            intent = self._extract_intent(cleaned_query)
            entities = self._extract_entities(cleaned_query)
            tables = self._identify_tables(entities, available_tables or [])
            metrics = self._extract_metrics(entities)
            filters = self._extract_filters(cleaned_query)
            aggregations = self._extract_aggregations(cleaned_query)
            
            # Determine query complexity
            complexity = self._assess_query_complexity(cleaned_query, len(entities), len(filters))
            
            # Calculate confidence score
            confidence = self._calculate_confidence_score(intent, entities, tables, metrics)
            
            # Generate SQL (basic implementation)
            generated_sql = self._generate_basic_sql(intent, tables, metrics, filters, aggregations)
            
            nl_query = NaturalLanguageQuery(
                original_text=query_text,
                intent=intent,
                entities=entities,
                tables=tables,
                metrics=metrics,
                filters=filters,
                aggregations=aggregations,
                complexity=complexity,
                confidence=confidence,
                generated_sql=generated_sql
            )
            
            logger.info(f"NL Query processed: {intent} with confidence {confidence:.2f}")
            return nl_query
            
        except Exception as e:
            logger.error(f"NL Query processing error: {str(e)}")
            return NaturalLanguageQuery(
                original_text=query_text,
                intent="unknown",
                entities=[],
                tables=available_tables or [],
                metrics=[],
                filters=[],
                aggregations=[],
                complexity=QueryComplexity.SIMPLE,
                confidence=0.0
            )
    
    def _preprocess_query(self, query_text: str) -> str:
        """Preprocess natural language query"""
        # Remove extra whitespace
        cleaned = re.sub(r'\s+', ' ', query_text.strip())
        
        # Handle common abbreviations
        replacements = {
            "yoy": "year over year",
            "mom": "month over month",
            "qoq": "quarter over quarter",
            "roi": "return on investment",
            "kpi": "key performance indicator",
            "avg": "average",
            "tot": "total"
        }
        
        for abbrev, full in replacements.items():
            cleaned = re.sub(r'\b' + abbrev + r'\b', full, cleaned, flags=re.IGNORECASE)
        
        return cleaned
    
    def _extract_intent(self, query_text: str) -> str:
        """Extract query intent using pattern matching and LLM"""
        query_lower = query_text.lower()
        
        # Intent patterns
        intent_patterns = {
            "retrieval": [r"show", r"display", r"find", r"get", r"select"],
            "analysis": [r"analyze", r"compare", r"examine", r"investigate"],
            "aggregation": [r"sum", r"total", r"count", r"average", r"mean"],
            "trend": [r"trend", r"over time", r"history", r"progress"],
            "prediction": [r"predict", r"forecast", r"future", r"next"],
            "comparison": [r"vs", r"compare", r"versus", r"difference"],
            "filtering": [r"where", r"filter", r"containing", r"matching"],
            "top_ranking": [r"top", r"highest", r"lowest", r"best", r"worst"]
        }
        
        # Check patterns
        for intent, patterns in intent_patterns.items():
            if any(re.search(pattern, query_lower) for pattern in patterns):
                return intent
        
        # Use LLM for intent classification if available
        if self.openai_client:
            try:
                response = self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{
                        "role": "system", 
                        "content": "Classify the intent of this business intelligence query into one of: retrieval, analysis, aggregation, trend, prediction, comparison, filtering, top_ranking"
                    }, {
                        "role": "user", 
                        "content": f"Query: {query_text}"
                    }],
                    max_tokens=50
                )
                intent = response.choices[0].message.content.strip().lower()
                return intent
            except Exception as e:
                logger.warning(f"OpenAI intent classification failed: {str(e)}")
        
        return "retrieval"  # Default intent
    
    def _extract_entities(self, query_text: str) -> List[str]:
        """Extract named entities from query"""
        entities = []
        
        if self.nlp:
            doc = self.nlp(query_text)
            # Extract entities
            for ent in doc.ents:
                entities.append(ent.text)
        
        # Extract business intelligence concepts
        query_lower = query_text.lower()
        for category, terms in self.bi_concepts.items():
            for term in terms:
                if term.lower() in query_lower:
                    entities.append(term)
        
        return list(set(entities))  # Remove duplicates
    
    def _identify_tables(self, entities: List[str], available_tables: List[str]) -> List[str]:
        """Identify relevant tables based on entities"""
        relevant_tables = []
        
        # Simple mapping based on keywords
        table_keywords = {
            "sales": ["sales", "orders", "transactions"],
            "customers": ["customers", "clients", "users"],
            "products": ["products", "items", "catalog"],
            "finance": ["revenue", "profit", "financial"],
            "marketing": ["campaigns", "leads", "conversion"]
        }
        
        for table in available_tables:
            table_lower = table.lower()
            for category, keywords in table_keywords.items():
                if any(keyword in table_lower for keyword in keywords):
                    # Check if entities match this category
                    if any(entity.lower() in keywords for entity in entities):
                        relevant_tables.append(table)
                        break
        
        return relevant_tables if relevant_tables else available_tables[:1]  # Default to first table
    
    def _extract_metrics(self, entities: List[str]) -> List[str]:
        """Extract business metrics from entities"""
        metrics = []
        
        for entity in entities:
            entity_lower = entity.lower()
            if any(metric in entity_lower for metric in self.bi_concepts["metrics"]):
                metrics.append(entity)
        
        return metrics
    
    def _extract_filters(self, query_text: str) -> List[Dict]:
        """Extract filter conditions from query"""
        filters = []
        
        # Pattern matching for common filters
        filter_patterns = [
            (r"where\s+(\w+)\s*=\s*['\"]?([^'\"\s]+)['\"]?", "equals"),
            (r"where\s+(\w+)\s*>\s*(\d+)", "greater_than"),
            (r"where\s+(\w+)\s*<\s*(\d+)", "less_than"),
            (r"where\s+(\w+)\s*like\s*['\"]?([^'\"\s]+)['\"]?", "like"),
            (r"between\s+(\w+)\s+and\s+(\w+)", "between")
        ]
        
        for pattern, filter_type in filter_patterns:
            matches = re.findall(pattern, query_text, re.IGNORECASE)
            for match in matches:
                if filter_type == "equals":
                    filters.append({
                        "field": match[0],
                        "operator": "=",
                        "value": match[1],
                        "type": filter_type
                    })
                elif filter_type in ["greater_than", "less_than"]:
                    filters.append({
                        "field": match[0],
                        "operator": ">" if filter_type == "greater_than" else "<",
                        "value": int(match[1]),
                        "type": filter_type
                    })
                elif filter_type == "between":
                    filters.append({
                        "field": "range",
                        "operator": "between",
                        "value": [match[0], match[1]],
                        "type": filter_type
                    })
        
        return filters
    
    def _extract_aggregations(self, query_text: str) -> List[str]:
        """Extract aggregation functions from query"""
        aggregations = []
        query_lower = query_text.lower()
        
        aggregation_map = {
            "sum": ["sum", "total", "aggregate"],
            "avg": ["average", "avg", "mean"],
            "count": ["count", "number of"],
            "max": ["maximum", "max", "highest"],
            "min": ["minimum", "min", "lowest"],
            "median": ["median", "middle"],
            "std": ["standard deviation", "std", "stdev"]
        }
        
        for agg_func, keywords in aggregation_map.items():
            if any(keyword in query_lower for keyword in keywords):
                aggregations.append(agg_func)
        
        return aggregations
    
    def _assess_query_complexity(self, query_text: str, entity_count: int, filter_count: int) -> QueryComplexity:
        """Assess the complexity of the natural language query"""
        complexity_score = 0
        
        # Entity count factor
        if entity_count > 5:
            complexity_score += 2
        elif entity_count > 2:
            complexity_score += 1
        
        # Filter count factor
        complexity_score += min(filter_count, 3)
        
        # Keyword complexity
        complex_keywords = ["analysis", "compare", "correlation", "regression", "forecast", "prediction"]
        query_lower = query_text.lower()
        for keyword in complex_keywords:
            if keyword in query_lower:
                complexity_score += 2
        
        # Join indicators
        join_keywords = ["join", "combine", "merge", "across"]
        for keyword in join_keywords:
            if keyword in query_lower:
                complexity_score += 3
        
        # Determine complexity level
        if complexity_score >= 8:
            return QueryComplexity.ADVANCED
        elif complexity_score >= 5:
            return QueryComplexity.COMPLEX
        elif complexity_score >= 2:
            return QueryComplexity.MODERATE
        else:
            return QueryComplexity.SIMPLE
    
    def _calculate_confidence_score(self, intent: str, entities: List[str], tables: List[str], metrics: List[str]) -> float:
        """Calculate confidence score for the processed query"""
        score = 0.0
        max_score = 100.0
        
        # Intent confidence
        if intent != "unknown":
            score += 25
        
        # Entities confidence
        if entities:
            score += min(len(entities) * 5, 25)
        
        # Tables confidence
        if tables:
            score += 20
        
        # Metrics confidence
        if metrics:
            score += min(len(metrics) * 10, 30)
        
        return min(score, max_score)
    
    def _generate_basic_sql(self, intent: str, tables: List[str], metrics: List[str], filters: List[Dict], aggregations: List[str]) -> str:
        """Generate basic SQL from parsed query (simplified implementation)"""
        if not tables:
            return "-- No tables identified"
        
        main_table = tables[0]
        
        # Build SELECT clause
        select_parts = []
        
        # Add aggregations and metrics
        if aggregations and metrics:
            for agg in aggregations[:2]:  # Limit to first 2 aggregations
                for metric in metrics[:2]:  # Limit to first 2 metrics
                    select_parts.append(f"{agg}({metric}) as {agg}_{metric}")
        elif metrics:
            for metric in metrics[:3]:  # Limit to first 3 metrics
                select_parts.append(metric)
        else:
            select_parts.append("*")
        
        select_clause = "SELECT " + ", ".join(select_parts)
        
        # Build FROM clause
        from_clause = f"FROM {main_table}"
        
        # Build WHERE clause
        where_parts = []
        for filter_condition in filters[:5]:  # Limit to first 5 filters
            if filter_condition["type"] == "equals":
                where_parts.append(f"{filter_condition['field']} = '{filter_condition['value']}'")
            elif filter_condition["type"] in ["greater_than", "less_than"]:
                where_parts.append(f"{filter_condition['field']} {filter_condition['operator']} {filter_condition['value']}")
        
        where_clause = "WHERE " + " AND ".join(where_parts) if where_parts else ""
        
        # Build ORDER BY
        order_clause = "ORDER BY 1 DESC LIMIT 100"  # Default ordering
        
        # Combine SQL
        sql_parts = [select_clause, from_clause]
        if where_clause:
            sql_parts.append(where_clause)
        sql_parts.append(order_clause)
        
        return " ".join(sql_parts)
    
    def generate_automated_insights(self, df: pd.DataFrame, context: Dict = None) -> List[AutoInsight]:
        """Generate automated insights from data using AI"""
        insights = []
        
        try:
            # Time series insights
            if self._has_time_column(df):
                time_insights = self._generate_time_series_insights(df)
                insights.extend(time_insights)
            
            # Correlation insights
            if len(df.columns) > 1:
                correlation_insights = self._generate_correlation_insights(df)
                insights.extend(correlation_insights)
            
            # Distribution insights
            distribution_insights = self._generate_distribution_insights(df)
            insights.extend(distribution_insights)
            
            # Anomaly detection insights
            anomaly_insights = self._generate_anomaly_insights(df)
            insights.extend(anomaly_insights)
            
            # Trend insights
            trend_insights = self._generate_trend_insights(df)
            insights.extend(trend_insights)
            
            # Use LLM to enhance insights
            if self.openai_client:
                insights = self._enhance_insights_with_llm(insights, df, context)
            
            logger.info(f"Generated {len(insights)} automated insights")
            return insights
            
        except Exception as e:
            logger.error(f"Automated insight generation error: {str(e)}")
            return []
    
    def _has_time_column(self, df: pd.DataFrame) -> bool:
        """Check if dataframe has a time/date column"""
        for col in df.columns:
            if any(time_word in col.lower() for time_word in ['date', 'time', 'period', 'timestamp']):
                return True
        return False
    
    def _generate_time_series_insights(self, df: pd.DataFrame) -> List[AutoInsight]:
        """Generate time series insights"""
        insights = []
        
        # Find time column and numeric columns
        time_col = None
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        
        for col in df.columns:
            if any(time_word in col.lower() for time_word in ['date', 'time', 'period', 'timestamp']):
                time_col = col
                break
        
        if not time_col or len(numeric_cols) == 0:
            return insights
        
        try:
            # Convert to datetime if needed
            if df[time_col].dtype == 'object':
                df[time_col] = pd.to_datetime(df[time_col], errors='coerce')
            
            # Sort by time
            df_sorted = df.sort_values(time_col)
            
            for col in numeric_cols[:3]:  # Limit to first 3 numeric columns
                # Calculate trend
                values = df_sorted[col].dropna()
                if len(values) > 1:
                    # Simple linear trend
                    x = np.arange(len(values))
                    slope = np.polyfit(x, values, 1)[0]
                    
                    if abs(slope) > values.std() * 0.1:  # Significant trend
                        trend_direction = "increasing" if slope > 0 else "decreasing"
                        
                        insight = AutoInsight(
                            insight_id=f"time_trend_{col}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                            insight_type=InsightType.TREND,
                            title=f"{col.capitalize()} Trend Analysis",
                            description=f"The {col} shows a {trend_direction} trend over time with a slope of {slope:.2f}",
                            data_evidence={
                                "trend_slope": slope,
                                "mean_value": values.mean(),
                                "std_value": values.std(),
                                "time_range": [str(df_sorted[time_col].min()), str(df_sorted[time_col].max())]
                            },
                            confidence=0.75,
                            business_impact="Understanding trends helps in forecasting and strategic planning",
                            actionable_recommendations=[
                                f"Monitor {col} trends regularly",
                                "Consider seasonal adjustments if applicable",
                                "Use trend data for forecasting models"
                            ],
                            created_at=datetime.now(),
                            visualization_type="line_chart",
                            related_metrics=[col]
                        )
                        insights.append(insight)
        
        except Exception as e:
            logger.error(f"Time series insight generation error: {str(e)}")
        
        return insights
    
    def _generate_correlation_insights(self, df: pd.DataFrame) -> List[AutoInsight]:
        """Generate correlation insights between variables"""
        insights = []
        
        try:
            numeric_df = df.select_dtypes(include=[np.number])
            if len(numeric_df.columns) < 2:
                return insights
            
            # Calculate correlation matrix
            corr_matrix = numeric_df.corr()
            
            # Find strong correlations
            for i in range(len(corr_matrix.columns)):
                for j in range(i + 1, len(corr_matrix.columns)):
                    corr_value = corr_matrix.iloc[i, j]
                    
                    if abs(corr_value) > 0.7:  # Strong correlation threshold
                        correlation_type = "positive" if corr_value > 0 else "negative"
                        
                        insight = AutoInsight(
                            insight_id=f"correlation_{i}_{j}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                            insight_type=InsightType.CORRELATION,
                            title=f"Strong {correlation_type.capitalize()} Correlation Detected",
                            description=f"Strong {correlation_type} correlation ({corr_value:.2f}) between {corr_matrix.columns[i]} and {corr_matrix.columns[j]}",
                            data_evidence={
                                "correlation_value": corr_value,
                                "variables": [corr_matrix.columns[i], corr_matrix.columns[j]],
                                "sample_size": len(df)
                            },
                            confidence=0.8,
                            business_impact="Understanding correlations helps identify key relationships and dependencies",
                            actionable_recommendations=[
                                f"Investigate the relationship between {corr_matrix.columns[i]} and {corr_matrix.columns[j]}",
                                "Consider using one variable as a proxy for the other in analysis",
                                "Check for potential causal relationships"
                            ],
                            created_at=datetime.now(),
                            visualization_type="scatter_plot",
                            related_metrics=[corr_matrix.columns[i], corr_matrix.columns[j]]
                        )
                        insights.append(insight)
        
        except Exception as e:
            logger.error(f"Correlation insight generation error: {str(e)}")
        
        return insights
    
    def _generate_distribution_insights(self, df: pd.DataFrame) -> List[AutoInsight]:
        """Generate distribution insights for data"""
        insights = []
        
        try:
            for col in df.select_dtypes(include=[np.number]).columns[:3]:  # Limit to first 3 numeric columns
                data = df[col].dropna()
                
                if len(data) > 0:
                    # Calculate distribution statistics
                    mean_val = data.mean()
                    median_val = data.median()
                    std_val = data.std()
                    
                    # Check for skewness
                    skewness = data.skew()
                    kurtosis = data.kurtosis()
                    
                    # Identify distribution characteristics
                    characteristics = []
                    recommendations = []
                    
                    if abs(skewness) > 1:
                        skew_direction = "right" if skewness > 0 else "left"
                        characteristics.append(f"Highly {skew_direction}-skewed distribution")
                        recommendations.append(f"Consider log transformation to normalize {col}")
                    
                    if abs(kurtosis) > 3:
                        kurt_type = "heavy-tailed" if kurtosis > 0 else "light-tailed"
                        characteristics.append(f"{kurt_type.capitalize()} distribution")
                        recommendations.append(f"Be aware of outliers when analyzing {col}")
                    
                    if abs(mean_val - median_val) > std_val * 0.5:
                        characteristics.append("Significant mean-median difference indicates skewness")
                    
                    if characteristics:
                        insight = AutoInsight(
                            insight_id=f"distribution_{col}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                            insight_type=InsightType.DISTRIBUTION,
                            title=f"Distribution Analysis for {col}",
                            description=f"Data distribution characteristics: {', '.join(characteristics)}",
                            data_evidence={
                                "mean": mean_val,
                                "median": median_val,
                                "std": std_val,
                                "skewness": skewness,
                                "kurtosis": kurtosis,
                                "sample_size": len(data)
                            },
                            confidence=0.85,
                            business_impact="Understanding data distribution helps in choosing appropriate analysis methods",
                            actionable_recommendations=recommendations or ["Distribution appears normal"],
                            created_at=datetime.now(),
                            visualization_type="histogram",
                            related_metrics=[col]
                        )
                        insights.append(insight)
        
        except Exception as e:
            logger.error(f"Distribution insight generation error: {str(e)}")
        
        return insights
    
    def _generate_anomaly_insights(self, df: pd.DataFrame) -> List[AutoInsight]:
        """Generate anomaly detection insights"""
        insights = []
        
        try:
            numeric_df = df.select_dtypes(include=[np.number])
            
            for col in numeric_df.columns[:3]:  # Limit to first 3 numeric columns
                data = df[col].dropna()
                
                if len(data) > 5:  # Need sufficient data for anomaly detection
                    # Simple Z-score based anomaly detection
                    z_scores = np.abs((data - data.mean()) / data.std())
                    outliers = data[z_scores > 2.5]  # Threshold of 2.5 standard deviations
                    
                    if len(outliers) > 0:
                        outlier_percentage = (len(outliers) / len(data)) * 100
                        
                        insight = AutoInsight(
                            insight_id=f"anomaly_{col}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                            insight_type=InsightType.ANOMALY,
                            title=f"Anomalies Detected in {col}",
                            description=f"Found {len(outliers)} anomalous values ({outlier_percentage:.1f}% of data) in {col}",
                            data_evidence={
                                "outlier_count": len(outliers),
                                "outlier_percentage": outlier_percentage,
                                "outlier_values": outliers.tolist()[:10],  # Limit to 10 examples
                                "threshold": 2.5,
                                "column": col
                            },
                            confidence=0.7,
                            business_impact="Anomalies may indicate data quality issues or significant business events",
                            actionable_recommendations=[
                                f"Investigate {len(outliers)} anomalous values in {col}",
                                "Verify data accuracy for outlier records",
                                "Consider outlier impact on analysis and decision-making"
                            ],
                            created_at=datetime.now(),
                            visualization_type="box_plot",
                            related_metrics=[col]
                        )
                        insights.append(insight)
        
        except Exception as e:
            logger.error(f"Anomaly insight generation error: {str(e)}")
        
        return insights
    
    def _generate_trend_insights(self, df: pd.DataFrame) -> List[AutoInsight]:
        """Generate general trend insights"""
        insights = []
        
        try:
            # Look for categorical columns with growth patterns
            categorical_cols = df.select_dtypes(include=['object']).columns
            numeric_cols = df.select_dtypes(include=[np.number]).columns
            
            for cat_col in categorical_cols[:2]:  # Limit to first 2 categorical columns
                for num_col in numeric_cols[:2]:  # Limit to first 2 numeric columns
                    # Group by categorical column and calculate statistics
                    grouped = df.groupby(cat_col)[num_col].agg(['sum', 'count', 'mean']).reset_index()
                    
                    if len(grouped) > 1:
                        # Find top and bottom performers
                        top_performer = grouped.loc[grouped['sum'].idxmax()]
                        bottom_performer = grouped.loc[grouped['sum'].idxmin()]
                        
                        if top_performer['sum'] > 0 and bottom_performer['sum'] >= 0:
                            performance_ratio = top_performer['sum'] / max(bottom_performer['sum'], 1)
                            
                            if performance_ratio > 2:  # Significant difference
                                insight = AutoInsight(
                                    insight_id=f"performance_gap_{cat_col}_{datetime.now().strftime('%Y%m%d_%H%M%S')}",
                                    insight_type=InsightType.PATTERN,
                                    title=f"Performance Gap in {cat_col}",
                                    description=f"Significant performance gap detected: {performance_ratio:.1f}x difference between top and bottom {cat_col} categories",
                                    data_evidence={
                                        "top_performer": top_performer[cat_col],
                                        "bottom_performer": bottom_performer[cat_col],
                                        "performance_ratio": performance_ratio,
                                        "metric": num_col
                                    },
                                    confidence=0.75,
                                    business_impact="Identifying performance gaps helps focus improvement efforts",
                                    actionable_recommendations=[
                                        f"Study best practices from '{top_performer[cat_col]}' category",
                                        f"Analyze factors contributing to '{bottom_performer[cat_col]}' underperformance",
                                        "Consider targeted interventions for underperforming categories"
                                    ],
                                    created_at=datetime.now(),
                                    visualization_type="bar_chart",
                                    related_metrics=[cat_col, num_col]
                                )
                                insights.append(insight)
        
        except Exception as e:
            logger.error(f"Trend insight generation error: {str(e)}")
        
        return insights
    
    def _enhance_insights_with_llm(self, insights: List[AutoInsight], df: pd.DataFrame, context: Dict = None) -> List[AutoInsight]:
        """Enhance insights using LLM for better descriptions and recommendations"""
        if not self.openai_client:
            return insights
        
        try:
            # Get data summary for context
            data_summary = self._generate_data_summary(df)
            
            for insight in insights:
                # Prepare enhancement prompt
                prompt = f"""
                Enhance this business intelligence insight with better business context:
                
                Original Insight: {insight.description}
                Business Impact: {insight.business_impact}
                Data Summary: {data_summary}
                
                Please provide:
                1. A more detailed and actionable description (1-2 sentences)
                2. Two additional actionable recommendations
                3. A specific business question this insight answers
                
                Respond in JSON format with keys: enhanced_description, additional_recommendations, business_question
                """
                
                response = self.openai_client.chat.completions.create(
                    model="gpt-3.5-turbo",
                    messages=[{"role": "system", "content": "You are a business intelligence expert."}, {"role": "user", "content": prompt}],
                    max_tokens=300
                )
                
                try:
                    enhancement_data = json.loads(response.choices[0].message.content)
                    
                    # Update insight with enhanced data
                    insight.description = enhancement_data.get("enhanced_description", insight.description)
                    insight.actionable_recommendations.extend(enhancement_data.get("additional_recommendations", []))
                    insight.business_impact = f"{insight.business_impact} Business Question: {enhancement_data.get('business_question', '')}"
                    
                except json.JSONDecodeError:
                    logger.warning(f"Failed to parse LLM response for insight {insight.insight_id}")
            
            return insights
            
        except Exception as e:
            logger.error(f"LLM insight enhancement error: {str(e)}")
            return insights
    
    def _generate_data_summary(self, df: pd.DataFrame) -> str:
        """Generate a summary of the dataset for LLM context"""
        summary_parts = []
        
        # Basic info
        summary_parts.append(f"Dataset with {len(df)} rows and {len(df.columns)} columns")
        
        # Column types
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        categorical_cols = df.select_dtypes(include=['object']).columns
        
        if len(numeric_cols) > 0:
            summary_parts.append(f"Numeric columns: {', '.join(numeric_cols[:5].tolist())}")
        if len(categorical_cols) > 0:
            summary_parts.append(f"Categorical columns: {', '.join(categorical_cols[:5].tolist())}")
        
        # Sample data insights
        if len(df) > 0:
            summary_parts.append("Sample records available for analysis")
        
        return ". ".join(summary_parts)
    
    def generate_natural_language_summary(self, df: pd.DataFrame, insights: List[AutoInsight] = None) -> str:
        """Generate a natural language summary of the data analysis"""
        if not self.openai_client:
            # Generate basic summary without LLM
            return self._generate_basic_summary(df, insights)
        
        try:
            # Prepare data for LLM
            data_overview = {
                "row_count": len(df),
                "column_count": len(df.columns),
                "numeric_columns": list(df.select_dtypes(include=[np.number]).columns),
                "categorical_columns": list(df.select_dtypes(include=['object']).columns),
                "key_insights": [insight.description for insight in (insights or [])[:5]]
            }
            
            prompt = f"""
            Generate a comprehensive business intelligence summary for this dataset analysis:
            
            Dataset Overview:
            - Rows: {data_overview['row_count']}
            - Columns: {data_overview['column_count']}
            - Numeric metrics: {', '.join(data_overview['numeric_columns'][:5])}
            - Categories: {', '.join(data_overview['categorical_columns'][:5])}
            
            Key Insights:
            {chr(10).join([f"- {insight}" for insight in data_overview['key_insights']])}
            
            Provide a professional executive summary (2-3 paragraphs) highlighting key findings and recommendations.
            """
            
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[{"role": "system", "content": "You are a business intelligence expert who creates executive summaries."}, {"role": "user", "content": prompt}],
                max_tokens=400
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            logger.error(f"Natural language summary generation error: {str(e)}")
            return self._generate_basic_summary(df, insights)
    
    def _generate_basic_summary(self, df: pd.DataFrame, insights: List[AutoInsight] = None) -> str:
        """Generate basic summary without LLM"""
        summary = f"Analysis of dataset with {len(df)} records and {len(df.columns)} attributes.\n\n"
        
        # Add basic statistics
        numeric_cols = df.select_dtypes(include=[np.number]).columns
        if len(numeric_cols) > 0:
            summary += f"Key metrics analyzed: {', '.join(numeric_cols[:3].tolist())}\n\n"
        
        # Add insights
        if insights:
            summary += "Key findings:\n"
            for i, insight in enumerate(insights[:3], 1):
                summary += f"{i}. {insight.description}\n"
        
        return summary
    
    def analyze_sentiment(self, text_data: pd.Series) -> Dict[str, Any]:
        """Analyze sentiment in text data"""
        if not self.sentiment_analyzer:
            return {"error": "Sentiment analyzer not available"}
        
        try:
            sentiments = []
            for text in text_data.dropna().head(100):  # Limit for performance
                if isinstance(text, str) and text.strip():
                    result = self.sentiment_analyzer(text)
                    sentiments.append({
                        "text": text[:100],  # Truncate for storage
                        "sentiment": result[0]['label'],
                        "confidence": result[0]['score']
                    })
            
            # Aggregate results
            sentiment_counts = {}
            for sent in sentiments:
                label = sent['sentiment']
                sentiment_counts[label] = sentiment_counts.get(label, 0) + 1
            
            return {
                "total_texts": len(sentiments),
                "sentiment_distribution": sentiment_counts,
                "detailed_results": sentiments[:10],  # Sample results
                "overall_sentiment": max(sentiment_counts, key=sentiment_counts.get) if sentiment_counts else "neutral"
            }
            
        except Exception as e:
            logger.error(f"Sentiment analysis error: {str(e)}")
            return {"error": str(e)}
    
    def extract_keywords(self, text_data: pd.Series) -> Dict[str, Any]:
        """Extract keywords and key phrases from text data"""
        try:
            # Combine all text
            all_text = ' '.join(text_data.dropna().astype(str))
            
            # Basic keyword extraction
            if self.nlp:
                doc = self.nlp(all_text[:100000])  # Limit for performance
                
                # Extract noun phrases and named entities
                noun_phrases = [chunk.text for chunk in doc.noun_chunks]
                entities = [ent.text for ent in doc.ents]
                
                # Count frequency
                from collections import Counter
                phrase_counts = Counter(noun_phrases)
                entity_counts = Counter(entities)
                
                return {
                    "top_noun_phrases": phrase_counts.most_common(20),
                    "named_entities": entity_counts.most_common(15),
                    "text_sample": all_text[:500]
                }
            else:
                # Fallback: simple word frequency
                words = re.findall(r'\b\w+\b', all_text.lower())
                word_counts = {}
                for word in words:
                    if len(word) > 3:  # Ignore short words
                        word_counts[word] = word_counts.get(word, 0) + 1
                
                sorted_words = sorted(word_counts.items(), key=lambda x: x[1], reverse=True)
                
                return {
                    "top_keywords": sorted_words[:20],
                    "text_sample": all_text[:500]
                }
            
        except Exception as e:
            logger.error(f"Keyword extraction error: {str(e)}")
            return {"error": str(e)}

if __name__ == "__main__":
    # Example usage
    ai_engine = AdvancedAIEngine()
    
    # Sample natural language query
    query = "Show me sales trends for the last quarter by region"
    nl_query = ai_engine.process_natural_language_query(query, ["sales", "regions", "customers"])
    print("NL Query Result:", json.dumps({
        "intent": nl_query.intent,
        "confidence": nl_query.confidence,
        "generated_sql": nl_query.generated_sql
    }, indent=2))
    
    # Sample data analysis
    sample_data = pd.DataFrame({
        'date': pd.date_range('2023-01-01', periods=100),
        'sales': np.random.normal(1000, 200, 100),
        'region': np.random.choice(['North', 'South', 'East', 'West'], 100),
        'product': np.random.choice(['A', 'B', 'C'], 100)
    })
    
    insights = ai_engine.generate_automated_insights(sample_data)
    print(f"\nGenerated {len(insights)} insights")
    for insight in insights:
        print(f"- {insight.title}: {insight.description}")
    
    # Generate natural language summary
    summary = ai_engine.generate_natural_language_summary(sample_data, insights)
    print(f"\nExecutive Summary:\n{summary}")