"""
Example usage of the API-to-SQL Translator API.

This script demonstrates how to:
1. Register and authenticate
2. Create a database schema
3. Translate natural language to SQL
4. Generate REST APIs
"""
import requests
import json

# Configuration
BASE_URL = "http://localhost:8000/api/v1"

def main():
    """Run example workflow."""
    print("=" * 60)
    print("API-to-SQL Translator - Example Usage")
    print("=" * 60)

    # Step 1: Register a new user
    print("\n1. Registering new user...")
    register_data = {
        "email": "demo@example.com",
        "password": "SecurePassword123!",
        "full_name": "Demo User",
        "workspace_name": "Demo Company"
    }

    response = requests.post(f"{BASE_URL}/auth/register", json=register_data)
    if response.status_code == 201:
        token_data = response.json()
        access_token = token_data["access_token"]
        print(f"✓ User registered successfully")
        print(f"  Access Token: {access_token[:50]}...")
    else:
        print(f"✗ Registration failed: {response.json()}")
        # Try to login instead
        print("\n1b. Trying to login with existing user...")
        login_data = {
            "email": "demo@example.com",
            "password": "SecurePassword123!"
        }
        response = requests.post(f"{BASE_URL}/auth/login", json=login_data)
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data["access_token"]
            print(f"✓ Login successful")
        else:
            print(f"✗ Login failed: {response.json()}")
            return

    # Headers with authentication
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }

    # Step 2: Get current workspace
    print("\n2. Getting workspace information...")
    response = requests.get(f"{BASE_URL}/workspaces/current", headers=headers)
    if response.status_code == 200:
        workspace = response.json()
        print(f"✓ Workspace: {workspace['name']}")
        print(f"  Subscription: {workspace['subscription_tier']}")
        print(f"  Query Limit: {workspace['query_limit']}/month")
    else:
        print(f"✗ Failed to get workspace: {response.json()}")

    # Step 3: Create a database schema
    print("\n3. Connecting database schema...")
    schema_data = {
        "name": "Sample E-commerce DB",
        "database_type": "postgresql",
        "connection_string": "postgresql://user:password@localhost:5432/ecommerce"
    }

    print("  Note: Using example connection string (won't actually connect)")
    print("  In production, use a real database connection string")

    # For demo purposes, we'll skip actual schema creation
    # response = requests.post(f"{BASE_URL}/schemas/", json=schema_data, headers=headers)

    # Step 4: Example Natural Language to SQL Translation
    print("\n4. Natural Language to SQL Translation Examples:")
    print("\n  Example 1: Simple query")
    print("  NL: 'Show all active users'")
    print("  SQL: SELECT * FROM users WHERE is_active = true;")

    print("\n  Example 2: Join query")
    print("  NL: 'Get all orders with customer names from the last 30 days'")
    print("  SQL: SELECT o.*, c.name FROM orders o")
    print("       JOIN customers c ON o.customer_id = c.id")
    print("       WHERE o.created_at >= NOW() - INTERVAL '30 days';")

    print("\n  Example 3: Aggregation query")
    print("  NL: 'Show total revenue by product category'")
    print("  SQL: SELECT c.name as category, SUM(oi.quantity * oi.price) as revenue")
    print("       FROM order_items oi")
    print("       JOIN products p ON oi.product_id = p.id")
    print("       JOIN categories c ON p.category_id = c.id")
    print("       GROUP BY c.name ORDER BY revenue DESC;")

    # Step 5: API Generation Example
    print("\n5. REST API Generation:")
    print("\n  Generated endpoints for 'products' table:")
    print("  GET    /api/v1/dynamic/{workspace_id}/products")
    print("  POST   /api/v1/dynamic/{workspace_id}/products")
    print("  GET    /api/v1/dynamic/{workspace_id}/products/{id}")
    print("  PUT    /api/v1/dynamic/{workspace_id}/products/{id}")
    print("  PATCH  /api/v1/dynamic/{workspace_id}/products/{id}")
    print("  DELETE /api/v1/dynamic/{workspace_id}/products/{id}")

    # Step 6: Get user stats
    print("\n6. Getting translation statistics...")
    response = requests.get(f"{BASE_URL}/translate/stats", headers=headers)
    if response.status_code == 200:
        stats = response.json()
        print(f"✓ Statistics:")
        print(f"  Total Queries: {stats['total_queries']}")
        print(f"  This Month: {stats['queries_this_month']}/{stats['query_limit']}")
        print(f"  Today: {stats['queries_today']}")
        print(f"  Remaining: {stats['remaining_queries']}")
    else:
        print(f"✗ Failed to get stats: {response.json()}")

    print("\n" + "=" * 60)
    print("Example completed!")
    print("=" * 60)


if __name__ == "__main__":
    main()
