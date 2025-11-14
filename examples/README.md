# API Examples

This directory contains example usage scripts for the API-to-SQL Translator.

## Files

- **example_usage.py** - Python script demonstrating the API workflow
- **curl_examples.sh** - Shell script with cURL examples
- **README.md** - This file

## Running the Examples

### Python Example

```bash
# Install requests library if needed
pip install requests

# Run the example
python examples/example_usage.py
```

### cURL Example

```bash
# Make the script executable
chmod +x examples/curl_examples.sh

# Run the script
./examples/curl_examples.sh
```

## API Workflow

The examples demonstrate the following workflow:

1. **Register/Login** - Create a new user account or login
2. **Get Workspace** - Retrieve workspace information
3. **Create Schema** - Connect a database schema
4. **Translate NL to SQL** - Convert natural language to SQL
5. **Generate API** - Create REST endpoints from schema
6. **View Statistics** - Check usage and quotas

## Example Queries

### Simple Query
```
NL: "Show all active users"
SQL: SELECT * FROM users WHERE is_active = true;
```

### Join Query
```
NL: "Get all orders with customer names from the last 30 days"
SQL: SELECT o.*, c.name FROM orders o
     JOIN customers c ON o.customer_id = c.id
     WHERE o.created_at >= NOW() - INTERVAL '30 days';
```

### Aggregation Query
```
NL: "Show total revenue by product category"
SQL: SELECT c.name as category, SUM(oi.quantity * oi.price) as revenue
     FROM order_items oi
     JOIN products p ON oi.product_id = p.id
     JOIN categories c ON p.category_id = c.id
     GROUP BY c.name ORDER BY revenue DESC;
```

## Generated REST Endpoints

For each table, the following endpoints are automatically generated:

- `GET /api/v1/dynamic/{workspace_id}/{table}` - List records
- `POST /api/v1/dynamic/{workspace_id}/{table}` - Create record
- `GET /api/v1/dynamic/{workspace_id}/{table}/{id}` - Get record
- `PUT /api/v1/dynamic/{workspace_id}/{table}/{id}` - Update record
- `PATCH /api/v1/dynamic/{workspace_id}/{table}/{id}` - Partial update
- `DELETE /api/v1/dynamic/{workspace_id}/{table}/{id}` - Delete record

## Notes

- Make sure the API server is running before executing examples
- The database connection examples use placeholder connection strings
- For production use, replace with actual database credentials
- API documentation is available at http://localhost:8000/docs
