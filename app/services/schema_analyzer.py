"""Database schema analyzer and introspection service."""
import asyncio
from typing import Dict, Any, List
from sqlalchemy import create_engine, inspect, MetaData, Table
from sqlalchemy.ext.asyncio import create_async_engine
from app.models.schema import DatabaseType


class SchemaAnalyzer:
    """Service for analyzing and introspecting database schemas."""

    async def introspect_schema(
        self,
        connection_string: str,
        database_type: DatabaseType = DatabaseType.POSTGRESQL
    ) -> Dict[str, Any]:
        """
        Introspect a database schema and return metadata.

        Args:
            connection_string: Database connection string
            database_type: Type of database

        Returns:
            Dictionary containing schema metadata
        """
        # Convert to async connection string if needed
        if database_type == DatabaseType.POSTGRESQL:
            if not connection_string.startswith("postgresql+asyncpg://"):
                connection_string = connection_string.replace(
                    "postgresql://", "postgresql+asyncpg://"
                )

        try:
            # Create async engine
            engine = create_async_engine(connection_string, echo=False)

            async with engine.connect() as conn:
                # Run introspection in executor
                metadata = await conn.run_sync(self._introspect_sync)

            await engine.dispose()

            return metadata

        except Exception as e:
            raise Exception(f"Failed to introspect schema: {str(e)}")

    def _introspect_sync(self, conn) -> Dict[str, Any]:
        """Synchronous introspection (run in executor)."""
        inspector = inspect(conn)
        metadata = MetaData()
        metadata.reflect(bind=conn)

        tables_metadata = {}

        for table_name in inspector.get_table_names():
            # Get columns
            columns = []
            for column in inspector.get_columns(table_name):
                columns.append({
                    "name": column["name"],
                    "type": str(column["type"]),
                    "nullable": column.get("nullable", True),
                    "default": str(column.get("default")) if column.get("default") else None,
                    "primary_key": False  # Will be updated below
                })

            # Get primary keys
            pk_constraint = inspector.get_pk_constraint(table_name)
            pk_columns = pk_constraint.get("constrained_columns", [])
            for col in columns:
                if col["name"] in pk_columns:
                    col["primary_key"] = True

            # Get foreign keys
            foreign_keys = []
            for fk in inspector.get_foreign_keys(table_name):
                foreign_keys.append({
                    "column": fk["constrained_columns"][0] if fk["constrained_columns"] else None,
                    "referenced_table": fk["referred_table"],
                    "referenced_column": fk["referred_columns"][0] if fk["referred_columns"] else None,
                })

            # Get indexes
            indexes = []
            for index in inspector.get_indexes(table_name):
                indexes.append({
                    "name": index["name"],
                    "columns": index["column_names"],
                    "unique": index.get("unique", False)
                })

            tables_metadata[table_name] = {
                "columns": columns,
                "primary_keys": pk_columns,
                "foreign_keys": foreign_keys,
                "indexes": indexes
            }

        return {
            "tables": tables_metadata,
            "table_names": list(tables_metadata.keys())
        }

    def generate_schema_description(self, schema_metadata: Dict[str, Any]) -> str:
        """
        Generate a human-readable description of the schema.

        Args:
            schema_metadata: Schema metadata dictionary

        Returns:
            Human-readable schema description
        """
        if not schema_metadata or "tables" not in schema_metadata:
            return "No schema information available."

        lines = []
        tables = schema_metadata.get("tables", {})

        lines.append(f"Database contains {len(tables)} tables:\n")

        for table_name, table_info in tables.items():
            lines.append(f"Table: {table_name}")

            columns = table_info.get("columns", [])
            lines.append(f"  Columns ({len(columns)}):")
            for col in columns:
                col_desc = f"    - {col['name']} ({col['type']})"
                if col.get("primary_key"):
                    col_desc += " [PK]"
                if not col.get("nullable"):
                    col_desc += " NOT NULL"
                lines.append(col_desc)

            fks = table_info.get("foreign_keys", [])
            if fks:
                lines.append(f"  Foreign Keys ({len(fks)}):")
                for fk in fks:
                    lines.append(f"    - {fk['column']} → {fk['referenced_table']}.{fk['referenced_column']}")

            lines.append("")  # Empty line between tables

        return "\n".join(lines)

    def get_table_relationships(self, schema_metadata: Dict[str, Any]) -> Dict[str, List[str]]:
        """
        Extract table relationships from schema metadata.

        Args:
            schema_metadata: Schema metadata dictionary

        Returns:
            Dictionary mapping tables to their related tables
        """
        relationships = {}
        tables = schema_metadata.get("tables", {})

        for table_name, table_info in tables.items():
            related_tables = set()

            # Add tables referenced by foreign keys
            for fk in table_info.get("foreign_keys", []):
                related_tables.add(fk["referenced_table"])

            # Find tables that reference this table
            for other_table, other_info in tables.items():
                if other_table == table_name:
                    continue
                for fk in other_info.get("foreign_keys", []):
                    if fk["referenced_table"] == table_name:
                        related_tables.add(other_table)

            relationships[table_name] = list(related_tables)

        return relationships
