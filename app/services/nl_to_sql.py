"""Natural Language to SQL translation service using Claude API."""
import json
from typing import Dict, Any, Tuple
from anthropic import AsyncAnthropic
from app.core.config import settings


class NLToSQLService:
    """Service for translating natural language to SQL queries."""

    def __init__(self):
        """Initialize the NL-to-SQL service."""
        self.client = AsyncAnthropic(api_key=settings.ANTHROPIC_API_KEY)

    async def translate(
        self,
        natural_language: str,
        schema_metadata: Dict[str, Any],
        database_type: str = "postgresql"
    ) -> Tuple[str, str]:
        """
        Translate natural language query to SQL.

        Args:
            natural_language: The natural language query
            schema_metadata: Database schema information
            database_type: Type of database (postgresql, mysql, sqlite)

        Returns:
            Tuple of (sql_query, explanation)
        """
        # Build the prompt for Claude
        prompt = self._build_prompt(natural_language, schema_metadata, database_type)

        # Call Claude API
        message = await self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=2048,
            temperature=0,
            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        # Parse the response
        response_text = message.content[0].text
        sql_query, explanation = self._parse_response(response_text)

        return sql_query, explanation

    def _build_prompt(
        self,
        natural_language: str,
        schema_metadata: Dict[str, Any],
        database_type: str
    ) -> str:
        """Build the prompt for Claude API."""
        schema_description = self._format_schema(schema_metadata)

        prompt = f"""You are an expert SQL query generator. Convert the following natural language query into a valid {database_type.upper()} SQL query.

Database Schema:
{schema_description}

Natural Language Query:
{natural_language}

Requirements:
1. Generate only valid {database_type.upper()} SQL syntax
2. Use proper table and column names from the schema
3. Include appropriate JOINs, WHERE clauses, and aggregations as needed
4. Optimize for performance
5. Add LIMIT clauses where appropriate to prevent excessive results
6. Use parameterized queries to prevent SQL injection

Response Format (JSON):
{{
    "sql": "The SQL query here",
    "explanation": "Brief explanation of what the query does and why it's structured this way"
}}

Provide ONLY the JSON response, no additional text."""

        return prompt

    def _format_schema(self, schema_metadata: Dict[str, Any]) -> str:
        """Format schema metadata into a readable description."""
        if not schema_metadata or "tables" not in schema_metadata:
            return "No schema information available."

        schema_lines = []
        tables = schema_metadata.get("tables", {})

        for table_name, table_info in tables.items():
            schema_lines.append(f"\nTable: {table_name}")

            columns = table_info.get("columns", [])
            if columns:
                schema_lines.append("Columns:")
                for col in columns:
                    col_name = col.get("name", "unknown")
                    col_type = col.get("type", "unknown")
                    nullable = "" if col.get("nullable", True) else " NOT NULL"
                    pk = " PRIMARY KEY" if col.get("primary_key", False) else ""
                    schema_lines.append(f"  - {col_name}: {col_type}{nullable}{pk}")

            # Foreign keys
            fks = table_info.get("foreign_keys", [])
            if fks:
                schema_lines.append("Foreign Keys:")
                for fk in fks:
                    schema_lines.append(f"  - {fk.get('column')} -> {fk.get('referenced_table')}.{fk.get('referenced_column')}")

        return "\n".join(schema_lines)

    def _parse_response(self, response_text: str) -> Tuple[str, str]:
        """Parse Claude's response to extract SQL and explanation."""
        try:
            # Try to parse as JSON
            # Remove markdown code blocks if present
            cleaned = response_text.strip()
            if cleaned.startswith("```"):
                # Find the actual JSON content
                lines = cleaned.split("\n")
                cleaned = "\n".join(lines[1:-1]) if len(lines) > 2 else cleaned

            data = json.loads(cleaned)
            sql = data.get("sql", "").strip()
            explanation = data.get("explanation", "")

            return sql, explanation

        except json.JSONDecodeError:
            # Fallback: try to extract SQL manually
            lines = response_text.strip().split("\n")
            sql_lines = []
            explanation_lines = []
            in_sql = False

            for line in lines:
                line = line.strip()
                if line.upper().startswith(("SELECT", "INSERT", "UPDATE", "DELETE", "WITH")):
                    in_sql = True
                if in_sql and line.endswith(";"):
                    sql_lines.append(line)
                    in_sql = False
                elif in_sql:
                    sql_lines.append(line)
                elif line and not line.startswith("{"):
                    explanation_lines.append(line)

            sql = " ".join(sql_lines) if sql_lines else response_text
            explanation = " ".join(explanation_lines) if explanation_lines else "SQL query generated from natural language."

            return sql, explanation

    async def validate_sql(self, sql_query: str, database_type: str = "postgresql") -> bool:
        """
        Validate SQL query for safety and correctness.

        Args:
            sql_query: The SQL query to validate
            database_type: Type of database

        Returns:
            True if query is valid and safe
        """
        # Basic safety checks
        dangerous_keywords = ["DROP", "TRUNCATE", "DELETE", "ALTER", "CREATE", "GRANT", "REVOKE"]

        sql_upper = sql_query.upper()
        for keyword in dangerous_keywords:
            if keyword in sql_upper:
                # Allow DELETE with WHERE clause
                if keyword == "DELETE" and "WHERE" in sql_upper:
                    continue
                return False

        # Check for proper structure
        if not any(sql_upper.strip().startswith(kw) for kw in ["SELECT", "WITH"]):
            return False

        return True
