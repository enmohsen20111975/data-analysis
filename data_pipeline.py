"""
PowerPy Phase 4 - Data Pipeline & ETL System
Automated data refresh, transformation workflows, and scheduling
"""

import asyncio
import pandas as pd
import numpy as np
from typing import Dict, List, Any, Optional, Callable, Union
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from enum import Enum
import json
import logging
import traceback
from pathlib import Path
import hashlib
import sqlite3
from concurrent.futures import ThreadPoolExecutor
import aiofiles
import httpx

# Email notifications
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

# Data processing
import dask.dataframe as dd
from dask.distributed import Client
import pyarrow as pa
import pyarrow.parquet as pq

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PipelineStatus(Enum):
    """Pipeline execution status"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    SCHEDULED = "scheduled"

class DataSourceType(Enum):
    """Supported data source types"""
    CSV = "csv"
    EXCEL = "excel"
    JSON = "json"
    SQL = "sql"
    API = "api"
    DATABASE = "database"
    CLOUD_STORAGE = "cloud_storage"

@dataclass
class DataSource:
    """Data source configuration"""
    name: str
    type: DataSourceType
    connection_config: Dict[str, Any]
    refresh_interval: Optional[timedelta] = None
    last_refresh: Optional[datetime] = None
    status: PipelineStatus = PipelineStatus.PENDING
    metadata: Dict[str, Any] = field(default_factory=dict)

@dataclass
class TransformationStep:
    """Individual transformation step"""
    step_id: str
    name: str
    function_name: str
    parameters: Dict[str, Any] = field(default_factory=dict)
    order: int = 0
    enabled: bool = True

@dataclass
class DataPipeline:
    """Complete data pipeline configuration"""
    pipeline_id: str
    name: str
    description: str
    data_sources: List[DataSource]
    transformations: List[TransformationStep]
    output_targets: List[Dict[str, Any]]
    schedule: Optional[Dict[str, Any]] = None
    notifications: Dict[str, Any] = field(default_factory=dict)
    created_date: datetime = field(default_factory=datetime.now)
    last_execution: Optional[datetime] = None
    status: PipelineStatus = PipelineStatus.PENDING

@dataclass
class PipelineExecution:
    """Pipeline execution record"""
    execution_id: str
    pipeline_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    status: PipelineStatus = PipelineStatus.PENDING
    data_sources_status: Dict[str, PipelineStatus] = field(default_factory=dict)
    transformation_results: Dict[str, Any] = field(default_factory=dict)
    output_files: List[str] = field(default_factory=list)
    error_message: Optional[str] = None
    execution_log: List[str] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)

class DataExtractor:
    """Data extraction from various sources"""
    
    @staticmethod
    async def extract_csv(file_path: str, **kwargs) -> pd.DataFrame:
        """Extract data from CSV file"""
        try:
            logger.info(f"Extracting CSV from {file_path}")
            df = pd.read_csv(file_path, **kwargs)
            logger.info(f"Successfully extracted {len(df)} rows from CSV")
            return df
        except Exception as e:
            logger.error(f"Failed to extract CSV: {e}")
            raise
    
    @staticmethod
    async def extract_excel(file_path: str, sheet_name: Union[str, int] = 0, **kwargs) -> pd.DataFrame:
        """Extract data from Excel file"""
        try:
            logger.info(f"Extracting Excel from {file_path}, sheet: {sheet_name}")
            df = pd.read_excel(file_path, sheet_name=sheet_name, **kwargs)
            logger.info(f"Successfully extracted {len(df)} rows from Excel")
            return df
        except Exception as e:
            logger.error(f"Failed to extract Excel: {e}")
            raise
    
    @staticmethod
    async def extract_json(file_path: str, **kwargs) -> pd.DataFrame:
        """Extract data from JSON file"""
        try:
            logger.info(f"Extracting JSON from {file_path}")
            df = pd.read_json(file_path, **kwargs)
            logger.info(f"Successfully extracted {len(df)} rows from JSON")
            return df
        except Exception as e:
            logger.error(f"Failed to extract JSON: {e}")
            raise
    
    @staticmethod
    async def extract_from_api(url: str, method: str = "GET", headers: Dict[str, str] = None, 
                             params: Dict[str, Any] = None, **kwargs) -> pd.DataFrame:
        """Extract data from API endpoint"""
        try:
            logger.info(f"Extracting data from API: {url}")
            
            async with httpx.AsyncClient() as client:
                response = await client.request(
                    method=method,
                    url=url,
                    headers=headers or {},
                    params=params or {},
                    **kwargs
                )
                response.raise_for_status()
                
                # Assume JSON response
                data = response.json()
                
                if isinstance(data, list):
                    df = pd.DataFrame(data)
                elif isinstance(data, dict):
                    # Check for common array keys
                    for key in ['data', 'results', 'items', 'rows']:
                        if key in data and isinstance(data[key], list):
                            df = pd.DataFrame(data[key])
                            break
                    else:
                        # Single record
                        df = pd.DataFrame([data])
                else:
                    raise ValueError("Unsupported JSON structure")
            
            logger.info(f"Successfully extracted {len(df)} rows from API")
            return df
            
        except Exception as e:
            logger.error(f"Failed to extract from API: {e}")
            raise
    
    @staticmethod
    async def extract_from_sql(connection_string: str, query: str, **kwargs) -> pd.DataFrame:
        """Extract data from SQL database"""
        try:
            logger.info(f"Extracting data from SQL database")
            df = pd.read_sql(query, connection_string, **kwargs)
            logger.info(f"Successfully extracted {len(df)} rows from SQL")
            return df
        except Exception as e:
            logger.error(f"Failed to extract from SQL: {e}")
            raise

class DataTransformer:
    """Data transformation operations"""
    
    @staticmethod
    def clean_data(df: pd.DataFrame, **params) -> pd.DataFrame:
        """Clean data by handling missing values, duplicates, etc."""
        try:
            logger.info("Cleaning data")
            
            # Handle missing values
            if params.get('fill_na', True):
                fill_method = params.get('fill_method', 'mean')
                numeric_cols = df.select_dtypes(include=[np.number]).columns
                
                if fill_method == 'mean':
                    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].mean())
                elif fill_method == 'median':
                    df[numeric_cols] = df[numeric_cols].fillna(df[numeric_cols].median())
                elif fill_method == 'mode':
                    for col in numeric_cols:
                        df[col] = df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else 0)
            
            # Remove duplicates
            if params.get('remove_duplicates', True):
                df = df.drop_duplicates()
            
            # Remove outliers
            if params.get('remove_outliers', False):
                outlier_cols = params.get('outlier_columns', df.select_dtypes(include=[np.number]).columns)
                for col in outlier_cols:
                    Q1 = df[col].quantile(0.25)
                    Q3 = df[col].quantile(0.75)
                    IQR = Q3 - Q1
                    lower_bound = Q1 - 1.5 * IQR
                    upper_bound = Q3 + 1.5 * IQR
                    df = df[(df[col] >= lower_bound) & (df[col] <= upper_bound)]
            
            logger.info(f"Data cleaned. Final shape: {df.shape}")
            return df
            
        except Exception as e:
            logger.error(f"Failed to clean data: {e}")
            raise
    
    @staticmethod
    def aggregate_data(df: pd.DataFrame, group_by: List[str], aggregations: Dict[str, str], **params) -> pd.DataFrame:
        """Aggregate data by groups"""
        try:
            logger.info(f"Aggregating data by {group_by}")
            
            agg_dict = {}
            for col, agg_func in aggregations.items():
                agg_dict[col] = agg_func
            
            result_df = df.groupby(group_by).agg(agg_dict).reset_index()
            
            logger.info(f"Aggregation completed. Result shape: {result_df.shape}")
            return result_df
            
        except Exception as e:
            logger.error(f"Failed to aggregate data: {e}")
            raise
    
    @staticmethod
    def join_data(df1: pd.DataFrame, df2: pd.DataFrame, join_columns: List[str], 
                  join_type: str = "inner", **params) -> pd.DataFrame:
        """Join two dataframes"""
        try:
            logger.info(f"Joining dataframes with {join_type} join on {join_columns}")
            
            result_df = pd.merge(df1, df2, on=join_columns, how=join_type)
            
            logger.info(f"Join completed. Result shape: {result_df.shape}")
            return result_df
            
        except Exception as e:
            logger.error(f"Failed to join dataframes: {e}")
            raise
    
    @staticmethod
    def calculate_metrics(df: pd.DataFrame, metrics: List[Dict[str, Any]], **params) -> pd.DataFrame:
        """Calculate custom metrics"""
        try:
            logger.info(f"Calculating {len(metrics)} custom metrics")
            
            result_df = df.copy()
            
            for metric in metrics:
                metric_name = metric['name']
                formula = metric['formula']
                description = metric.get('description', '')
                
                # Simple formula evaluation (be careful with user input in production)
                try:
                    result_df[metric_name] = result_df.eval(formula)
                    logger.info(f"Calculated metric: {metric_name}")
                except Exception as e:
                    logger.warning(f"Failed to calculate metric {metric_name}: {e}")
            
            logger.info("Custom metrics calculation completed")
            return result_df
            
        except Exception as e:
            logger.error(f"Failed to calculate metrics: {e}")
            raise
    
    @staticmethod
    def filter_data(df: pd.DataFrame, filters: List[Dict[str, Any]], **params) -> pd.DataFrame:
        """Filter data based on conditions"""
        try:
            logger.info(f"Applying {len(filters)} filters")
            
            result_df = df.copy()
            
            for filter_def in filters:
                column = filter_def['column']
                operator = filter_def['operator']
                value = filter_def['value']
                
                if operator == '==':
                    result_df = result_df[result_df[column] == value]
                elif operator == '!=':
                    result_df = result_df[result_df[column] != value]
                elif operator == '>':
                    result_df = result_df[result_df[column] > value]
                elif operator == '>=':
                    result_df = result_df[result_df[column] >= value]
                elif operator == '<':
                    result_df = result_df[result_df[column] < value]
                elif operator == '<=':
                    result_df = result_df[result_df[column] <= value]
                elif operator == 'contains':
                    result_df = result_df[result_df[column].str.contains(str(value), na=False)]
                elif operator == 'in':
                    result_df = result_df[result_df[column].isin(value)]
                else:
                    logger.warning(f"Unsupported operator: {operator}")
            
            logger.info(f"Filtering completed. Result shape: {result_df.shape}")
            return result_df
            
        except Exception as e:
            logger.error(f"Failed to filter data: {e}")
            raise
    
    @staticmethod
    def sort_data(df: pd.DataFrame, sort_columns: List[str], ascending: List[bool] = None, **params) -> pd.DataFrame:
        """Sort data by columns"""
        try:
            logger.info(f"Sorting data by {sort_columns}")
            
            if ascending is None:
                ascending = [True] * len(sort_columns)
            
            result_df = df.sort_values(by=sort_columns, ascending=ascending)
            
            logger.info("Sorting completed")
            return result_df
            
        except Exception as e:
            logger.error(f"Failed to sort data: {e}")
            raise
    
    @staticmethod
    def transform_data_types(df: pd.DataFrame, type_mappings: Dict[str, str], **params) -> pd.DataFrame:
        """Transform data types"""
        try:
            logger.info(f"Transforming data types: {type_mappings}")
            
            result_df = df.copy()
            
            for column, new_type in type_mappings.items():
                if column in result_df.columns:
                    try:
                        if new_type == 'datetime':
                            result_df[column] = pd.to_datetime(result_df[column])
                        else:
                            result_df[column] = result_df[column].astype(new_type)
                        logger.info(f"Transformed {column} to {new_type}")
                    except Exception as e:
                        logger.warning(f"Failed to transform {column}: {e}")
            
            logger.info("Data type transformation completed")
            return result_df
            
        except Exception as e:
            logger.error(f"Failed to transform data types: {e}")
            raise

class DataLoader:
    """Load processed data to various targets"""
    
    @staticmethod
    async def save_to_csv(df: pd.DataFrame, file_path: str, **kwargs) -> str:
        """Save dataframe to CSV"""
        try:
            df.to_csv(file_path, index=False, **kwargs)
            logger.info(f"Saved dataframe to CSV: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Failed to save CSV: {e}")
            raise
    
    @staticmethod
    async def save_to_excel(df: pd.DataFrame, file_path: str, sheet_name: str = "Sheet1", **kwargs) -> str:
        """Save dataframe to Excel"""
        try:
            df.to_excel(file_path, sheet_name=sheet_name, index=False, **kwargs)
            logger.info(f"Saved dataframe to Excel: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Failed to save Excel: {e}")
            raise
    
    @staticmethod
    async def save_to_parquet(df: pd.DataFrame, file_path: str, **kwargs) -> str:
        """Save dataframe to Parquet format"""
        try:
            df.to_parquet(file_path, **kwargs)
            logger.info(f"Saved dataframe to Parquet: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Failed to save Parquet: {e}")
            raise
    
    @staticmethod
    async def save_to_json(df: pd.DataFrame, file_path: str, **kwargs) -> str:
        """Save dataframe to JSON"""
        try:
            df.to_json(file_path, orient='records', indent=2, **kwargs)
            logger.info(f"Saved dataframe to JSON: {file_path}")
            return file_path
        except Exception as e:
            logger.error(f"Failed to save JSON: {e}")
            raise
    
    @staticmethod
    async def save_to_database(df: pd.DataFrame, connection_string: str, table_name: str, **kwargs) -> str:
        """Save dataframe to database"""
        try:
            df.to_sql(table_name, connection_string, if_exists='replace', index=False, **kwargs)
            logger.info(f"Saved dataframe to database table: {table_name}")
            return table_name
        except Exception as e:
            logger.error(f"Failed to save to database: {e}")
            raise

class PipelineScheduler:
    """Schedule and manage pipeline executions"""
    
    def __init__(self, db_path: str = "pipelines.db"):
        self.db_path = db_path
        self.active_pipelines: Dict[str, PipelineExecution] = {}
        self.scheduled_tasks: Dict[str, asyncio.Task] = {}
        self._init_database()
    
    def _init_database(self):
        """Initialize database for pipeline management"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Pipelines table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS pipelines (
                    pipeline_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    description TEXT,
                    config_json TEXT NOT NULL,
                    created_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    last_execution TIMESTAMP,
                    status TEXT DEFAULT 'pending'
                )
            ''')
            
            # Executions table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS executions (
                    execution_id TEXT PRIMARY KEY,
                    pipeline_id TEXT NOT NULL,
                    start_time TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    end_time TIMESTAMP,
                    status TEXT DEFAULT 'pending',
                    error_message TEXT,
                    output_files TEXT,
                    FOREIGN KEY (pipeline_id) REFERENCES pipelines (pipeline_id)
                )
            ''')
            
            conn.commit()
            conn.close()
            logger.info("Pipeline database initialized")
            
        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise
    
    def schedule_pipeline(self, pipeline: DataPipeline) -> str:
        """Schedule a pipeline for execution"""
        try:
            # Save to database
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            config_json = json.dumps({
                'data_sources': [ds.__dict__ for ds in pipeline.data_sources],
                'transformations': [t.__dict__ for t in pipeline.transformations],
                'output_targets': pipeline.output_targets,
                'schedule': pipeline.schedule,
                'notifications': pipeline.notifications
            }, default=str)
            
            cursor.execute('''
                INSERT OR REPLACE INTO pipelines 
                (pipeline_id, name, description, config_json, status)
                VALUES (?, ?, ?, ?, ?)
            ''', (pipeline.pipeline_id, pipeline.name, pipeline.description, 
                  config_json, pipeline.status.value))
            
            conn.commit()
            conn.close()
            
            # Schedule if there's a schedule
            if pipeline.schedule:
                self._schedule_with_cron(pipeline)
            
            logger.info(f"Pipeline {pipeline.pipeline_id} scheduled successfully")
            return pipeline.pipeline_id
            
        except Exception as e:
            logger.error(f"Failed to schedule pipeline: {e}")
            raise
    
    def _schedule_with_cron(self, pipeline: DataPipeline):
        """Schedule pipeline based on cron-like expression"""
        # Simplified scheduling - in production, use proper cron parsing
        schedule_config = pipeline.schedule
        
        if 'interval_minutes' in schedule_config:
            interval = schedule_config['interval_minutes']
            task = asyncio.create_task(self._run_scheduled_pipeline(pipeline, interval))
            self.scheduled_tasks[pipeline.pipeline_id] = task
    
    async def _run_scheduled_pipeline(self, pipeline: DataPipeline, interval_minutes: int):
        """Run pipeline on schedule"""
        while True:
            try:
                logger.info(f"Running scheduled pipeline: {pipeline.pipeline_id}")
                execution = await self.execute_pipeline(pipeline)
                
                if execution.status == PipelineStatus.FAILED:
                    # Send failure notification
                    await self._send_notification(pipeline, execution)
                
                # Wait for next execution
                await asyncio.sleep(interval_minutes * 60)
                
            except asyncio.CancelledError:
                logger.info(f"Pipeline {pipeline.pipeline_id} scheduler cancelled")
                break
            except Exception as e:
                logger.error(f"Scheduled pipeline {pipeline.pipeline_id} failed: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retry
    
    async def _send_notification(self, pipeline: DataPipeline, execution: PipelineExecution):
        """Send notification about pipeline execution"""
        try:
            notifications = pipeline.notifications
            
            # Email notification
            if 'email' in notifications and execution.status == PipelineStatus.FAILED:
                await self._send_email_notification(notifications['email'], pipeline, execution)
            
        except Exception as e:
            logger.error(f"Failed to send notification: {e}")
    
    async def _send_email_notification(self, email_config: Dict[str, Any], 
                                     pipeline: DataPipeline, execution: PipelineExecution):
        """Send email notification"""
        try:
            smtp_server = email_config.get('smtp_server', 'smtp.gmail.com')
            smtp_port = email_config.get('smtp_port', 587)
            sender_email = email_config.get('sender_email')
            sender_password = email_config.get('sender_password')
            recipient_emails = email_config.get('recipient_emails', [])
            
            if not all([sender_email, sender_password, recipient_emails]):
                logger.warning("Email configuration incomplete")
                return
            
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = ', '.join(recipient_emails)
            msg['Subject'] = f"Pipeline Failed: {pipeline.name}"
            
            body = f"""
            Pipeline Execution Failed
            
            Pipeline: {pipeline.name}
            Pipeline ID: {pipeline.pipeline_id}
            Execution ID: {execution.execution_id}
            Start Time: {execution.start_time}
            Error: {execution.error_message}
            
            Please check the logs for more details.
            """
            
            msg.attach(MIMEText(body, 'plain'))
            
            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(sender_email, sender_password)
            text = msg.as_string()
            server.sendmail(sender_email, recipient_emails, text)
            server.quit()
            
            logger.info("Email notification sent successfully")
            
        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")

class DataPipelineEngine:
    """Main data pipeline execution engine"""
    
    def __init__(self, scheduler: PipelineScheduler):
        self.scheduler = scheduler
        self.extractor = DataExtractor()
        self.transformer = DataTransformer()
        self.loader = DataLoader()
        self.executor = ThreadPoolExecutor(max_workers=4)
    
    async def execute_pipeline(self, pipeline: DataPipeline) -> PipelineExecution:
        """Execute a complete data pipeline"""
        execution_id = hashlib.md5(f"{pipeline.pipeline_id}_{datetime.now()}".encode()).hexdigest()[:16]
        execution = PipelineExecution(
            execution_id=execution_id,
            pipeline_id=pipeline.pipeline_id,
            start_time=datetime.now(),
            status=PipelineStatus.RUNNING
        )
        
        try:
            logger.info(f"Starting pipeline execution: {pipeline.name}")
            execution.execution_log.append(f"Pipeline started at {execution.start_time}")
            
            # Load data from sources
            combined_data = await self._load_data_sources(pipeline.data_sources, execution)
            
            # Apply transformations
            transformed_data = await self._apply_transformations(combined_data, pipeline.transformations, execution)
            
            # Save to output targets
            output_files = await self._save_to_targets(transformed_data, pipeline.output_targets, execution)
            execution.output_files = output_files
            
            # Mark as completed
            execution.end_time = datetime.now()
            execution.status = PipelineStatus.COMPLETED
            execution.execution_log.append(f"Pipeline completed successfully at {execution.end_time}")
            
            logger.info(f"Pipeline {pipeline.pipeline_id} completed successfully")
            
        except Exception as e:
            execution.end_time = datetime.now()
            execution.status = PipelineStatus.FAILED
            execution.error_message = str(e)
            execution.execution_log.append(f"Pipeline failed: {str(e)}")
            logger.error(f"Pipeline {pipeline.pipeline_id} failed: {e}")
            logger.error(traceback.format_exc())
        
        # Update pipeline last execution
        pipeline.last_execution = execution.start_time
        pipeline.status = execution.status
        
        return execution
    
    async def _load_data_sources(self, data_sources: List[DataSource], execution: PipelineExecution) -> pd.DataFrame:
        """Load and combine data from all sources"""
        dataframes = []
        
        for source in data_sources:
            try:
                logger.info(f"Loading data from source: {source.name}")
                execution.data_sources_status[source.name] = PipelineStatus.RUNNING
                
                # Extract data based on source type
                if source.type == DataSourceType.CSV:
                    df = await self.extractor.extract_csv(source.connection_config['file_path'])
                elif source.type == DataSourceType.EXCEL:
                    df = await self.extractor.extract_excel(
                        source.connection_config['file_path'],
                        sheet_name=source.connection_config.get('sheet_name', 0)
                    )
                elif source.type == DataSourceType.JSON:
                    df = await self.extractor.extract_json(source.connection_config['file_path'])
                elif source.type == DataSourceType.API:
                    df = await self.extractor.extract_from_api(
                        source.connection_config['url'],
                        method=source.connection_config.get('method', 'GET'),
                        headers=source.connection_config.get('headers', {}),
                        params=source.connection_config.get('params', {})
                    )
                else:
                    raise ValueError(f"Unsupported data source type: {source.type}")
                
                # Add source identifier
                df['_source'] = source.name
                dataframes.append(df)
                
                execution.data_sources_status[source.name] = PipelineStatus.COMPLETED
                execution.execution_log.append(f"Successfully loaded {len(df)} rows from {source.name}")
                
            except Exception as e:
                execution.data_sources_status[source.name] = PipelineStatus.FAILED
                execution.execution_log.append(f"Failed to load data from {source.name}: {str(e)}")
                logger.error(f"Failed to load data from {source.name}: {e}")
        
        if not dataframes:
            raise ValueError("No data sources loaded successfully")
        
        # Combine all dataframes
        combined_df = pd.concat(dataframes, ignore_index=True, sort=False)
        logger.info(f"Combined data from {len(dataframes)} sources: {combined_df.shape}")
        
        return combined_df
    
    async def _apply_transformations(self, df: pd.DataFrame, transformations: List[TransformationStep], 
                                   execution: PipelineExecution) -> pd.DataFrame:
        """Apply transformation steps to the data"""
        current_df = df.copy()
        
        for step in sorted(transformations, key=lambda x: x.order):
            if not step.enabled:
                continue
            
            try:
                logger.info(f"Applying transformation: {step.name}")
                execution.transformation_results[step.step_id] = {"status": "running"}
                
                if step.function_name == "clean_data":
                    current_df = self.transformer.clean_data(current_df, **step.parameters)
                
                elif step.function_name == "aggregate_data":
                    current_df = self.transformer.aggregate_data(
                        current_df, 
                        group_by=step.parameters['group_by'],
                        aggregations=step.parameters['aggregations']
                    )
                
                elif step.function_name == "join_data":
                    # For join, we need multiple dataframes (simplified)
                    continue
                
                elif step.function_name == "calculate_metrics":
                    current_df = self.transformer.calculate_metrics(
                        current_df, 
                        metrics=step.parameters['metrics']
                    )
                
                elif step.function_name == "filter_data":
                    current_df = self.transformer.filter_data(
                        current_df, 
                        filters=step.parameters['filters']
                    )
                
                elif step.function_name == "sort_data":
                    current_df = self.transformer.sort_data(
                        current_df, 
                        sort_columns=step.parameters['sort_columns'],
                        ascending=step.parameters.get('ascending')
                    )
                
                elif step.function_name == "transform_data_types":
                    current_df = self.transformer.transform_data_types(
                        current_df, 
                        type_mappings=step.parameters['type_mappings']
                    )
                
                else:
                    logger.warning(f"Unknown transformation function: {step.function_name}")
                
                execution.transformation_results[step.step_id] = {
                    "status": "completed",
                    "rows": len(current_df),
                    "columns": len(current_df.columns)
                }
                execution.execution_log.append(f"Successfully applied {step.name}")
                
            except Exception as e:
                execution.transformation_results[step.step_id] = {
                    "status": "failed",
                    "error": str(e)
                }
                execution.execution_log.append(f"Failed to apply {step.name}: {str(e)}")
                logger.error(f"Failed to apply transformation {step.name}: {e}")
        
        logger.info(f"Transformations completed. Final shape: {current_df.shape}")
        return current_df
    
    async def _save_to_targets(self, df: pd.DataFrame, output_targets: List[Dict[str, Any]], 
                             execution: PipelineExecution) -> List[str]:
        """Save processed data to output targets"""
        saved_files = []
        
        for target in output_targets:
            try:
                target_type = target['type']
                target_path = target['path']
                
                logger.info(f"Saving data to {target_type}: {target_path}")
                
                if target_type == 'csv':
                    file_path = await self.loader.save_to_csv(df, target_path, **target.get('params', {}))
                elif target_type == 'excel':
                    file_path = await self.loader.save_to_excel(
                        df, target_path, **target.get('params', {})
                    )
                elif target_type == 'parquet':
                    file_path = await self.loader.save_to_parquet(df, target_path, **target.get('params', {}))
                elif target_type == 'json':
                    file_path = await self.loader.save_to_json(df, target_path, **target.get('params', {}))
                else:
                    logger.warning(f"Unsupported output target type: {target_type}")
                    continue
                
                saved_files.append(file_path)
                execution.execution_log.append(f"Successfully saved to {target_path}")
                
            except Exception as e:
                execution.execution_log.append(f"Failed to save to {target.get('path', 'unknown')}: {str(e)}")
                logger.error(f"Failed to save to target: {e}")
        
        logger.info(f"Data saved to {len(saved_files)} targets")
        return saved_files

# Utility functions for pipeline creation
def create_sample_pipeline() -> DataPipeline:
    """Create a sample data pipeline for testing"""
    
    # Define data source
    data_source = DataSource(
        name="sample_csv",
        type=DataSourceType.CSV,
        connection_config={
            "file_path": "sample_data.csv",
            "encoding": "utf-8"
        }
    )
    
    # Define transformations
    transformations = [
        TransformationStep(
            step_id="clean",
            name="Clean Data",
            function_name="clean_data",
            parameters={
                "fill_na": True,
                "fill_method": "mean",
                "remove_duplicates": True
            },
            order=1
        ),
        TransformationStep(
            step_id="aggregate",
            name="Aggregate Sales by Category",
            function_name="aggregate_data",
            parameters={
                "group_by": ["category"],
                "aggregations": {"sales": "sum", "quantity": "sum"}
            },
            order=2
        )
    ]
    
    # Define output targets
    output_targets = [
        {
            "type": "csv",
            "path": "processed_sales_data.csv",
            "params": {"index": False}
        },
        {
            "type": "parquet",
            "path": "processed_sales_data.parquet"
        }
    ]
    
    # Create pipeline
    pipeline = DataPipeline(
        pipeline_id="sample_pipeline",
        name="Sales Data Processing Pipeline",
        description="Sample pipeline for processing sales data",
        data_sources=[data_source],
        transformations=transformations,
        output_targets=output_targets,
        schedule={"interval_minutes": 60},  # Run every hour
        notifications={
            "email": {
                "sender_email": "alerts@company.com",
                "sender_password": "app_password",
                "recipient_emails": ["admin@company.com"]
            }
        }
    )
    
    return pipeline

# Export main classes and functions
__all__ = [
    'DataPipelineEngine',
    'PipelineScheduler',
    'DataSource',
    'TransformationStep',
    'DataPipeline',
    'PipelineExecution',
    'DataExtractor',
    'DataTransformer',
    'DataLoader',
    'PipelineStatus',
    'DataSourceType',
    'create_sample_pipeline'
]