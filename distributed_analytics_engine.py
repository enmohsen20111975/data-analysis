"""
PowerPy Phase 5: Distributed Computing & Data Lake Architecture
Large-scale data processing, distributed analytics, and data lake management
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any, Union, Callable
from datetime import datetime, timedelta
import json
import logging
import asyncio
from dataclasses import dataclass, field
from enum import Enum
import hashlib
import pickle
import gzip
import bz2
import lzma
from pathlib import Path
import sqlite3

# Distributed computing imports
import dask
import dask.dataframe as dd
import dask.bag as db
from dask.distributed import Client, LocalCluster
import modin.pandas as mpd
import ray
import pyspark
from pyspark.sql import SparkSession
from pyspark.sql.functions import *
from pyspark.sql.types import *

# Data lake and storage imports
import boto3
from azure.storage.blob import BlobServiceClient
from google.cloud import storage
import pyarrow as pa
import pyarrow.parquet as pq
import pyarrow.csv as csv
import pyarrow.json as pajson

# Performance optimization imports
import numba
from numba import jit, cuda
import multiprocessing as mp
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor
import threading
import queue

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ProcessingMode(Enum):
    LOCAL = "local"
    DISTRIBUTED = "distributed"
    GPU_ACCELERATED = "gpu_accelerated"
    CLOUD_NATIVE = "cloud_native"

class DataLakeTier(Enum):
    RAW = "raw"
    BRONZE = "bronze"
    SILVER = "silver"
    GOLD = "gold"
    PLATINUM = "platinum"

class CompressionType(Enum):
    NONE = "none"
    SNAPPY = "snappy"
    GZIP = "gzip"
    BROTLI = "brotli"
    LZ4 = "lz4"
    ZSTD = "zstd"

@dataclass
class DistributedJob:
    """Distributed processing job configuration"""
    job_id: str
    job_name: str
    processing_mode: ProcessingMode
    input_data_sources: List[str]
    transformation_functions: List[Callable]
    output_sinks: List[str]
    configuration: Dict[str, Any] = field(default_factory=dict)
    schedule: Optional[str] = None
    created_at: datetime = field(default_factory=datetime.now)
    status: str = "pending"

@dataclass
class DataLakeObject:
    """Data lake object with metadata"""
    object_id: str
    bucket: str
    key: str
    tier: DataLakeTier
    format: str  # parquet, csv, json, avro, delta
    size_bytes: int
    row_count: Optional[int] = None
    schema: Optional[Dict] = None
    compression: CompressionType = CompressionType.NONE
    encryption_enabled: bool = False
    created_at: datetime = field(default_factory=datetime.now)
    last_accessed: Optional[datetime] = None
    partition_columns: List[str] = field(default_factory=list)

class DistributedAnalyticsEngine:
    """Main distributed analytics engine for large-scale data processing"""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        
        # Initialize distributed computing framework
        self._initialize_distributed_frameworks()
        
        # Data lake configuration
        self.data_lake_config = {
            "raw": self.config.get("raw_bucket", "powerpy-raw-data"),
            "bronze": self.config.get("bronze_bucket", "powerpy-bronze-data"),
            "silver": self.config.get("silver_bucket", "powerpy-silver-data"),
            "gold": self.config.get("gold_bucket", "powerpy-gold-data"),
            "platinum": self.config.get("platinum_bucket", "powerpy-platinum-data")
        }
        
        # Storage clients
        self.storage_clients = {}
        self._initialize_storage_clients()
        
        # Job registry
        self.active_jobs = {}
        self.job_history = []
        
        # Performance monitoring
        self.performance_metrics = {
            "total_jobs_processed": 0,
            "total_data_processed_gb": 0,
            "average_job_time": 0,
            "resource_utilization": {}
        }
        
        logger.info("Distributed Analytics Engine initialized")
    
    def _initialize_distributed_frameworks(self):
        """Initialize distributed computing frameworks"""
        try:
            # Initialize Dask
            self.dask_client = None
            try:
                cluster = LocalCluster(n_workers=4, threads_per_worker=2, processes=True)
                self.dask_client = Client(cluster)
                logger.info("Dask distributed cluster initialized")
            except Exception as e:
                logger.warning(f"Dask initialization failed: {str(e)}")
            
            # Initialize Ray
            try:
                if not ray.is_initialized():
                    ray.init()
                logger.info("Ray distributed computing initialized")
            except Exception as e:
                logger.warning(f"Ray initialization failed: {str(e)}")
            
            # Initialize Spark
            try:
                self.spark_session = SparkSession.builder \
                    .appName("PowerPy Distributed Analytics") \
                    .config("spark.sql.adaptive.enabled", "true") \
                    .config("spark.sql.adaptive.coalescePartitions.enabled", "true") \
                    .config("spark.serializer", "org.apache.spark.serializer.KryoSerializer") \
                    .getOrCreate()
                logger.info("Spark Session initialized")
            except Exception as e:
                logger.warning(f"Spark initialization failed: {str(e)}")
                self.spark_session = None
            
            # Initialize Modin (for pandas scaling)
            try:
                import modin.config as mcfg
                mcfg.Mode.put("PandasOnRay")  # Use Ray backend for Modin
                logger.info("Modin scaling framework initialized")
            except Exception as e:
                logger.warning(f"Modin initialization failed: {str(e)}")
                
        except Exception as e:
            logger.error(f"Distributed frameworks initialization error: {str(e)}")
    
    def _initialize_storage_clients(self):
        """Initialize cloud storage clients"""
        try:
            # AWS S3
            if self.config.get("aws_access_key_id"):
                self.storage_clients["s3"] = boto3.client(
                    's3',
                    aws_access_key_id=self.config["aws_access_key_id"],
                    aws_secret_access_key=self.config["aws_secret_access_key"],
                    region_name=self.config.get("aws_region", "us-east-1")
                )
            
            # Azure Blob Storage
            if self.config.get("azure_connection_string"):
                self.storage_clients["azure_blob"] = BlobServiceClient.from_connection_string(
                    self.config["azure_connection_string"]
                )
            
            # Google Cloud Storage
            if self.config.get("gcp_service_account_key"):
                self.storage_clients["gcs"] = storage.Client.from_service_account_json(
                    self.config["gcp_service_account_key"]
                )
            
            logger.info("Storage clients initialized")
            
        except Exception as e:
            logger.error(f"Storage clients initialization error: {str(e)}")
    
    def create_distributed_job(self, job_config: DistributedJob) -> str:
        """Create and register a distributed processing job"""
        try:
            # Validate job configuration
            self._validate_job_config(job_config)
            
            # Register job
            self.active_jobs[job_config.job_id] = job_config
            
            logger.info(f"Distributed job created: {job_config.job_name} (ID: {job_config.job_id})")
            return job_config.job_id
            
        except Exception as e:
            logger.error(f"Job creation failed: {str(e)}")
            raise
    
    def _validate_job_config(self, job_config: DistributedJob):
        """Validate distributed job configuration"""
        if not job_config.job_name:
            raise ValueError("Job name is required")
        
        if not job_config.input_data_sources:
            raise ValueError("At least one input data source is required")
        
        if not job_config.transformation_functions:
            raise ValueError("At least one transformation function is required")
        
        if not job_config.output_sinks:
            raise ValueError("At least one output sink is required")
        
        # Validate processing mode compatibility
        if job_config.processing_mode == ProcessingMode.GPU_ACCELERATED:
            if not self._check_gpu_availability():
                logger.warning("GPU not available, falling back to CPU processing")
                job_config.processing_mode = ProcessingMode.DISTRIBUTED
    
    def _check_gpu_availability(self) -> bool:
        """Check if GPU is available for accelerated processing"""
        try:
            # Check for CUDA
            import torch
            return torch.cuda.is_available()
        except ImportError:
            return False
        except Exception:
            return False
    
    def execute_distributed_job(self, job_id: str) -> Dict[str, Any]:
        """Execute a distributed processing job"""
        start_time = datetime.now()
        
        try:
            if job_id not in self.active_jobs:
                raise ValueError(f"Job {job_id} not found")
            
            job_config = self.active_jobs[job_id]
            job_config.status = "running"
            
            # Load input data
            input_data = self._load_input_data(job_config.input_data_sources, job_config.processing_mode)
            
            # Apply transformations
            processed_data = self._apply_distributed_transformations(
                input_data, 
                job_config.transformation_functions,
                job_config.processing_mode
            )
            
            # Save output data
            output_results = self._save_output_data(
                processed_data, 
                job_config.output_sinks,
                job_config.processing_mode
            )
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            # Update job status
            job_config.status = "completed"
            
            # Record performance metrics
            self._update_performance_metrics(job_config, execution_time, len(processed_data) if hasattr(processed_data, '__len__') else 0)
            
            result = {
                "job_id": job_id,
                "status": "success",
                "execution_time": execution_time,
                "records_processed": len(processed_data) if hasattr(processed_data, '__len__') else "unknown",
                "output_files": output_results,
                "completion_time": datetime.now().isoformat()
            }
            
            logger.info(f"Job {job_id} completed in {execution_time:.2f} seconds")
            return result
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            error_result = {
                "job_id": job_id,
                "status": "failed",
                "error": str(e),
                "execution_time": execution_time,
                "completion_time": datetime.now().isoformat()
            }
            
            if job_id in self.active_jobs:
                self.active_jobs[job_id].status = "failed"
            
            logger.error(f"Job {job_id} failed: {str(e)}")
            return error_result
    
    def _load_input_data(self, data_sources: List[str], processing_mode: ProcessingMode) -> Any:
        """Load input data from multiple sources"""
        datasets = []
        
        for source in data_sources:
            try:
                if source.startswith("s3://"):
                    data = self._load_from_s3(source, processing_mode)
                elif source.startswith("azure://"):
                    data = self._load_from_azure_blob(source, processing_mode)
                elif source.startswith("gs://"):
                    data = self._load_from_gcs(source, processing_mode)
                elif source.endswith(".parquet"):
                    data = self._load_parquet_file(source, processing_mode)
                elif source.endswith(".csv"):
                    data = self._load_csv_file(source, processing_mode)
                elif source.endswith(".json"):
                    data = self._load_json_file(source, processing_mode)
                else:
                    # Assume local file
                    data = self._load_local_file(source, processing_mode)
                
                datasets.append(data)
                
            except Exception as e:
                logger.error(f"Failed to load data from {source}: {str(e)}")
                continue
        
        # Combine datasets based on processing mode
        if processing_mode == ProcessingMode.DISTRIBUTED:
            return self._combine_distributed_datasets(datasets)
        else:
            return self._combine_local_datasets(datasets)
    
    def _load_from_s3(self, s3_path: str, processing_mode: ProcessingMode) -> Any:
        """Load data from AWS S3"""
        if "s3" not in self.storage_clients:
            raise ValueError("S3 client not configured")
        
        client = self.storage_clients["s3"]
        
        # Parse S3 path
        parts = s3_path.replace("s3://", "").split("/", 1)
        bucket = parts[0]
        key = parts[1] if len(parts) > 1 else ""
        
        if key.endswith(".parquet"):
            # Download parquet file
            obj = client.get_object(Bucket=bucket, Key=key)
            data = obj['Body'].read()
            
            if processing_mode == ProcessingMode.DISTRIBUTED and self.dask_client:
                # Use Dask for distributed processing
                import io
                return dd.read_parquet(io.BytesIO(data))
            else:
                # Use Pandas
                import io
                return pd.read_parquet(io.BytesIO(data))
        
        elif key.endswith(".csv"):
            # Process CSV with appropriate framework
            return self._process_csv_from_s3(client, bucket, key, processing_mode)
        
        else:
            raise ValueError(f"Unsupported file format: {key}")
    
    def _process_csv_from_s3(self, client, bucket: str, key: str, processing_mode: ProcessingMode) -> Any:
        """Process CSV from S3 using appropriate framework"""
        obj = client.get_object(Bucket=bucket, Key=key)
        data = obj['Body'].read()
        
        if processing_mode == ProcessingMode.DISTRIBUTED and self.dask_client:
            # Use Dask for distributed CSV processing
            import io
            return dd.read_csv(io.BytesIO(data))
        elif processing_mode == ProcessingMode.CLOUD_NATIVE:
            # Use Spark for cloud-native processing
            if self.spark_session:
                return self.spark_session.read.option("header", "true").csv(io.BytesIO(data))
            else:
                import io
                return pd.read_csv(io.BytesIO(data))
        else:
            # Use Pandas
            import io
            return pd.read_csv(io.BytesIO(data))
    
    def _load_from_azure_blob(self, azure_path: str, processing_mode: ProcessingMode) -> Any:
        """Load data from Azure Blob Storage"""
        if "azure_blob" not in self.storage_clients:
            raise ValueError("Azure Blob client not configured")
        
        client = self.storage_clients["azure_blob"]
        
        # Parse Azure path
        parts = azure_path.replace("azure://", "").split("/", 2)
        container = parts[0]
        blob_name = "/".join(parts[1:]) if len(parts) > 1 else ""
        
        container_client = client.get_container_client(container)
        blob_client = container_client.get_blob_client(blob_name)
        
        # Download and process
        downloader = blob_client.download_blob()
        data = downloader.readall()
        
        if blob_name.endswith(".parquet"):
            import io
            return pd.read_parquet(io.BytesIO(data))
        elif blob_name.endswith(".csv"):
            import io
            return pd.read_csv(io.BytesIO(data))
        else:
            return data
    
    def _load_from_gcs(self, gcs_path: str, processing_mode: ProcessingMode) -> Any:
        """Load data from Google Cloud Storage"""
        if "gcs" not in self.storage_clients:
            raise ValueError("GCS client not configured")
        
        client = self.storage_clients["gcs"]
        
        # Parse GCS path
        parts = gcs_path.replace("gs://", "").split("/", 1)
        bucket_name = parts[0]
        blob_name = parts[1] if len(parts) > 1 else ""
        
        bucket = client.bucket(bucket_name)
        blob = bucket.blob(blob_name)
        
        # Download and process
        data = blob.download_as_bytes()
        
        if blob_name.endswith(".parquet"):
            import io
            return pd.read_parquet(io.BytesIO(data))
        elif blob_name.endswith(".csv"):
            import io
            return pd.read_csv(io.BytesIO(data))
        else:
            return data
    
    def _load_parquet_file(self, file_path: str, processing_mode: ProcessingMode) -> Any:
        """Load Parquet file"""
        if processing_mode == ProcessingMode.DISTRIBUTED and self.dask_client:
            return dd.read_parquet(file_path)
        else:
            return pd.read_parquet(file_path)
    
    def _load_csv_file(self, file_path: str, processing_mode: ProcessingMode) -> Any:
        """Load CSV file"""
        if processing_mode == ProcessingMode.DISTRIBUTED and self.dask_client:
            return dd.read_csv(file_path)
        else:
            return pd.read_csv(file_path)
    
    def _load_json_file(self, file_path: str, processing_mode: ProcessingMode) -> Any:
        """Load JSON file"""
        if processing_mode == ProcessingMode.DISTRIBUTED and self.dask_client:
            return dd.read_json(file_path)
        else:
            return pd.read_json(file_path)
    
    def _load_local_file(self, file_path: str, processing_mode: ProcessingMode) -> Any:
        """Load local file with appropriate framework"""
        file_path = Path(file_path)
        
        if file_path.suffix == ".parquet":
            return self._load_parquet_file(str(file_path), processing_mode)
        elif file_path.suffix == ".csv":
            return self._load_csv_file(str(file_path), processing_mode)
        elif file_path.suffix == ".json":
            return self._load_json_file(str(file_path), processing_mode)
        else:
            raise ValueError(f"Unsupported file format: {file_path.suffix}")
    
    def _combine_distributed_datasets(self, datasets: List[Any]) -> Any:
        """Combine datasets for distributed processing"""
        if not datasets:
            return None
        
        if len(datasets) == 1:
            return datasets[0]
        
        # Use Dask if available
        if self.dask_client and any(isinstance(data, (dd.DataFrame, dd.Series)) for data in datasets):
            return dd.concat([data for data in datasets if hasattr(data, 'append')])
        
        # Fallback to local combination
        return self._combine_local_datasets(datasets)
    
    def _combine_local_datasets(self, datasets: List[Any]) -> Any:
        """Combine datasets for local processing"""
        if not datasets:
            return None
        
        if len(datasets) == 1:
            return datasets[0]
        
        # Combine Pandas DataFrames
        if all(isinstance(data, pd.DataFrame) for data in datasets):
            return pd.concat(datasets, ignore_index=True)
        
        # Combine lists
        if all(isinstance(data, list) for data in datasets):
            result = []
            for dataset in datasets:
                result.extend(dataset)
            return result
        
        return datasets  # Return list if different types
    
    def _apply_distributed_transformations(self, data: Any, transformations: List[Callable], processing_mode: ProcessingMode) -> Any:
        """Apply transformations in distributed manner"""
        current_data = data
        
        for i, transform_func in enumerate(transformations):
            try:
                if processing_mode == ProcessingMode.DISTRIBUTED:
                    current_data = self._apply_distributed_transform(current_data, transform_func)
                elif processing_mode == ProcessingMode.GPU_ACCELERATED:
                    current_data = self._apply_gpu_accelerated_transform(current_data, transform_func)
                elif processing_mode == ProcessingMode.CLOUD_NATIVE:
                    current_data = self._apply_cloud_native_transform(current_data, transform_func)
                else:
                    current_data = self._apply_local_transform(current_data, transform_func)
                
                logger.debug(f"Applied transformation {i+1}/{len(transformations)}")
                
            except Exception as e:
                logger.error(f"Transformation {i+1} failed: {str(e)}")
                raise
        
        return current_data
    
    def _apply_distributed_transform(self, data: Any, transform_func: Callable) -> Any:
        """Apply transformation using distributed computing"""
        if isinstance(data, dd.DataFrame):
            # Use Dask for DataFrame transformations
            if hasattr(transform_func, '__call__'):
                return data.map_partitions(transform_func)
            else:
                return transform_func(data)
        
        elif isinstance(data, db.Bag):
            # Use Dask Bag for list-like transformations
            return data.map(transform_func)
        
        elif isinstance(data, list):
            # Use Dask Bag for list transformations
            dask_bag = db.from_sequence(data)
            return dask_bag.map(transform_func).compute()
        
        else:
            # Fallback to local transformation
            return transform_func(data)
    
    def _apply_gpu_accelerated_transform(self, data: Any, transform_func: Callable) -> Any:
        """Apply GPU-accelerated transformation"""
        try:
            import torch
            import cupy as cp
            
            # Convert to GPU arrays if possible
            if isinstance(data, pd.DataFrame):
                numeric_columns = data.select_dtypes(include=[np.number]).columns
                if len(numeric_columns) > 0:
                    # Create GPU arrays for numeric data
                    gpu_arrays = {}
                    for col in numeric_columns:
                        gpu_arrays[col] = cp.asarray(data[col].values)
                    
                    # Apply GPU-accelerated transformation
                    # This is a simplified example - actual implementation would be more complex
                    for col in numeric_columns:
                        # Example: GPU-accelerated statistical transformation
                        gpu_arrays[col] = cp.sqrt(gpu_arrays[col])  # Square root transformation
                    
                    # Convert back to CPU and update DataFrame
                    for col in numeric_columns:
                        data[col] = cp.asnumpy(gpu_arrays[col])
                    
                    return data
            
            # Fallback to standard transformation
            return transform_func(data)
            
        except Exception as e:
            logger.warning(f"GPU acceleration failed, falling back to CPU: {str(e)}")
            return self._apply_local_transform(data, transform_func)
    
    def _apply_cloud_native_transform(self, data: Any, transform_func: Callable) -> Any:
        """Apply cloud-native transformation (Spark)"""
        if self.spark_session and hasattr(data, 'write'):
            # Use Spark DataFrame operations
            if hasattr(transform_func, 'spark_op'):
                return transform_func.spark_op(data)
            else:
                return transform_func(data)
        else:
            # Fallback to local transformation
            return transform_func(data)
    
    def _apply_local_transform(self, data: Any, transform_func: Callable) -> Any:
        """Apply local transformation"""
        if isinstance(data, pd.DataFrame):
            return transform_func(data)
        elif isinstance(data, list):
            return [transform_func(item) for item in data]
        else:
            return transform_func(data)
    
    def _save_output_data(self, data: Any, output_sinks: List[str], processing_mode: ProcessingMode) -> List[str]:
        """Save processed data to output sinks"""
        saved_files = []
        
        for sink in output_sinks:
            try:
                if sink.startswith("s3://"):
                    file_path = self._save_to_s3(data, sink, processing_mode)
                elif sink.startswith("azure://"):
                    file_path = self._save_to_azure_blob(data, sink, processing_mode)
                elif sink.startswith("gs://"):
                    file_path = self._save_to_gcs(data, sink, processing_mode)
                else:
                    file_path = self._save_to_local(data, sink, processing_mode)
                
                saved_files.append(file_path)
                logger.info(f"Data saved to: {file_path}")
                
            except Exception as e:
                logger.error(f"Failed to save data to {sink}: {str(e)}")
                continue
        
        return saved_files
    
    def _save_to_s3(self, data: Any, s3_path: str, processing_mode: ProcessingMode) -> str:
        """Save data to AWS S3"""
        if "s3" not in self.storage_clients:
            raise ValueError("S3 client not configured")
        
        client = self.storage_clients["s3"]
        
        # Parse S3 path
        parts = s3_path.replace("s3://", "").split("/", 1)
        bucket = parts[0]
        key = parts[1] if len(parts) > 1 else ""
        
        # Determine file format and save
        if isinstance(data, pd.DataFrame):
            if key.endswith(".parquet"):
                # Save as Parquet
                buffer = pa.BufferOutputStream()
                pq.write_table(pa.Table.from_pandas(data), buffer)
                client.put_object(Bucket=bucket, Key=key, Body=buffer.getvalue().to_pybytes())
            elif key.endswith(".csv"):
                # Save as CSV
                csv_buffer = data.to_csv(index=False).encode('utf-8')
                client.put_object(Bucket=bucket, Key=key, Body=csv_buffer)
            else:
                raise ValueError(f"Unsupported output format: {key}")
        
        return s3_path
    
    def _save_to_azure_blob(self, data: Any, azure_path: str, processing_mode: ProcessingMode) -> str:
        """Save data to Azure Blob Storage"""
        if "azure_blob" not in self.storage_clients:
            raise ValueError("Azure Blob client not configured")
        
        client = self.storage_clients["azure_blob"]
        
        # Parse Azure path
        parts = azure_path.replace("azure://", "").split("/", 2)
        container = parts[0]
        blob_name = "/".join(parts[1:]) if len(parts) > 1 else ""
        
        container_client = client.get_container_client(container)
        
        # Save data
        if isinstance(data, pd.DataFrame):
            if blob_name.endswith(".parquet"):
                buffer = pa.BufferOutputStream()
                pq.write_table(pa.Table.from_pandas(data), buffer)
                container_client.upload_blob(blob_name, buffer.getvalue().to_pybytes(), overwrite=True)
            elif blob_name.endswith(".csv"):
                csv_data = data.to_csv(index=False)
                container_client.upload_blob(blob_name, csv_data, overwrite=True)
        
        return azure_path
    
    def _save_to_gcs(self, data: Any, gcs_path: str, processing_mode: ProcessingMode) -> str:
        """Save data to Google Cloud Storage"""
        if "gcs" not in self.storage_clients:
            raise ValueError("GCS client not configured")
        
        client = self.storage_clients["gcs"]
        
        # Parse GCS path
        parts = gcs_path.replace("gs://", "").split("/", 1)
        bucket_name = parts[0]
        blob_name = parts[1] if len(parts) > 1 else ""
        
        bucket = client.bucket(bucket_name)
        blob = bucket.blob(blob_name)
        
        # Save data
        if isinstance(data, pd.DataFrame):
            if blob_name.endswith(".parquet"):
                buffer = pa.BufferOutputStream()
                pq.write_table(pa.Table.from_pandas(data), buffer)
                blob.upload_from_string(buffer.getvalue().to_pybytes())
            elif blob_name.endswith(".csv"):
                csv_data = data.to_csv(index=False)
                blob.upload_from_string(csv_data)
        
        return gcs_path
    
    def _save_to_local(self, data: Any, file_path: str, processing_mode: ProcessingMode) -> str:
        """Save data to local storage"""
        file_path = Path(file_path)
        file_path.parent.mkdir(parents=True, exist_ok=True)
        
        if isinstance(data, pd.DataFrame):
            if file_path.suffix == ".parquet":
                data.to_parquet(file_path, index=False)
            elif file_path.suffix == ".csv":
                data.to_csv(file_path, index=False)
            elif file_path.suffix == ".json":
                data.to_json(file_path, orient='records')
            else:
                raise ValueError(f"Unsupported output format: {file_path.suffix}")
        
        return str(file_path)
    
    def _update_performance_metrics(self, job_config: DistributedJob, execution_time: float, records_processed: int):
        """Update performance metrics"""
        self.performance_metrics["total_jobs_processed"] += 1
        
        # Calculate data size (simplified)
        estimated_size_mb = records_processed * 0.001  # Rough estimate
        self.performance_metrics["total_data_processed_gb"] += estimated_size_mb / 1024
        
        # Update average job time
        total_jobs = self.performance_metrics["total_jobs_processed"]
        current_avg = self.performance_metrics["average_job_time"]
        self.performance_metrics["average_job_time"] = ((current_avg * (total_jobs - 1)) + execution_time) / total_jobs
        
        # Log performance data
        self.job_history.append({
            "job_id": job_config.job_id,
            "job_name": job_config.job_name,
            "execution_time": execution_time,
            "records_processed": records_processed,
            "processing_mode": job_config.processing_mode.value,
            "timestamp": datetime.now().isoformat()
        })
    
    def manage_data_lake_tier(self, data_lake_object: DataLakeObject, target_tier: DataLakeTier) -> bool:
        """Move data lake object to different tier with appropriate transformations"""
        try:
            logger.info(f"Moving {data_lake_object.key} from {data_lake_object.tier} to {target_tier}")
            
            # Apply tier-specific transformations
            if target_tier == DataLakeTier.BRONZE:
                # Basic data validation and formatting
                processed_data = self._apply_bronze_transformations(data_lake_object)
            
            elif target_tier == DataLakeTier.SILVER:
                # Data cleaning and standardization
                processed_data = self._apply_silver_transformations(data_lake_object)
            
            elif target_tier == DataLakeTier.GOLD:
                # Business logic and aggregations
                processed_data = self._apply_gold_transformations(data_lake_object)
            
            elif target_tier == DataLakeTier.PLATINUM:
                # Advanced analytics and ML features
                processed_data = self._apply_platinum_transformations(data_lake_object)
            
            else:
                processed_data = self._load_data_lake_object(data_lake_object)
            
            # Save to new tier
            new_path = f"{self.data_lake_config[target_tier.value]}/{data_lake_object.key}"
            self._save_to_data_lake(processed_data, new_path, target_tier)
            
            # Update object metadata
            data_lake_object.tier = target_tier
            data_lake_object.last_accessed = datetime.now()
            
            logger.info(f"Successfully moved {data_lake_object.key} to {target_tier.value} tier")
            return True
            
        except Exception as e:
            logger.error(f"Data lake tier management failed: {str(e)}")
            return False
    
    def _load_data_lake_object(self, data_lake_object: DataLakeObject) -> Any:
        """Load data from data lake object"""
        # Implementation would load from specific cloud storage
        # This is a simplified placeholder
        return pd.DataFrame()
    
    def _save_to_data_lake(self, data: Any, path: str, tier: DataLakeTier):
        """Save processed data to data lake"""
        # Implementation would save to appropriate cloud storage tier
        # This is a simplified placeholder
        pass
    
    def _apply_bronze_transformations(self, data_lake_object: DataLakeObject) -> Any:
        """Apply bronze tier transformations (basic validation)"""
        # Load raw data
        raw_data = self._load_data_lake_object(data_lake_object)
        
        if isinstance(raw_data, pd.DataFrame):
            # Basic data validation
            # Remove completely empty rows
            clean_data = raw_data.dropna(how='all')
            
            # Basic type conversion
            for col in clean_data.columns:
                if clean_data[col].dtype == 'object':
                    # Try to convert to numeric if possible
                    try:
                        clean_data[col] = pd.to_numeric(clean_data[col], errors='ignore')
                    except:
                        pass
            
            return clean_data
        
        return raw_data
    
    def _apply_silver_transformations(self, data_lake_object: DataLakeObject) -> Any:
        """Apply silver tier transformations (data cleaning and standardization)"""
        bronze_data = self._apply_bronze_transformations(data_lake_object)
        
        if isinstance(bronze_data, pd.DataFrame):
            # Data cleaning
            clean_data = bronze_data.copy()
            
            # Handle missing values
            for col in clean_data.columns:
                if clean_data[col].dtype in ['object']:
                    clean_data[col] = clean_data[col].fillna('Unknown')
                elif clean_data[col].dtype in ['int64', 'float64']:
                    clean_data[col] = clean_data[col].fillna(clean_data[col].median())
            
            # Standardize text columns
            for col in clean_data.select_dtypes(include=['object']).columns:
                clean_data[col] = clean_data[col].str.strip().str.title()
            
            # Remove duplicates
            clean_data = clean_data.drop_duplicates()
            
            return clean_data
        
        return bronze_data
    
    def _apply_gold_transformations(self, data_lake_object: DataLakeObject) -> Any:
        """Apply gold tier transformations (business logic and aggregations)"""
        silver_data = self._apply_silver_transformations(data_lake_object)
        
        if isinstance(silver_data, pd.DataFrame):
            # Apply business logic
            gold_data = silver_data.copy()
            
            # Add calculated columns based on business rules
            numeric_cols = gold_data.select_dtypes(include=[np.number]).columns
            if len(numeric_cols) > 1:
                # Example: Calculate ratios or derived metrics
                first_numeric = numeric_cols[0]
                second_numeric = numeric_cols[1] if len(numeric_cols) > 1 else numeric_cols[0]
                gold_data[f'ratio_{first_numeric}_{second_numeric}'] = (
                    gold_data[first_numeric] / gold_data[second_numeric].replace(0, 1)
                )
            
            return gold_data
        
        return silver_data
    
    def _apply_platinum_transformations(self, data_lake_object: DataLakeObject) -> Any:
        """Apply platinum tier transformations (advanced analytics and ML features)"""
        gold_data = self._apply_gold_transformations(data_lake_object)
        
        if isinstance(gold_data, pd.DataFrame):
            platinum_data = gold_data.copy()
            
            # Add advanced features
            numeric_cols = platinum_data.select_dtypes(include=[np.number]).columns
            
            # Example ML features
            if len(numeric_cols) > 2:
                # Rolling statistics
                first_numeric = numeric_cols[0]
                platinum_data[f'{first_numeric}_rolling_mean'] = platinum_data[first_numeric].rolling(window=3).mean()
                platinum_data[f'{first_numeric}_rolling_std'] = platinum_data[first_numeric].rolling(window=3).std()
                
                # Binned features
                platinum_data[f'{first_numeric}_binned'] = pd.cut(
                    platinum_data[first_numeric], 
                    bins=5, 
                    labels=['Very_Low', 'Low', 'Medium', 'High', 'Very_High']
                )
            
            return platinum_data
        
        return gold_data
    
    def get_performance_analytics(self) -> Dict[str, Any]:
        """Get performance analytics and recommendations"""
        return {
            "performance_metrics": self.performance_metrics,
            "recent_jobs": self.job_history[-10:] if self.job_history else [],
            "recommendations": self._generate_performance_recommendations()
        }
    
    def _generate_performance_recommendations(self) -> List[str]:
        """Generate performance optimization recommendations"""
        recommendations = []
        
        # Analyze job history
        if self.job_history:
            recent_jobs = self.job_history[-20:]  # Last 20 jobs
            
            # Check for slow jobs
            avg_time = np.mean([job["execution_time"] for job in recent_jobs])
            slow_jobs = [job for job in recent_jobs if job["execution_time"] > avg_time * 2]
            
            if slow_jobs:
                recommendations.append(f"Consider optimizing {len(slow_jobs)} slow-running jobs")
            
            # Check for GPU utilization
            gpu_jobs = [job for job in recent_jobs if job["processing_mode"] == "gpu_accelerated"]
            if gpu_jobs:
                recommendations.append("GPU acceleration is being used effectively")
            
            # Check data volume trends
            total_records = sum(job["records_processed"] for job in recent_jobs)
            if total_records > 1000000:  # 1M+ records
                recommendations.append("Consider using distributed processing for large datasets")
        
        if not recommendations:
            recommendations.append("Performance metrics look good")
        
        return recommendations

if __name__ == "__main__":
    # Example usage
    config = {
        "aws_access_key_id": "your_key",
        "aws_secret_access_key": "your_secret",
        "aws_region": "us-east-1"
    }
    
    engine = DistributedAnalyticsEngine(config)
    
    # Create a distributed job
    job_config = DistributedJob(
        job_id="data_processing_001",
        job_name="Sales Data Processing",
        processing_mode=ProcessingMode.DISTRIBUTED,
        input_data_sources=["s3://my-bucket/raw/sales_data.parquet"],
        transformation_functions=[
            lambda df: df.dropna(),
            lambda df: df.assign(total_amount=df['quantity'] * df['price']),
            lambda df: df.groupby('region')['total_amount'].sum().reset_index()
        ],
        output_sinks=["s3://my-bucket/processed/sales_summary.parquet"]
    )
    
    try:
        job_id = engine.create_distributed_job(job_config)
        result = engine.execute_distributed_job(job_id)
        print(f"Job result: {json.dumps(result, indent=2)}")
        
        # Get performance analytics
        analytics = engine.get_performance_analytics()
        print(f"Performance analytics: {json.dumps(analytics, indent=2)}")
        
    except Exception as e:
        print(f"Error: {str(e)}")