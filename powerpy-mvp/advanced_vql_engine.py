"""
Advanced Visual Query Language (VQL) Engine
Enhanced query processing with complex transformations
"""

import json
import pandas as pd
import duckdb
from typing import Dict, List, Any, Optional, Union
from dataclasses import dataclass
from enum import Enum
import re
import numpy as np
from datetime import datetime, timedelta

class QueryType(Enum):
    """Query operation types"""
    SELECT = "select"
    FILTER = "filter"
    AGGREGATE = "aggregate"
    SORT = "sort"
    LIMIT = "limit"
    JOIN = "join"
    CALCULATE = "calculate"
    WINDOW = "window"
    PIVOT = "pivot"
    GROUP_BY = "group_by"

@dataclass
class ColumnInfo:
    """Column information for schema"""
    name: str
    data_type: str
    nullable: bool
    is_primary_key: bool = False
    is_foreign_key: bool = False

@dataclass
class TableInfo:
    """Table information for schema"""
    name: str
    columns: List[ColumnInfo]
    row_count: int
    size_mb: float

class VQLParser:
    """Advanced VQL parser with complex query support"""
    
    def __init__(self):
        self.functions = {
            'sum': 'SUM',
            'avg': 'AVG',
            'count': 'COUNT',
            'min': 'MIN',
            'max': 'MAX',
            'std': 'STDDEV',
            'var': 'VARIANCE',
            'median': 'MEDIAN',
            'percentile': 'QUANTILE',
            'row_number': 'ROW_NUMBER',
            'rank': 'RANK',
            'dense_rank': 'DENSE_RANK',
            'lag': 'LAG',
            'lead': 'LEAD'
        }
    
    def parse_vql(self, vql_json: str) -> Dict:
        """Parse VQL JSON and return parsed query structure"""
        try:
            vql = json.loads(vql_json)
            return self._validate_and_parse(vql)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid VQL JSON: {e}")
    
    def _validate_and_parse(self, vql: Dict) -> Dict:
        """Validate VQL structure and parse"""
        required_fields = ['version', 'dataSources']
        for field in required_fields:
            if field not in vql:
                raise ValueError(f"Missing required field: {field}")
        
        if vql['version'] != '1.0':
            raise ValueError(f"Unsupported VQL version: {vql['version']}")
        
        parsed_query = {
            'version': vql['version'],
            'data_sources': self._parse_data_sources(vql.get('dataSources', [])),
            'transforms': self._parse_transforms(vql.get('transforms', [])),
            'visual': self._parse_visual(vql.get('visual', {}))
        }
        
        return parsed_query
    
    def _parse_data_sources(self, data_sources: List[Dict]) -> List[Dict]:
        """Parse data sources"""
        parsed_sources = []
        for source in data_sources:
            if source.get('type') == 'table':
                parsed_sources.append({
                    'id': source['id'],
                    'type': 'table',
                    'connection_id': source.get('connectionId', 'local'),
                    'table_name': source.get('tableName', source['id']),
                    'columns': source.get('columns', ['*']),
                    'filters': source.get('filters', [])
                })
            elif source.get('type') == 'query':
                parsed_sources.append({
                    'id': source['id'],
                    'type': 'query',
                    'sql': source.get('sql', ''),
                    'connection_id': source.get('connectionId', 'local')
                })
        
        return parsed_sources
    
    def _parse_transforms(self, transforms: List[Dict]) -> List[Dict]:
        """Parse transforms"""
        parsed_transforms = []
        
        for transform in transforms:
            transform_type = transform.get('type')
            
            if transform_type == 'filter':
                parsed_transforms.append(self._parse_filter(transform))
            elif transform_type == 'aggregate':
                parsed_transforms.append(self._parse_aggregate(transform))
            elif transform_type == 'calculate':
                parsed_transforms.append(self._parse_calculate(transform))
            elif transform_type == 'window':
                parsed_transforms.append(self._parse_window(transform))
            elif transform_type == 'sort':
                parsed_transforms.append(self._parse_sort(transform))
            elif transform_type == 'join':
                parsed_transforms.append(self._parse_join(transform))
            elif transform_type == 'pivot':
                parsed_transforms.append(self._parse_pivot(transform))
            elif transform_type == 'group_by':
                parsed_transforms.append(self._parse_group_by(transform))
        
        return parsed_transforms
    
    def _parse_filter(self, transform: Dict) -> Dict:
        """Parse filter transform"""
        expression = transform.get('expression', {})
        
        return {
            'type': 'filter',
            'expression': self._parse_filter_expression(expression)
        }
    
    def _parse_filter_expression(self, expression: Dict) -> Dict:
        """Parse filter expression recursively"""
        if 'and' in expression:
            return {
                'operator': 'AND',
                'conditions': [self._parse_filter_expression(cond) for cond in expression['and']]
            }
        elif 'or' in expression:
            return {
                'operator': 'OR',
                'conditions': [self._parse_filter_expression(cond) for cond in expression['or']]
            }
        else:
            return {
                'column': expression.get('column'),
                'operator': expression.get('operator'),
                'value': expression.get('value'),
                'type': 'condition'
            }
    
    def _parse_aggregate(self, transform: Dict) -> Dict:
        """Parse aggregate transform"""
        return {
            'type': 'aggregate',
            'group_by': transform.get('groupBy', []),
            'measures': transform.get('measures', [])
        }
    
    def _parse_calculate(self, transform: Dict) -> Dict:
        """Parse calculate transform"""
        return {
            'type': 'calculate',
            'new_column': transform.get('newColumn'),
            'expression': transform.get('expression'),
            'data_type': transform.get('dataType', 'VARCHAR')
        }
    
    def _parse_window(self, transform: Dict) -> Dict:
        """Parse window transform"""
        return {
            'type': 'window',
            'function': transform.get('function'),
            'column': transform.get('column'),
            'partition_by': transform.get('partitionBy', []),
            'order_by': transform.get('orderBy', []),
            'rows': transform.get('rows', [None, None])
        }
    
    def _parse_sort(self, transform: Dict) -> Dict:
        """Parse sort transform"""
        return {
            'type': 'sort',
            'field': transform.get('field'),
            'direction': transform.get('direction', 'asc')
        }
    
    def _parse_join(self, transform: Dict) -> Dict:
        """Parse join transform"""
        return {
            'type': 'join',
            'right_table': transform.get('rightTable'),
            'join_type': transform.get('joinType', 'inner'),
            'join_conditions': transform.get('joinConditions', [])
        }
    
    def _parse_pivot(self, transform: Dict) -> Dict:
        """Parse pivot transform"""
        return {
            'type': 'pivot',
            'index': transform.get('index'),
            'columns': transform.get('columns'),
            'values': transform.get('values'),
            'agg_function': transform.get('aggFunction', 'sum')
        }
    
    def _parse_group_by(self, transform: Dict) -> Dict:
        """Parse group by transform"""
        return {
            'type': 'group_by',
            'group_columns': transform.get('groupColumns', [])
        }
    
    def _parse_visual(self, visual: Dict) -> Dict:
        """Parse visual configuration"""
        return {
            'type': visual.get('type', 'table'),
            'x_axis': visual.get('xAxis', {}),
            'y_axis': visual.get('yAxis', []),
            'breakdown': visual.get('breakdown', {}),
            'sorting': visual.get('sorting', {}),
            'conditional_formatting': visual.get('conditionalFormatting', [])
        }

