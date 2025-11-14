# API Documentation

Complete API reference for the API-to-SQL Translator.

## Base URL

```
http://localhost:8000/api/v1
```

## Authentication

All endpoints (except `/auth/register` and `/auth/login`) require JWT authentication.

Include the token in the Authorization header:

```
Authorization: Bearer YOUR_ACCESS_TOKEN
```

## Endpoints

### Authentication

#### Register User

```http
POST /auth/register
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "secure123",
  "full_name": "John Doe",
  "workspace_name": "My Company"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

#### Login

```http
POST /auth/login
```

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "secure123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

#### Get Current User

```http
GET /auth/me
```

**Response:**
```json
{
  "id": "uuid",
  "email": "user@example.com",
  "full_name": "John Doe",
  "is_active": true
}
```

### Workspaces

#### Get Current Workspace

```http
GET /workspaces/current
```

**Response:**
```json
{
  "id": "uuid",
  "name": "My Company",
  "slug": "my-company",
  "subscription_tier": "free",
  "queries_this_month": 15,
  "query_limit": 100,
  "is_active": true,
  "created_at": "2024-01-01T00:00:00"
}
```

#### Update Workspace

```http
PUT /workspaces/{workspace_id}
```

**Request Body:**
```json
{
  "name": "Updated Name",
  "subscription_tier": "pro"
}
```

#### Get Usage Statistics

```http
GET /workspaces/{workspace_id}/usage
```

**Response:**
```json
{
  "workspace_id": "uuid",
  "subscription_tier": "pro",
  "queries_this_month": 150,
  "query_limit": 10000,
  "remaining_queries": 9850,
  "percentage_used": 1.5
}
```

### Database Schemas

#### Create Schema

```http
POST /schemas/
```

**Request Body:**
```json
{
  "name": "Production DB",
  "database_type": "postgresql",
  "connection_string": "postgresql://user:pass@host:5432/dbname"
}
```

**Response:**
```json
{
  "id": "uuid",
  "name": "Production DB",
  "database_type": "postgresql",
  "workspace_id": "uuid",
  "tables": ["users", "orders", "products"],
  "api_generated": false,
  "is_active": true,
  "last_synced_at": "2024-01-01T00:00:00",
  "created_at": "2024-01-01T00:00:00"
}
```

#### List Schemas

```http
GET /schemas/
```

**Response:**
```json
[
  {
    "id": "uuid",
    "name": "Production DB",
    "database_type": "postgresql",
    "tables": ["users", "orders"],
    ...
  }
]
```

#### Get Schema

```http
GET /schemas/{schema_id}
```

#### Update Schema

```http
PUT /schemas/{schema_id}
```

**Request Body:**
```json
{
  "name": "Updated Name",
  "is_active": true
}
```

#### Delete Schema

```http
DELETE /schemas/{schema_id}
```

#### Sync Schema

```http
POST /schemas/{schema_id}/sync
```

Re-introspect the database to update table and column information.

**Response:**
```json
{
  "schema_id": "uuid",
  "database_type": "postgresql",
  "tables": [
    {
      "name": "users",
      "columns": [...],
      "primary_key": ["id"],
      "foreign_keys": [...]
    }
  ],
  "synced_at": "2024-01-01T00:00:00"
}
```

### Natural Language to SQL

#### Translate Query

```http
POST /translate/nl-to-sql
```

**Request Body:**
```json
{
  "query": "Get all users who signed up in the last 30 days",
  "schema_id": "uuid",
  "execute": false
}
```

**Response:**
```json
{
  "query_id": "uuid",
  "natural_language": "Get all users who signed up in the last 30 days",
  "sql_query": "SELECT * FROM users WHERE created_at >= NOW() - INTERVAL '30 days'",
  "explanation": "This query selects all user records where the creation date is within the last 30 days",
  "executed": false,
  "created_at": "2024-01-01T00:00:00"
}
```

#### Get Query History

```http
GET /translate/history?limit=50
```

**Response:**
```json
[
  {
    "id": "uuid",
    "natural_language": "Get all users...",
    "sql_query": "SELECT * FROM...",
    "execution_time": 45.2,
    "row_count": 150,
    "created_at": "2024-01-01T00:00:00"
  }
]
```

#### Get Statistics

```http
GET /translate/stats
```

**Response:**
```json
{
  "total_queries": 500,
  "queries_this_month": 150,
  "queries_today": 12,
  "query_limit": 10000,
  "remaining_queries": 9850,
  "subscription_tier": "pro"
}
```

### API Generator

#### Generate API

```http
POST /api-generator/generate
```

**Request Body:**
```json
{
  "schema_id": "uuid",
  "tables": ["users", "orders"],
  "base_path": "/custom/path"
}
```

**Response:**
```json
{
  "schema_id": "uuid",
  "api_base_path": "/api/v1/dynamic/workspace-id",
  "generated_endpoints": [
    "GET /api/v1/dynamic/workspace-id/users",
    "POST /api/v1/dynamic/workspace-id/users",
    ...
  ],
  "tables": ["users", "orders"],
  "message": "Successfully generated 12 endpoints for 2 tables"
}
```

#### Get OpenAPI Specification

```http
GET /api-generator/{schema_id}/openapi
```

Returns OpenAPI 3.0 specification for the generated APIs.

#### List Generated Endpoints

```http
GET /api-generator/{schema_id}/endpoints
```

**Response:**
```json
{
  "schema_id": "uuid",
  "api_generated": true,
  "base_path": "/api/v1/dynamic/workspace-id",
  "total_endpoints": 12,
  "tables": ["users", "orders"],
  "endpoint_specs": {
    "users": [
      {
        "method": "GET",
        "path": "/api/v1/dynamic/workspace-id/users",
        "operation": "list",
        "description": "List all users with optional filtering"
      }
    ]
  }
}
```

## Error Responses

All errors follow this format:

```json
{
  "detail": "Error message here"
}
```

### Common Error Codes

- `400 Bad Request` - Invalid request data
- `401 Unauthorized` - Missing or invalid authentication
- `403 Forbidden` - Insufficient permissions
- `404 Not Found` - Resource not found
- `429 Too Many Requests` - Rate limit exceeded
- `500 Internal Server Error` - Server error

### Rate Limiting

Default rate limits:
- 60 requests per minute
- 1000 requests per hour

When exceeded, you'll receive a `429` response.

## Subscription Tiers

### Free
- 100 queries per month
- 1 database schema
- Basic support

### Pro
- 10,000 queries per month
- 10 database schemas
- Priority support
- Advanced features

### Enterprise
- Unlimited queries
- Unlimited schemas
- Dedicated support
- On-premise deployment
- Custom integrations
- SLA guarantees

## Best Practices

1. **Cache Responses** - Cache translation results to avoid redundant API calls
2. **Batch Requests** - Group similar queries when possible
3. **Use Specific Queries** - More specific natural language yields better SQL
4. **Monitor Usage** - Check usage stats regularly to avoid quota limits
5. **Secure Credentials** - Never commit database credentials or API keys
6. **Validate SQL** - Always review generated SQL before executing
7. **Use Pagination** - Limit result sets with LIMIT clauses

## Examples

See the [examples directory](../examples/) for working code samples in multiple languages.
