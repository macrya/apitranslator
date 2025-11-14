"""REST API generator service for creating dynamic CRUD endpoints."""
from typing import Dict, Any, List, Optional
from uuid import UUID


class APIGeneratorService:
    """Service for generating REST API endpoints from database schemas."""

    def generate_crud_endpoints(
        self,
        schema_id: UUID,
        workspace_id: UUID,
        schema_metadata: Dict[str, Any],
        tables: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Generate CRUD endpoint specifications for database tables.

        Args:
            schema_id: Database schema ID
            workspace_id: Workspace ID
            schema_metadata: Database schema metadata
            tables: List of specific tables to generate APIs for (None = all)

        Returns:
            Dictionary containing API specifications
        """
        all_tables = schema_metadata.get("table_names", [])

        # Filter tables if specified
        if tables:
            target_tables = [t for t in tables if t in all_tables]
        else:
            target_tables = all_tables

        # Generate base path
        base_path = f"/api/v1/dynamic/{workspace_id}"

        # Generate endpoint specifications
        endpoints = []
        endpoint_specs = {}

        for table_name in target_tables:
            table_metadata = schema_metadata["tables"].get(table_name, {})
            table_endpoints = self._generate_table_endpoints(
                table_name,
                table_metadata,
                base_path
            )
            endpoints.extend(table_endpoints)
            endpoint_specs[table_name] = table_endpoints

        return {
            "base_path": base_path,
            "tables": target_tables,
            "endpoints": endpoints,
            "endpoint_specs": endpoint_specs,
            "total_endpoints": len(endpoints)
        }

    def _generate_table_endpoints(
        self,
        table_name: str,
        table_metadata: Dict[str, Any],
        base_path: str
    ) -> List[Dict[str, Any]]:
        """Generate CRUD endpoints for a single table."""
        endpoints = []

        # Get primary key
        primary_keys = table_metadata.get("primary_keys", [])
        pk_param = primary_keys[0] if primary_keys else "id"

        # List/Search endpoint - GET /table
        endpoints.append({
            "method": "GET",
            "path": f"{base_path}/{table_name}",
            "operation": "list",
            "description": f"List all {table_name} with optional filtering",
            "parameters": {
                "query": ["limit", "offset", "sort", "filter"]
            }
        })

        # Create endpoint - POST /table
        endpoints.append({
            "method": "POST",
            "path": f"{base_path}/{table_name}",
            "operation": "create",
            "description": f"Create a new {table_name} record",
            "body": self._generate_request_body_schema(table_metadata)
        })

        # Get by ID endpoint - GET /table/{id}
        endpoints.append({
            "method": "GET",
            "path": f"{base_path}/{table_name}/{{{pk_param}}}",
            "operation": "get",
            "description": f"Get a specific {table_name} record by {pk_param}",
            "parameters": {
                "path": [pk_param]
            }
        })

        # Update endpoint - PUT /table/{id}
        endpoints.append({
            "method": "PUT",
            "path": f"{base_path}/{table_name}/{{{pk_param}}}",
            "operation": "update",
            "description": f"Update a {table_name} record",
            "parameters": {
                "path": [pk_param]
            },
            "body": self._generate_request_body_schema(table_metadata)
        })

        # Partial update endpoint - PATCH /table/{id}
        endpoints.append({
            "method": "PATCH",
            "path": f"{base_path}/{table_name}/{{{pk_param}}}",
            "operation": "partial_update",
            "description": f"Partially update a {table_name} record",
            "parameters": {
                "path": [pk_param]
            },
            "body": self._generate_request_body_schema(table_metadata, partial=True)
        })

        # Delete endpoint - DELETE /table/{id}
        endpoints.append({
            "method": "DELETE",
            "path": f"{base_path}/{table_name}/{{{pk_param}}}",
            "operation": "delete",
            "description": f"Delete a {table_name} record",
            "parameters": {
                "path": [pk_param]
            }
        })

        return endpoints

    def _generate_request_body_schema(
        self,
        table_metadata: Dict[str, Any],
        partial: bool = False
    ) -> Dict[str, Any]:
        """Generate request body schema for a table."""
        columns = table_metadata.get("columns", [])

        properties = {}
        required = []

        for col in columns:
            col_name = col["name"]
            col_type = col["type"]

            # Skip auto-generated columns
            if col.get("primary_key") and "serial" in col_type.lower():
                continue

            # Map SQL types to JSON schema types
            json_type = self._map_sql_to_json_type(col_type)

            properties[col_name] = {
                "type": json_type,
                "description": f"Column {col_name} of type {col_type}"
            }

            # Add to required if not nullable and not partial update
            if not col.get("nullable") and not partial:
                required.append(col_name)

        return {
            "type": "object",
            "properties": properties,
            "required": required if not partial else []
        }

    def _map_sql_to_json_type(self, sql_type: str) -> str:
        """Map SQL data types to JSON schema types."""
        sql_type_lower = sql_type.lower()

        if any(t in sql_type_lower for t in ["int", "serial", "bigint", "smallint"]):
            return "integer"
        elif any(t in sql_type_lower for t in ["decimal", "numeric", "float", "double", "real"]):
            return "number"
        elif any(t in sql_type_lower for t in ["bool"]):
            return "boolean"
        elif any(t in sql_type_lower for t in ["json", "jsonb"]):
            return "object"
        elif any(t in sql_type_lower for t in ["array"]):
            return "array"
        else:
            return "string"

    def generate_openapi_spec(
        self,
        schema_id: UUID,
        workspace_id: UUID,
        schema_metadata: Dict[str, Any],
        api_specs: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Generate OpenAPI 3.0 specification for the generated APIs.

        Args:
            schema_id: Database schema ID
            workspace_id: Workspace ID
            schema_metadata: Database schema metadata
            api_specs: API specifications from generate_crud_endpoints

        Returns:
            OpenAPI 3.0 specification dictionary
        """
        openapi_spec = {
            "openapi": "3.0.0",
            "info": {
                "title": f"Auto-generated API for Schema {schema_id}",
                "version": "1.0.0",
                "description": "Automatically generated REST API from database schema"
            },
            "servers": [
                {
                    "url": api_specs["base_path"],
                    "description": "Dynamic API Server"
                }
            ],
            "paths": {},
            "components": {
                "schemas": {},
                "securitySchemes": {
                    "bearerAuth": {
                        "type": "http",
                        "scheme": "bearer",
                        "bearerFormat": "JWT"
                    }
                }
            },
            "security": [
                {"bearerAuth": []}
            ]
        }

        # Add paths for each endpoint
        for endpoint in api_specs["endpoints"]:
            path = endpoint["path"].replace(api_specs["base_path"], "")
            method = endpoint["method"].lower()

            if path not in openapi_spec["paths"]:
                openapi_spec["paths"][path] = {}

            openapi_spec["paths"][path][method] = {
                "summary": endpoint["description"],
                "operationId": f"{endpoint['operation']}_{endpoint['path'].split('/')[-1]}",
                "responses": {
                    "200": {
                        "description": "Successful operation"
                    }
                }
            }

            # Add request body if present
            if "body" in endpoint:
                openapi_spec["paths"][path][method]["requestBody"] = {
                    "content": {
                        "application/json": {
                            "schema": endpoint["body"]
                        }
                    }
                }

        return openapi_spec