class SQLGenerator:
    """Generate SQL from parsed VQL"""
    
    def __init__(self, parser: VQLParser):
        self.parser = parser
        self.function_map = parser.functions
    
    def generate_sql(self, parsed_vql: Dict) -> str:
        """Generate SQL from parsed VQL"""
        # Start with data sources
        base_query = self._build_base_query(parsed_vql['data_sources'])
        
        # Apply transforms
        for transform in parsed_vql['transforms']:
            if transform['type'] == 'filter':
                base_query = self._apply_filter(base_query, transform)
            elif transform['type'] == 'aggregate':
                base_query = self._apply_aggregate(base_query, transform)
            elif transform['type'] == 'sort':
                base_query = self._apply_sort(base_query, transform)
            elif transform['type'] == 'group_by':
                base_query = self._apply_group_by(base_query, transform)
        
        return base_query
    
    def _build_base_query(self, data_sources: List[Dict]) -> str:
        """Build base query from data sources"""
        if not data_sources:
            return "SELECT * FROM (SELECT 1 as dummy) WHERE 1=0"
        
        source = data_sources[0]  # For now, handle single source
        
        if source['type'] == 'table':
            columns = ', '.join(source['columns']) if source['columns'] != ['*'] else '*'
            return f"SELECT {columns} FROM {source['table_name']}"
        elif source['type'] == 'query':
            return f"({source['sql']}) AS subquery"
    
    def _apply_filter(self, query: str, filter_transform: Dict) -> str:
        """Apply filter transform to query"""
        where_clause = self._build_where_clause(filter_transform['expression'])
        
        if 'WHERE' in query.upper():
            query = re.sub(r'WHERE\s+', f'WHERE {where_clause} AND ', query, flags=re.IGNORECASE)
        else:
            query = f"{query} WHERE {where_clause}"
        
        return query
    
    def _build_where_clause(self, expression: Dict) -> str:
        """Build WHERE clause from expression"""
        if expression.get('operator') == 'AND':
            conditions = [self._build_where_clause(cond) for cond in expression['conditions']]
            return '(' + ' AND '.join(conditions) + ')'
        elif expression.get('operator') == 'OR':
            conditions = [self._build_where_clause(cond) for cond in expression['conditions']]
            return '(' + ' OR '.join(conditions) + ')'
        elif expression.get('type') == 'condition':
            column = expression['column']
            operator = expression['operator']
            value = expression['value']
            
            if operator in ['>=', '<=', '>', '<', '=', '!=', '==']:
                return f"{column} {operator} '{value}'" if isinstance(value, str) else f"{column} {operator} {value}"
            elif operator == 'in':
                values = value.split(',') if isinstance(value, str) else value
                value_list = "', '".join(values) if isinstance(values, list) else str(values)
                return f"{column} IN ('{value_list}')"
            elif operator == 'contains':
                return f"{column} LIKE '%{value}%'"
        
        return '1=1'  # Default fallback
    
    def _apply_aggregate(self, query: str, aggregate_transform: Dict) -> str:
        """Apply aggregate transform to query"""
        group_by = aggregate_transform.get('group_by', [])
        measures = aggregate_transform.get('measures', [])
        
        if group_by or measures:
            select_cols = []
            
            # Add group by columns
            for col in group_by:
                select_cols.append(col)
            
            # Add measures
            for measure in measures:
                if isinstance(measure, dict):
                    function = measure.get('function', 'sum')
                    column = measure.get('column')
                    alias = measure.get('alias', f"{function}_{column}")
                    
                    if function in self.function_map:
                        select_cols.append(f"{self.function_map[function]}({column}) AS {alias}")
                    else:
                        select_cols.append(f"{function}({column}) AS {alias}")
            
            select_clause = ', '.join(select_cols)
            
            # Wrap in subquery
            if 'FROM' in query.upper():
                query = f"SELECT {select_clause} FROM ({query}) AS subquery"
            else:
                query = f"SELECT {select_clause}"
            
            # Add GROUP BY
            if group_by:
                group_by_clause = ', '.join(group_by)
                query = f"{query} GROUP BY {group_by_clause}"
        
        return query
    
    def _apply_group_by(self, query: str, group_by_transform: Dict) -> str:
        """Apply group by transform"""
        group_columns = group_by_transform.get('group_columns', [])
        
        if group_columns:
            group_by_clause = ', '.join(group_columns)
            
            if 'GROUP BY' in query.upper():
                query = re.sub(r'GROUP BY\s+', f'GROUP BY {group_by_clause}, ', query, flags=re.IGNORECASE)
            else:
                query = f"{query} GROUP BY {group_by_clause}"
        
        return query
    
    def _apply_sort(self, query: str, sort_transform: Dict) -> str:
        """Apply sort transform"""
        field = sort_transform.get('field')
        direction = sort_transform.get('direction', 'asc')
        
        if field:
            order_clause = f"ORDER BY {field} {direction.upper()}"
            
            if 'ORDER BY' in query.upper():
                query = re.sub(r'ORDER BY\s+[^;]*', order_clause, query, flags=re.IGNORECASE)
            else:
                query = f"{query} {order_clause}"
        
        return query

