"""
Database configuration module for healthcare_backend.
This module provides database configuration utilities and connection management.
"""
import os
from decouple import config
from django.db import connections, DEFAULT_DB_ALIAS
from django.db.utils import OperationalError, ConnectionHandler
from django.core.exceptions import ImproperlyConfigured
import logging

logger = logging.getLogger(__name__)

def get_database_config():
    """
    Get database configuration from environment variables.
    Returns a dictionary with database settings.
    """
    db_engine = config('DB_ENGINE', default='django.db.backends.postgresql')
    
    if db_engine == 'django.db.backends.postgresql':
        return {
            'ENGINE': db_engine,
            'NAME': config('DB_NAME', default='healthcare_db'),
            'USER': config('DB_USER', default='postgres'),
            'PASSWORD': config('DB_PASSWORD', default='postgres'),
            'HOST': config('DB_HOST', default='localhost'),
            'PORT': config('DB_PORT', default=5432, cast=int),
            'OPTIONS': {
                'options': '-c timezone=UTC',
            },
            'CONN_MAX_AGE': config('DB_CONN_MAX_AGE', default=300, cast=int),
            'TEST': {
                'NAME': config('TEST_DB_NAME', default='test_healthcare_db'),
            }
        }
    elif db_engine == 'django.db.backends.sqlite3':
        return {
            'ENGINE': db_engine,
            'NAME': config('DB_NAME', default=os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'db.sqlite3')),
        }
    else:
        raise ImproperlyConfigured(f"Unsupported database engine: {db_engine}")

def test_database_connection(alias=DEFAULT_DB_ALIAS):
    """
    Test the database connection for the given alias.
    Returns True if connection is successful, False otherwise.
    """
    try:
        connection = connections[alias]
        connection.ensure_connection()
        logger.info(f"Database connection successful for alias: {alias}")
        return True
    except OperationalError as e:
        logger.error(f"Database connection failed for alias {alias}: {e}")
        return False
    except Exception as e:
        logger.error(f"Unexpected error testing database connection for alias {alias}: {e}")
        return False

def get_database_stats(alias=DEFAULT_DB_ALIAS):
    """
    Get basic database statistics and information.
    Returns a dictionary with database stats.
    """
    try:
        connection = connections[alias]
        with connection.cursor() as cursor:
            stats = {}
            
            if connection.vendor == 'postgresql':
                # PostgreSQL specific statistics
                cursor.execute("SELECT version();")
                stats['version'] = cursor.fetchone()[0]
                
                cursor.execute("SELECT current_database();")
                stats['database_name'] = cursor.fetchone()[0]
                
                cursor.execute("SELECT count(*) FROM pg_stat_activity;")
                stats['active_connections'] = cursor.fetchone()[0]
                
                cursor.execute("SELECT pg_database_size(current_database());")
                stats['database_size_bytes'] = cursor.fetchone()[0]
                
            elif connection.vendor == 'sqlite':
                # SQLite specific statistics
                cursor.execute("SELECT sqlite_version();")
                stats['version'] = cursor.fetchone()[0]
                
                # Get table count
                cursor.execute("SELECT COUNT(*) FROM sqlite_master WHERE type='table';")
                stats['table_count'] = cursor.fetchone()[0]
                
            stats['vendor'] = connection.vendor
            stats['connection_ok'] = True
            
            return stats
            
    except Exception as e:
        logger.error(f"Error getting database stats: {e}")
        return {
            'connection_ok': False,
            'error': str(e)
        }

def close_idle_connections():
    """
    Close all idle database connections.
    Useful for cleaning up connections in long-running processes.
    """
    for conn_name in connections:
        connection = connections[conn_name]
        if connection.connection is not None:
            connection.close_if_unusable_or_obsolete()

def execute_raw_sql(query, params=None, alias=DEFAULT_DB_ALIAS):
    """
    Execute raw SQL query on the specified database.
    Use with caution - only for administrative tasks.
    """
    try:
        connection = connections[alias]
        with connection.cursor() as cursor:
            cursor.execute(query, params or [])
            if cursor.description:  # If it's a SELECT query
                columns = [col[0] for col in cursor.description]
                results = cursor.fetchall()
                return {
                    'columns': columns,
                    'results': results,
                    'row_count': cursor.rowcount
                }
            else:
                return {
                    'row_count': cursor.rowcount,
                    'message': 'Query executed successfully'
                }
    except Exception as e:
        logger.error(f"Error executing raw SQL: {e}")
        raise

class DatabaseHealthCheck:
    """
    Class for performing database health checks and monitoring.
    """
    
    def __init__(self, alias=DEFAULT_DB_ALIAS):
        self.alias = alias
        self.connection = connections[alias]
    
    def check_connection(self):
        """Check if database connection is alive"""
        return test_database_connection(self.alias)
    
    def check_response_time(self):
        """Measure database response time with a simple query"""
        import time
        try:
            start_time = time.time()
            with self.connection.cursor() as cursor:
                if self.connection.vendor == 'postgresql':
                    cursor.execute("SELECT 1;")
                elif self.connection.vendor == 'sqlite':
                    cursor.execute("SELECT 1;")
            end_time = time.time()
            return {
                'success': True,
                'response_time_ms': round((end_time - start_time) * 1000, 2)
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def get_health_status(self):
        """Get comprehensive database health status"""
        connection_ok = self.check_connection()
        response_time = self.check_response_time()
        stats = get_database_stats(self.alias)
        
        return {
            'connection_ok': connection_ok,
            'response_time': response_time,
            'stats': stats,
            'timestamp': time.time() if 'time' in locals() else None
        }

# Database configuration for Django settings
DATABASES = {
    'default': get_database_config()
}

# Optional: Read replica configuration if needed
if config('USE_READ_REPLICA', default=False, cast=bool):
    DATABASES['replica'] = {
        'ENGINE': config('REPLICA_DB_ENGINE', default='django.db.backends.postgresql'),
        'NAME': config('REPLICA_DB_NAME', default='healthcare_db_replica'),
        'USER': config('REPLICA_DB_USER', default='postgres'),
        'PASSWORD': config('REPLICA_DB_PASSWORD', default='postgres'),
        'HOST': config('REPLICA_DB_HOST', default='localhost'),
        'PORT': config('REPLICA_DB_PORT', default=5432, cast=int),
        'CONN_MAX_AGE': config('REPLICA_DB_CONN_MAX_AGE', default=300, cast=int),
    }

# Database router for read replicas (if configured)
class DatabaseRouter:
    """
    A router to control all database operations on models in the
    healthcare application and use read replicas for read operations.
    """
    
    def db_for_read(self, model, **hints):
        """
        Attempts to read from replica if available.
        """
        if 'replica' in DATABASES and config('USE_READ_REPLICA', default=False, cast=bool):
            return 'replica'
        return 'default'
    
    def db_for_write(self, model, **hints):
        """
        All writes go to primary.
        """
        return 'default'
    
    def allow_relation(self, obj1, obj2, **hints):
        """
        Allow relations if both models are in the same database.
        """
        db_set = {'default', 'replica'}
        if obj1._state.db in db_set and obj2._state.db in db_set:
            return True
        return None
    
    def allow_migrate(self, db, app_label, model_name=None, **hints):
        """
        Make sure migrations only run on the default database.
        """
        return db == 'default'

# Export the router if read replica is enabled
if config('USE_READ_REPLICA', default=False, cast=bool):
    DATABASE_ROUTERS = ['config.database.DatabaseRouter']