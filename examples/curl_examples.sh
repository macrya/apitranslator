#!/bin/bash

# API-to-SQL Translator - cURL Examples
# Make sure the API is running on http://localhost:8000

API_URL="http://localhost:8000/api/v1"

echo "=========================================="
echo "API-to-SQL Translator - cURL Examples"
echo "=========================================="

# Step 1: Register a new user
echo -e "\n1. Register a new user"
REGISTER_RESPONSE=$(curl -s -X POST "$API_URL/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123!",
    "full_name": "Test User",
    "workspace_name": "Test Workspace"
  }')

echo "$REGISTER_RESPONSE" | jq .

# Extract access token
ACCESS_TOKEN=$(echo "$REGISTER_RESPONSE" | jq -r '.access_token')

if [ "$ACCESS_TOKEN" == "null" ]; then
  echo -e "\n1b. User exists, logging in..."
  LOGIN_RESPONSE=$(curl -s -X POST "$API_URL/auth/login" \
    -H "Content-Type: application/json" \
    -d '{
      "email": "test@example.com",
      "password": "SecurePass123!"
    }')

  ACCESS_TOKEN=$(echo "$LOGIN_RESPONSE" | jq -r '.access_token')
  echo "Access Token: $ACCESS_TOKEN"
fi

# Step 2: Get current user info
echo -e "\n2. Get current user information"
curl -s -X GET "$API_URL/auth/me" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | jq .

# Step 3: Get workspace info
echo -e "\n3. Get workspace information"
curl -s -X GET "$API_URL/workspaces/current" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | jq .

# Step 4: Create a database schema (example - won't actually connect)
echo -e "\n4. Create a database schema"
echo "Note: This will fail without a real database connection"
curl -s -X POST "$API_URL/schemas/" \
  -H "Authorization: Bearer $ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Example Database",
    "database_type": "postgresql",
    "connection_string": "postgresql://user:pass@localhost:5432/testdb"
  }' | jq .

# Step 5: List schemas
echo -e "\n5. List all schemas"
curl -s -X GET "$API_URL/schemas/" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | jq .

# Step 6: Get translation stats
echo -e "\n6. Get translation statistics"
curl -s -X GET "$API_URL/translate/stats" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | jq .

# Step 7: Get workspace usage
echo -e "\n7. Get workspace usage"
WORKSPACE_ID=$(curl -s -X GET "$API_URL/workspaces/current" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | jq -r '.id')

curl -s -X GET "$API_URL/workspaces/$WORKSPACE_ID/usage" \
  -H "Authorization: Bearer $ACCESS_TOKEN" | jq .

echo -e "\n=========================================="
echo "Examples completed!"
echo "=========================================="