class AdvancedVQLExecutor:
    """Execute VQL queries with advanced features"""
    
    def __init__(self, connection=None):
        self.parser = VQLParser()
        self.sql_generator = SQLGenerator(self.parser)
        self.duckdb_conn = connection if connection else duckdb.connect(':memory:')
    
    def execute_vql(self, vql_json: str) -> Dict:
        """Execute VQL query and return results"""
        try:
            # Parse VQL
            parsed_vql = self.parser.parse_vql(vql_json)
            
            # Generate SQL
            sql_query = self.sql_generator.generate_sql(parsed_vql)
            
            # Execute query
            result_df = self.duckdb_conn.execute(sql_query).df()
            
            # Get metadata
            metadata = {
                'rows': len(result_df),
                'columns': list(result_df.columns),
                'dtypes': {col: str(dtype) for col, dtype in result_df.dtypes.items()},
                'memory_usage': result_df.memory_usage(deep=True).sum(),
                'query_time': datetime.now().isoformat()
            }
            
            return {
                'success': True,
                'data': result_df,
                'sql': sql_query,
                'metadata': metadata,
                'vql': parsed_vql
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'sql': sql_query if 'sql_query' in locals() else None
            }
    
    def explain_vql(self, vql_json: str) -> Dict:
        """Explain VQL query execution plan"""
        try:
            parsed_vql = self.parser.parse_vql(vql_json)
            sql_query = self.sql_generator.generate_sql(parsed_vql)
            
            # Get execution plan
            plan = self.duckdb_conn.execute(f"EXPLAIN {sql_query}").fetchall()
            
            return {
                'success': True,
                'sql': sql_query,
                'plan': plan,
                'parsed_vql': parsed_vql
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def optimize_vql(self, vql_json: str) -> Dict:
        """Optimize VQL query"""
        try:
            parsed_vql = self.parser.parse_vql(vql_json)
            
            # Apply optimizations
            optimized_vql = self._apply_optimizations(parsed_vql)
            
            # Generate optimized SQL
            optimized_sql = self.sql_generator.generate_sql(optimized_vql)
            
            return {
                'success': True,
                'original_sql': self.sql_generator.generate_sql(parsed_vql),
                'optimized_sql': optimized_sql,
                'optimizations': self._get_optimization_suggestions(parsed_vql)
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def _apply_optimizations(self, parsed_vql: Dict) -> Dict:
        """Apply query optimizations"""
        # Move filters as early as possible
        transforms = parsed_vql.get('transforms', [])
        optimized_transforms = []
        
        # Reorder transforms for optimization
        for transform in transforms:
            if transform.get('type') == 'filter':
                optimized_transforms.insert(0, transform)  # Push filters to front
            else:
                optimized_transforms.append(transform)
        
        parsed_vql['transforms'] = optimized_transforms
        return parsed_vql
    
    def _get_optimization_suggestions(self, parsed_vql: Dict) -> List[str]:
        """Get optimization suggestions"""
        suggestions = []
        
        transforms = parsed_vql.get('transforms', [])
        
        # Check for missing indexes
        filter_transforms = [t for t in transforms if t.get('type') == 'filter']
        if filter_transforms:
            suggestions.append("Consider creating indexes on frequently filtered columns")
        
        # Check for aggregations
        aggregate_transforms = [t for t in transforms if t.get('type') == 'aggregate']
        if aggregate_transforms:
            suggestions.append("Aggregations on large datasets - consider materialized views")
        
        # Check for window functions
        window_transforms = [t for t in transforms if t.get('type') == 'window']
        if window_transforms:
            suggestions.append("Window functions detected - consider partitioning data by common partition columns")
        
        return suggestions

# Example VQL templates
EXAMPLE_VQL_QUERIES = {
    'simple_filter': '''
    {
        "version": "1.0",
        "dataSources": [{
            "id": "sales_data",
            "type": "table",
            "tableName": "sales"
        }],
        "transforms": [{
            "type": "filter",
            "expression": {
                "and": [
                    {"column": "date", "operator": ">=", "value": "2024-01-01"},
                    {"column": "region", "operator": "in", "value": "North America,Europe"}
                ]
            }
        }],
        "visual": {
            "type": "bar",
            "xAxis": {"field": "date", "granularity": "month"},
            "yAxis": [{"field": "revenue"}]
        }
    }
    ''',
    
    'complex_aggregation': '''
    {
        "version": "1.0",
        "dataSources": [{
            "id": "sales_data",
            "type": "table",
            "tableName": "sales"
        }],
        "transforms": [
            {
                "type": "filter",
                "expression": {"column": "date", "operator": ">=", "value": "2024-01-01"}
            },
            {
                "type": "aggregate",
                "groupBy": ["region", "product"],
                "measures": [
                    {"function": "sum", "column": "revenue", "alias": "total_revenue"},
                    {"function": "avg", "column": "quantity", "alias": "avg_quantity"},
                    {"function": "count", "column": "order_id", "alias": "order_count"}
                ]
            },
            {
                "type": "sort",
                "field": "total_revenue",
                "direction": "desc"
            }
        ],
        "visual": {
            "type": "bar",
            "xAxis": {"field": "region"},
            "yAxis": [{"field": "total_revenue"}],
            "breakdown": {"field": "product"}
        }
    }
    ''',
    
    'window_function': '''
    {
        "version": "1.0",
        "dataSources": [{
            "id": "sales_data",
            "type": "table",
            "tableName": "sales"
        }],
        "transforms": [
            {
                "type": "window",
                "function": "rolling_avg",
                "column": "revenue",
                "partitionBy": ["region"],
                "orderBy": ["date"],
                "rows": [-6, 0]
            },
            {
                "type": "calculate",
                "newColumn": "revenue_growth",
                "expression": "revenue - lag(revenue, 1) over(partition by region order by date)"
            }
        ],
        "visual": {
            "type": "line",
            "xAxis": {"field": "date"},
            "yAxis": [{"field": "rolling_avg_revenue"}, {"field": "revenue_growth"}]
        }
    }
    '''
}

def test_advanced_vql():
    """Test advanced VQL functionality"""
    print("Testing Advanced VQL Engine...")
    
    executor = AdvancedVQLExecutor()
    
    for query_name, vql_json in EXAMPLE_VQL_QUERIES.items():
        print(f"\n--- Testing {query_name.upper()} Query ---")
        
        try:
            # Test execution
            result = executor.execute_vql(vql_json)
            
            if result['success']:
                print("✅ Query executed successfully")
                print(f"📊 Returned {result['metadata']['rows']} rows")
                print(f"🕒 Generated SQL: {result['sql'][:100]}...")
            else:
                print(f"❌ Query failed: {result['error']}")
            
            # Test explanation
            explanation = executor.explain_vql(vql_json)
            if explanation['success']:
                print("✅ Query explanation generated")
            
            # Test optimization
            optimization = executor.optimize_vql(vql_json)
            if optimization['success']:
                print("✅ Query optimization applied")
                print(f"💡 Suggestions: {len(optimization['optimizations'])} optimization ideas")
        
        except Exception as e:
            print(f"❌ {query_name} test failed: {e}")

if __name__ == "__main__":
    test_advanced_vql()