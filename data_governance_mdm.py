"""
PowerPy Phase 5: Data Governance & Master Data Management System
Advanced data governance, lineage tracking, quality management, and MDM
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Optional, Tuple, Any, Union
from datetime import datetime, timedelta
from enum import Enum
import json
import hashlib
import logging
from dataclasses import dataclass, field
import sqlite3
from pathlib import Path
import pydantic
from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, relationship
import great_expectations as gx
from great_expectations.data_context import get_context
import spacy
import re

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

Base = declarative_base()

class DataQualityScore(Enum):
    EXCELLENT = "excellent"
    GOOD = "good"
    FAIR = "fair"
    POOR = "poor"
    CRITICAL = "critical"

class DataClassification(Enum):
    PUBLIC = "public"
    INTERNAL = "internal"
    CONFIDENTIAL = "confidential"
    RESTRICTED = "restricted"
    TOP_SECRET = "top_secret"

class MasterDataStatus(Enum):
    ACTIVE = "active"
    INACTIVE = "inactive"
    PENDING = "pending"
    MERGED = "merged"
    DUPLICATE = "duplicate"

@dataclass
class DataLineage:
    """Data lineage tracking for dependencies and transformations"""
    source_system: str
    source_table: str
    transformation_rules: List[str]
    target_table: str
    created_by: str
    created_at: datetime
    last_updated: datetime
    dependencies: List[str] = field(default_factory=list)

@dataclass
class DataQualityRule:
    """Data quality validation rules"""
    rule_id: str
    rule_name: str
    rule_type: str  # completeness, uniqueness, validity, consistency
    table_name: str
    column_name: str
    rule_definition: Dict
    severity: str  # critical, high, medium, low
    created_by: str
    created_at: datetime

@dataclass
class MasterDataRecord:
    """Master data record structure"""
    record_id: str
    entity_type: str  # customer, product, employee, etc.
    business_key: str
    attributes: Dict[str, Any]
    data_quality_score: DataQualityScore
    classification: DataClassification
    status: MasterDataStatus
    source_systems: List[str]
    created_at: datetime
    updated_at: datetime
    created_by: str

class DataGovernanceEngine:
    """Main data governance and MDM engine"""
    
    def __init__(self, storage_path: str = "data_governance"):
        self.storage_path = Path(storage_path)
        self.storage_path.mkdir(exist_ok=True)
        
        # Initialize database
        self.db_path = self.storage_path / "governance.db"
        self.engine = create_engine(f"sqlite:///{self.db_path}")
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=self.engine)
        
        # Initialize Great Expectations
        self.ge_context = get_context()
        
        # Initialize NLP for data profiling
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model not found. Install with: python -m spacy download en_core_web_sm")
            self.nlp = None
        
        logger.info("Data Governance Engine initialized")
    
    def create_data_lineage(self, lineage: DataLineage) -> str:
        """Create and track data lineage"""
        session = self.SessionLocal()
        try:
            lineage_id = hashlib.md5(
                f"{lineage.source_system}{lineage.source_table}{lineage.target_table}".encode()
            ).hexdigest()[:12]
            
            lineage_dict = {
                "lineage_id": lineage_id,
                "source_system": lineage.source_system,
                "source_table": lineage.source_table,
                "transformation_rules": json.dumps(lineage.transformation_rules),
                "target_table": lineage.target_table,
                "created_by": lineage.created_by,
                "created_at": lineage.created_at.isoformat(),
                "last_updated": lineage.last_updated.isoformat(),
                "dependencies": json.dumps(lineage.dependencies)
            }
            
            # Store lineage information
            with session:
                session.execute(
                    """
                    INSERT OR REPLACE INTO data_lineage 
                    (lineage_id, source_system, source_table, transformation_rules, 
                     target_table, created_by, created_at, last_updated, dependencies)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    tuple(lineage_dict.values())
                )
            
            logger.info(f"Data lineage created: {lineage_id}")
            return lineage_id
            
        finally:
            session.close()
    
    def get_data_lineage(self, table_name: str) -> List[DataLineage]:
        """Get complete data lineage for a table"""
        session = self.SessionLocal()
        try:
            with session:
                results = session.execute(
                    "SELECT * FROM data_lineage WHERE target_table = ? OR source_table = ?",
                    (table_name, table_name)
                ).fetchall()
                
                lineage_list = []
                for row in results:
                    lineage = DataLineage(
                        source_system=row[1],
                        source_table=row[2],
                        transformation_rules=json.loads(row[3]) if row[3] else [],
                        target_table=row[4],
                        created_by=row[5],
                        created_at=datetime.fromisoformat(row[6]),
                        last_updated=datetime.fromisoformat(row[7]),
                        dependencies=json.loads(row[8]) if row[8] else []
                    )
                    lineage_list.append(lineage)
                
                return lineage_list
                
        finally:
            session.close()
    
    def create_data_quality_rule(self, rule: DataQualityRule) -> str:
        """Create data quality validation rule"""
        session = self.SessionLocal()
        try:
            rule_dict = {
                "rule_id": rule.rule_id,
                "rule_name": rule.rule_name,
                "rule_type": rule.rule_type,
                "table_name": rule.table_name,
                "column_name": rule.column_name,
                "rule_definition": json.dumps(rule.rule_definition),
                "severity": rule.severity,
                "created_by": rule.created_by,
                "created_at": rule.created_at.isoformat()
            }
            
            with session.execute(
                """
                INSERT OR REPLACE INTO data_quality_rules 
                (rule_id, rule_name, rule_type, table_name, column_name, 
                 rule_definition, severity, created_by, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                tuple(rule_dict.values())
            ):
                pass
            
            logger.info(f"Data quality rule created: {rule.rule_id}")
            return rule.rule_id
            
        finally:
            session.close()
    
    def validate_data_quality(self, df: pd.DataFrame, table_name: str) -> Dict[str, Any]:
        """Comprehensive data quality validation using Great Expectations"""
        validation_results = {
            "table_name": table_name,
            "validation_timestamp": datetime.now().isoformat(),
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "validation_results": [],
            "overall_score": 0.0,
            "critical_issues": [],
            "recommendations": []
        }
        
        try:
            # Create Great Expectations dataset
            ge_df = gx.from_pandas(df)
            
            # Run basic validations
            validations = [
                ("expect_table_row_count_to_be_between", {"min_value": 1}),
                ("expect_table_columns_to_match_ordered_list", {
                    "column_list": list(df.columns)
                }),
                ("expect_column_values_to_not_be_null", {"column": df.columns[0] if len(df.columns) > 0 else None}),
                ("expect_column_values_to_be_unique", {"column": df.columns[0] if len(df.columns) > 0 else None})
            ]
            
            # Add column-specific validations
            for column in df.columns:
                if df[column].dtype in ['object', 'string']:
                    validations.extend([
                        (f"expect_column_values_to_not_be_null", {"column": column}),
                        (f"expect_column_values_to_match_regex", {
                            "column": column,
                            "regex": ".*" if df[column].dtype == 'object' else r"^[0-9\.\-]+$"
                        })
                    ])
                elif df[column].dtype in ['int64', 'float64']:
                    validations.extend([
                        (f"expect_column_values_to_not_be_null", {"column": column}),
                        (f"expect_column_values_to_be_between", {
                            "column": column,
                            "min_value": float(df[column].min()) if not df[column].empty else 0,
                            "max_value": float(df[column].max()) if not df[column].empty else 0
                        })
                    ])
            
            # Execute validations
            total_checks = 0
            passed_checks = 0
            
            for validation_func, kwargs in validations:
                if validation_func == "expect_column_values_to_match_regex" and kwargs.get("column") and df[kwargs["column"]].dtype != 'object':
                    continue
                if validation_func == "expect_column_values_to_be_between" and kwargs.get("column") and df[kwargs["column"]].dtype not in ['int64', 'float64']:
                    continue
                
                try:
                    if hasattr(ge_df, validation_func):
                        result = getattr(ge_df, validation_func)(**kwargs)
                        validation_results["validation_results"].append({
                            "check": validation_func,
                            "column": kwargs.get("column", "table_level"),
                            "status": "passed" if result.success else "failed",
                            "details": str(result) if hasattr(result, 'result') else str(result.success)
                        })
                        
                        total_checks += 1
                        if result.success:
                            passed_checks += 1
                    
                except Exception as e:
                    logger.warning(f"Validation error for {validation_func}: {str(e)}")
                    validation_results["validation_results"].append({
                        "check": validation_func,
                        "column": kwargs.get("column", "table_level"),
                        "status": "error",
                        "details": str(e)
                    })
            
            # Calculate overall score
            validation_results["overall_score"] = (passed_checks / total_checks * 100) if total_checks > 0 else 0
            
            # Generate recommendations
            validation_results["recommendations"] = self._generate_quality_recommendations(validation_results)
            
        except Exception as e:
            logger.error(f"Data quality validation error: {str(e)}")
            validation_results["error"] = str(e)
        
        return validation_results
    
    def _generate_quality_recommendations(self, validation_results: Dict) -> List[str]:
        """Generate data quality improvement recommendations"""
        recommendations = []
        
        if validation_results["overall_score"] < 70:
            recommendations.append("Overall data quality is poor. Review and implement comprehensive data validation rules.")
        
        for result in validation_results["validation_results"]:
            if result["status"] == "failed":
                if "null" in result["check"].lower():
                    recommendations.append(f"Address null values in column: {result['column']}")
                elif "unique" in result["check"].lower():
                    recommendations.append(f"Address duplicate values in column: {result['column']}")
                elif "regex" in result["check"].lower():
                    recommendations.append(f"Improve data format consistency in column: {result['column']}")
                elif "between" in result["check"].lower():
                    recommendations.append(f"Review value ranges in column: {result['column']}")
        
        return recommendations
    
    def create_master_data_record(self, record: MasterDataRecord) -> str:
        """Create master data record with governance policies"""
        session = self.SessionLocal()
        try:
            # Calculate data quality score
            quality_score = self._calculate_master_data_quality(record)
            
            record_dict = {
                "record_id": record.record_id,
                "entity_type": record.entity_type,
                "business_key": record.business_key,
                "attributes": json.dumps(record.attributes),
                "quality_score": quality_score.value,
                "classification": record.classification.value,
                "status": record.status.value,
                "source_systems": json.dumps(record.source_systems),
                "created_at": record.created_at.isoformat(),
                "updated_at": record.updated_at.isoformat(),
                "created_by": record.created_by
            }
            
            with session.execute(
                """
                INSERT OR REPLACE INTO master_data_records 
                (record_id, entity_type, business_key, attributes, quality_score, 
                 classification, status, source_systems, created_at, updated_at, created_by)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                tuple(record_dict.values())
            ):
                pass
            
            logger.info(f"Master data record created: {record.record_id}")
            return record.record_id
            
        finally:
            session.close()
    
    def _calculate_master_data_quality(self, record: MasterDataRecord) -> DataQualityScore:
        """Calculate master data quality score"""
        score = 0
        max_score = 100
        
        # Check completeness
        required_attributes = ["name", "email", "status"]
        completeness = sum(1 for attr in required_attributes if record.attributes.get(attr))
        score += (completeness / len(required_attributes)) * 40
        
        # Check uniqueness (simplified)
        if len(record.attributes.get("name", "")) > 0:
            score += 20
        
        # Check validity
        email = record.attributes.get("email", "")
        if email and "@" in email and "." in email:
            score += 20
        
        # Check consistency
        status = record.attributes.get("status", "")
        if status in ["active", "inactive", "pending"]:
            score += 20
        
        # Convert to enum
        if score >= 90:
            return DataQualityScore.EXCELLENT
        elif score >= 75:
            return DataQualityScore.GOOD
        elif score >= 60:
            return DataQualityScore.FAIR
        elif score >= 40:
            return DataQualityScore.POOR
        else:
            return DataQualityScore.CRITICAL
    
    def get_master_data(self, entity_type: str, filters: Dict = None) -> List[MasterDataRecord]:
        """Retrieve master data records with filtering"""
        session = self.SessionLocal()
        try:
            query = "SELECT * FROM master_data_records WHERE entity_type = ?"
            params = [entity_type]
            
            if filters:
                for key, value in filters.items():
                    query += f" AND attributes LIKE ?"
                    params.append(f"%{key}%{value}%")
            
            results = session.execute(query, params).fetchall()
            
            records = []
            for row in results:
                record = MasterDataRecord(
                    record_id=row[1],
                    entity_type=row[2],
                    business_key=row[3],
                    attributes=json.loads(row[4]) if row[4] else {},
                    data_quality_score=DataQualityScore(row[5]),
                    classification=DataClassification(row[6]),
                    status=MasterDataStatus(row[7]),
                    source_systems=json.loads(row[8]) if row[8] else [],
                    created_at=datetime.fromisoformat(row[9]),
                    updated_at=datetime.fromisoformat(row[10]),
                    created_by=row[11]
                )
                records.append(record)
            
            return records
            
        finally:
            session.close()
    
    def merge_master_data(self, primary_record_id: str, duplicate_record_ids: List[str]) -> str:
        """Merge duplicate master data records"""
        session = self.SessionLocal()
        try:
            # Get all records to merge
            records = session.execute(
                "SELECT * FROM master_data_records WHERE record_id IN (?)",
                tuple([primary_record_id] + duplicate_record_ids)
            ).fetchall()
            
            if len(records) < 2:
                raise ValueError("Need at least 2 records to merge")
            
            # Merge attributes (primary takes precedence)
            primary_record = None
            duplicate_records = []
            
            for record in records:
                if record[1] == primary_record_id:
                    primary_record = json.loads(record[4]) if record[4] else {}
                else:
                    duplicate_records.append(json.loads(record[4]) if record[4] else {})
            
            # Simple merge strategy: primary record attributes + non-null from duplicates
            for duplicate in duplicate_records:
                for key, value in duplicate.items():
                    if key not in primary_record or primary_record[key] is None:
                        primary_record[key] = value
            
            # Update primary record
            merged_attributes = json.dumps(primary_record)
            session.execute(
                "UPDATE master_data_records SET attributes = ?, status = 'merged', updated_at = ? WHERE record_id = ?",
                (merged_attributes, datetime.now().isoformat(), primary_record_id)
            )
            
            # Mark duplicates as merged
            for duplicate_id in duplicate_record_ids:
                session.execute(
                    "UPDATE master_data_records SET status = 'merged', updated_at = ? WHERE record_id = ?",
                    (datetime.now().isoformat(), duplicate_id)
                )
            
            logger.info(f"Master data merged: {primary_record_id} with {duplicate_record_ids}")
            return primary_record_id
            
        finally:
            session.close()
    
    def profile_data(self, df: pd.DataFrame) -> Dict[str, Any]:
        """Comprehensive data profiling using NLP and statistical analysis"""
        profile = {
            "total_rows": len(df),
            "total_columns": len(df.columns),
            "columns": {},
            "data_types": {},
            "statistics": {},
            "text_analysis": {},
            "data_classification": {},
            "privacy_risk": {}
        }
        
        try:
            for column in df.columns:
                col_data = df[column]
                
                # Basic statistics
                if col_data.dtype in ['int64', 'float64']:
                    profile["columns"][column] = {
                        "data_type": str(col_data.dtype),
                        "null_count": col_data.isnull().sum(),
                        "null_percentage": (col_data.isnull().sum() / len(col_data)) * 100,
                        "unique_count": col_data.nunique(),
                        "min_value": col_data.min(),
                        "max_value": col_data.max(),
                        "mean": col_data.mean(),
                        "median": col_data.median(),
                        "std": col_data.std()
                    }
                else:
                    profile["columns"][column] = {
                        "data_type": str(col_data.dtype),
                        "null_count": col_data.isnull().sum(),
                        "null_percentage": (col_data.isnull().sum() / len(col_data)) * 100,
                        "unique_count": col_data.nunique(),
                        "most_frequent": col_data.mode().iloc[0] if not col_data.mode().empty else None,
                        "avg_length": col_data.astype(str).str.len().mean()
                    }
                
                # Text analysis for string columns
                if col_data.dtype == 'object':
                    text_data = ' '.join(col_data.dropna().astype(str))
                    if self.nlp and text_data.strip():
                        doc = self.nlp(text_data[:1000000])  # Limit for performance
                        entities = [ent.text for ent in doc.ents]
                        profile["text_analysis"][column] = {
                            "entities": list(set(entities)),
                            "entity_count": len(set(entities))
                        }
                
                # Data classification suggestions
                classification = self._suggest_data_classification(col_data, column)
                profile["data_classification"][column] = classification
                
                # Privacy risk assessment
                privacy_risk = self._assess_privacy_risk(col_data, column)
                profile["privacy_risk"][column] = privacy_risk
            
            logger.info(f"Data profiling completed for {len(df.columns)} columns")
            return profile
            
        except Exception as e:
            logger.error(f"Data profiling error: {str(e)}")
            return {"error": str(e)}
    
    def _suggest_data_classification(self, col_data: pd.Series, column_name: str) -> str:
        """Suggest data classification based on column name and content"""
        column_lower = column_name.lower()
        
        # Check for sensitive data patterns
        sensitive_patterns = {
            'ssn': 'restricted',
            'social': 'restricted',
            'password': 'top_secret',
            'credit': 'restricted',
            'card': 'confidential',
            'phone': 'confidential',
            'email': 'internal',
            'name': 'internal',
            'address': 'internal',
            'salary': 'confidential'
        }
        
        for pattern, classification in sensitive_patterns.items():
            if pattern in column_lower:
                return classification
        
        # Default classification based on data type
        if col_data.dtype == 'object':
            return 'internal'
        else:
            return 'public'
    
    def _assess_privacy_risk(self, col_data: pd.Series, column_name: str) -> Dict[str, Any]:
        """Assess privacy risk for a column"""
        risk_level = "low"
        risk_factors = []
        
        column_lower = column_name.lower()
        
        # Check for PII indicators
        pii_indicators = ['email', 'phone', 'ssn', 'credit', 'name', 'address']
        if any(indicator in column_lower for indicator in pii_indicators):
            risk_level = "high"
            risk_factors.append("Contains personally identifiable information")
        
        # Check for unique identifiers
        if col_data.nunique() / len(col_data) > 0.9:
            risk_level = "medium"
            risk_factors.append("High cardinality may indicate unique identifiers")
        
        # Check for free text
        if col_data.dtype == 'object' and col_data.astype(str).str.len().mean() > 50:
            risk_level = "medium"
            risk_factors.append("Free text content increases privacy risk")
        
        return {
            "risk_level": risk_level,
            "risk_factors": risk_factors,
            "recommendations": self._get_privacy_recommendations(risk_level)
        }
    
    def _get_privacy_recommendations(self, risk_level: str) -> List[str]:
        """Get privacy protection recommendations"""
        recommendations = {
            "high": [
                "Implement data encryption at rest and in transit",
                "Apply access controls and audit logging",
                "Consider data anonymization or pseudonymization",
                "Implement data retention policies"
            ],
            "medium": [
                "Monitor access patterns",
                "Implement data loss prevention",
                "Regular privacy impact assessments"
            ],
            "low": [
                "Standard security practices",
                "Regular data quality monitoring"
            ]
        }
        
        return recommendations.get(risk_level, [])
    
    def create_governance_policy(self, policy_name: str, policy_rules: Dict, created_by: str) -> str:
        """Create data governance policy"""
        policy_id = hashlib.md5(f"{policy_name}{datetime.now()}".encode()).hexdigest()[:12]
        
        session = self.SessionLocal()
        try:
            session.execute(
                """
                INSERT INTO governance_policies 
                (policy_id, policy_name, policy_rules, created_by, created_at, is_active)
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (
                    policy_id, 
                    policy_name, 
                    json.dumps(policy_rules), 
                    created_by, 
                    datetime.now().isoformat(), 
                    True
                )
            )
            logger.info(f"Governance policy created: {policy_id}")
            return policy_id
            
        finally:
            session.close()
    
    def enforce_governance_policy(self, policy_id: str, data: pd.DataFrame) -> Dict[str, Any]:
        """Enforce governance policy on dataset"""
        session = self.SessionLocal()
        try:
            policy = session.execute(
                "SELECT * FROM governance_policies WHERE policy_id = ?",
                (policy_id,)
            ).fetchone()
            
            if not policy:
                raise ValueError(f"Policy {policy_id} not found")
            
            policy_rules = json.loads(policy[2])
            enforcement_results = {
                "policy_id": policy_id,
                "enforcement_timestamp": datetime.now().isoformat(),
                "violations": [],
                "actions_taken": [],
                "compliance_score": 100.0
            }
            
            # Check policy rules
            for rule in policy_rules.get("rules", []):
                rule_type = rule.get("type")
                column_name = rule.get("column")
                
                if rule_type == "required_fields":
                    missing_fields = [field for field in rule.get("fields", []) 
                                    if field not in data.columns]
                    if missing_fields:
                        enforcement_results["violations"].append({
                            "rule": rule_type,
                            "column": column_name,
                            "issue": f"Missing required fields: {missing_fields}"
                        })
                        enforcement_results["compliance_score"] -= 10
                
                elif rule_type == "data_classification":
                    required_classification = rule.get("classification")
                    # Check data classification
                    profile = self.profile_data(data)
                    col_classification = profile.get("data_classification", {}).get(column_name)
                    if col_classification and self._classification_level(col_classification) < self._classification_level(required_classification):
                        enforcement_results["violations"].append({
                            "rule": rule_type,
                            "column": column_name,
                            "issue": f"Insufficient data classification: {col_classification}"
                        })
                        enforcement_results["compliance_score"] -= 15
            
            logger.info(f"Governance policy {policy_id} enforcement completed")
            return enforcement_results
            
        finally:
            session.close()
    
    def _classification_level(self, classification: str) -> int:
        """Get numerical level for classification"""
        levels = {
            "public": 1,
            "internal": 2,
            "confidential": 3,
            "restricted": 4,
            "top_secret": 5
        }
        return levels.get(classification, 1)
    
    def get_compliance_report(self, start_date: datetime, end_date: datetime) -> Dict[str, Any]:
        """Generate compliance report for governance metrics"""
        session = self.SessionLocal()
        try:
            # Get data quality metrics
            quality_results = session.execute(
                """
                SELECT table_name, AVG(quality_score) as avg_quality 
                FROM validation_results 
                WHERE validation_timestamp BETWEEN ? AND ?
                GROUP BY table_name
                """,
                (start_date.isoformat(), end_date.isoformat())
            ).fetchall()
            
            # Get master data metrics
            master_data_stats = session.execute(
                """
                SELECT entity_type, COUNT(*) as record_count, 
                       AVG(CASE WHEN quality_score = 'excellent' THEN 1 ELSE 0 END) as excellence_rate
                FROM master_data_records 
                WHERE created_at BETWEEN ? AND ?
                GROUP BY entity_type
                """,
                (start_date.isoformat(), end_date.isoformat())
            ).fetchall()
            
            compliance_report = {
                "report_period": {
                    "start_date": start_date.isoformat(),
                    "end_date": end_date.isoformat()
                },
                "data_quality_summary": {
                    "tables_evaluated": len(quality_results),
                    "avg_quality_scores": {row[0]: row[1] for row in quality_results}
                },
                "master_data_summary": {
                    "entities_managed": len(master_data_stats),
                    "entity_stats": {row[0]: {
                        "record_count": row[1],
                        "excellence_rate": row[2]
                    } for row in master_data_stats}
                },
                "compliance_recommendations": self._generate_compliance_recommendations(quality_results, master_data_stats)
            }
            
            logger.info("Compliance report generated")
            return compliance_report
            
        finally:
            session.close()
    
    def _generate_compliance_recommendations(self, quality_results, master_data_stats) -> List[str]:
        """Generate compliance improvement recommendations"""
        recommendations = []
        
        # Data quality recommendations
        low_quality_tables = [row[0] for row in quality_results if row[1] < 70]
        if low_quality_tables:
            recommendations.append(f"Focus on improving data quality for: {', '.join(low_quality_tables)}")
        
        # Master data recommendations
        for row in master_data_stats:
            if row[2] < 0.8:  # Excellence rate < 80%
                recommendations.append(f"Improve master data quality for entity: {row[0]}")
        
        if not recommendations:
            recommendations.append("All compliance metrics are within acceptable ranges")
        
        return recommendations

# Initialize database tables
def init_governance_database():
    """Initialize the governance database with required tables"""
    engine = create_engine("sqlite:///data_governance/governance.db")
    
    # Create tables
    Base.metadata.create_all(bind=engine)
    
    # Create additional governance tables
    conn = engine.connect()
    
    # Data lineage table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS data_lineage (
            lineage_id TEXT PRIMARY KEY,
            source_system TEXT NOT NULL,
            source_table TEXT NOT NULL,
            transformation_rules TEXT,
            target_table TEXT NOT NULL,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            last_updated TEXT NOT NULL,
            dependencies TEXT
        )
    """)
    
    # Data quality rules table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS data_quality_rules (
            rule_id TEXT PRIMARY KEY,
            rule_name TEXT NOT NULL,
            rule_type TEXT NOT NULL,
            table_name TEXT NOT NULL,
            column_name TEXT NOT NULL,
            rule_definition TEXT NOT NULL,
            severity TEXT NOT NULL,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
    """)
    
    # Master data records table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS master_data_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_id TEXT NOT NULL,
            entity_type TEXT NOT NULL,
            business_key TEXT NOT NULL,
            attributes TEXT,
            quality_score TEXT NOT NULL,
            classification TEXT NOT NULL,
            status TEXT NOT NULL,
            source_systems TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            created_by TEXT NOT NULL,
            UNIQUE(record_id)
        )
    """)
    
    # Governance policies table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS governance_policies (
            policy_id TEXT PRIMARY KEY,
            policy_name TEXT NOT NULL,
            policy_rules TEXT NOT NULL,
            created_by TEXT NOT NULL,
            created_at TEXT NOT NULL,
            is_active BOOLEAN DEFAULT TRUE
        )
    """)
    
    # Validation results table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS validation_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name TEXT NOT NULL,
            validation_timestamp TEXT NOT NULL,
            quality_score REAL,
            validation_details TEXT
        )
    """)
    
    conn.close()
    logger.info("Governance database initialized")

if __name__ == "__main__":
    # Initialize the governance system
    init_governance_database()
    governance_engine = DataGovernanceEngine()
    
    # Example usage
    sample_data = pd.DataFrame({
        'customer_id': [1, 2, 3, 4, 5],
        'name': ['Alice Smith', 'Bob Johnson', 'Charlie Brown', 'David Wilson', 'Eve Davis'],
        'email': ['alice@example.com', 'bob@example.com', None, 'david@example.com', 'eve@example.com'],
        'age': [25, 30, 35, 40, 45],
        'city': ['New York', 'Los Angeles', 'Chicago', 'Houston', 'Phoenix']
    })
    
    # Validate data quality
    quality_results = governance_engine.validate_data_quality(sample_data, "customers")
    print("Data Quality Results:", json.dumps(quality_results, indent=2))
    
    # Profile data
    profile = governance_engine.profile_data(sample_data)
    print("\nData Profile:", json.dumps(profile, indent=2))