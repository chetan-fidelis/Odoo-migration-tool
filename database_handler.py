"""
Database connection and management for Odoo migration
"""
import psycopg2
from psycopg2.extras import RealDictCursor, execute_batch
import logging
from typing import List, Dict, Any, Optional
from contextlib import contextmanager

logger = logging.getLogger(__name__)


class DatabaseHandler:
    """Handles database connections and operations"""

    def __init__(self, host: str, port: int, database: str, user: str, password: str):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.connection = None

    def connect(self) -> bool:
        """Establish database connection"""
        try:
            self.connection = psycopg2.connect(
                host=self.host,
                port=self.port,
                database=self.database,
                user=self.user,
                password=self.password
            )
            logger.info(f"Connected to database: {self.database}")
            return True
        except psycopg2.Error as e:
            logger.error(f"Failed to connect to database: {e}")
            return False

    def disconnect(self):
        """Close database connection"""
        if self.connection:
            self.connection.close()
            logger.info("Database connection closed")

    @contextmanager
    def get_cursor(self, dict_cursor: bool = False):
        """Context manager for database cursor"""
        cursor_class = RealDictCursor if dict_cursor else None
        cursor = self.connection.cursor(cursor_factory=cursor_class)
        try:
            yield cursor
            self.connection.commit()
        except Exception as e:
            self.connection.rollback()
            logger.error(f"Database error: {e}")
            raise
        finally:
            cursor.close()

    def execute_query(self, query: str, params: tuple = None) -> List[Dict]:
        """Execute SELECT query and return results"""
        try:
            with self.get_cursor(dict_cursor=True) as cursor:
                cursor.execute(query, params or ())
                return cursor.fetchall()
        except Exception as e:
            logger.error(f"Query execution failed: {e}")
            return []

    def execute_update(self, query: str, params: tuple = None) -> int:
        """Execute INSERT/UPDATE/DELETE query"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute(query, params or ())
                return cursor.rowcount
        except Exception as e:
            logger.error(f"Update execution failed: {e}")
            return 0

    def execute_batch(self, query: str, data: List[tuple], page_size: int = 100) -> int:
        """Execute batch insert/update"""
        try:
            with self.get_cursor() as cursor:
                execute_batch(cursor, query, data, page_size=page_size)
                return cursor.rowcount
        except Exception as e:
            logger.error(f"Batch execution failed: {e}")
            return 0

    def get_table_columns(self, table_name: str) -> List[str]:
        """Get column names for a table"""
        query = """
            SELECT column_name FROM information_schema.columns
            WHERE table_name = %s ORDER BY ordinal_position
        """
        results = self.execute_query(query, (table_name,))
        return [row['column_name'] for row in results]

    def table_exists(self, table_name: str) -> bool:
        """Check if table exists"""
        query = """
            SELECT EXISTS (
                SELECT 1 FROM information_schema.tables 
                WHERE table_name = %s
            )
        """
        result = self.execute_query(query, (table_name,))
        return result[0]['exists'] if result else False

    def get_record_count(self, table_name: str) -> int:
        """Get total records in a table"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute(f"SELECT COUNT(*) as count FROM {table_name}")
                return cursor.fetchone()[0]
        except Exception as e:
            logger.error(f"Failed to get record count: {e}")
            return 0

    def backup_database(self, backup_path: str) -> bool:
        """Create database backup"""
        import subprocess
        import os
        from datetime import datetime

        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = os.path.join(backup_path, f"{self.database}_backup_{timestamp}.sql")

        try:
            os.makedirs(backup_path, exist_ok=True)
            cmd = [
                "pg_dump",
                "-h", self.host,
                "-U", self.user,
                "-d", self.database,
                "-f", backup_file
            ]
            subprocess.run(cmd, check=True, capture_output=True)
            logger.info(f"Database backed up to: {backup_file}")
            return True
        except Exception as e:
            logger.error(f"Backup failed: {e}")
            return False

    def get_installed_modules(self) -> List[str]:
        """Get list of installed modules"""
        query = """
            SELECT name FROM ir_module_module 
            WHERE state = 'installed' ORDER BY name
        """
        results = self.execute_query(query)
        return [row['name'] for row in results]

    def get_module_dependencies(self, module_name: str) -> List[str]:
        """Get dependencies for a module"""
        query = """
            SELECT name FROM ir_module_dependency 
            WHERE module_id = (SELECT id FROM ir_module_module WHERE name = %s)
        """
        results = self.execute_query(query, (module_name,))
        return [row['name'] for row in results]

    def column_exists(self, table_name: str, column_name: str) -> bool:
        """Check if a column exists on a table"""
        query = """
            SELECT 1 FROM information_schema.columns
            WHERE table_name = %s AND column_name = %s
        """
        result = self.execute_query(query, (table_name, column_name))
        return bool(result)

    def index_exists(self, index_name: str) -> bool:
        """Check if an index exists"""
        query = """
            SELECT 1 FROM pg_indexes WHERE indexname = %s
        """
        result = self.execute_query(query, (index_name,))
        return bool(result)
