# Getting Started

This guide will help you get the API-to-SQL Translator up and running in minutes.

## Prerequisites

- Python 3.9 or higher
- PostgreSQL 12 or higher
- Anthropic API Key ([Get one here](https://console.anthropic.com/))

## Installation

### 1. Clone the Repository

```bash
git clone <repository-url>
cd apitranslator
```

### 2. Set Up Virtual Environment

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment

```bash
cp .env.example .env
```

Edit `.env` and set your credentials:

```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/apitranslator
ANTHROPIC_API_KEY=your_anthropic_api_key_here
SECRET_KEY=generate-a-secure-key-here
```

Generate a secure SECRET_KEY:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

### 5. Set Up Database

```bash
# Create database
createdb apitranslator

# Run migrations
alembic upgrade head
```

### 6. Start the Server

```bash
uvicorn app.main:app --reload
```

The API will be available at http://localhost:8000

## Using Docker (Recommended)

### 1. Set Environment Variables

```bash
cp .env.example .env
# Edit .env with your ANTHROPIC_API_KEY
```

### 2. Start Services

```bash
docker-compose up -d
```

This will start:
- PostgreSQL database
- Redis for caching
- FastAPI application

### 3. Access the API

- API: http://localhost:8000
- API Docs: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Quick Start Guide

### 1. Register a User

```bash
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "secure123",
    "workspace_name": "My Company"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGc...",
  "token_type": "bearer"
}
```

Save the `access_token` for subsequent requests.

### 2. Connect a Database Schema

```bash
curl -X POST http://localhost:8000/api/v1/schemas/ \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Production DB",
    "database_type": "postgresql",
    "connection_string": "postgresql://user:pass@host:5432/dbname"
  }'
```

### 3. Translate Natural Language to SQL

```bash
curl -X POST http://localhost:8000/api/v1/translate/nl-to-sql \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Get all users who signed up in the last 30 days",
    "schema_id": "your-schema-id"
  }'
```

### 4. Generate REST API

```bash
curl -X POST http://localhost:8000/api/v1/api-generator/generate \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "schema_id": "your-schema-id",
    "tables": ["users", "orders", "products"]
  }'
```

## Next Steps

- Read the [API Documentation](API_DOCUMENTATION.md)
- Explore [Example Usage](../examples/README.md)
- Check out [Deployment Guide](DEPLOYMENT.md)
- Review [Security Best Practices](SECURITY.md)

## Troubleshooting

### Database Connection Failed

Make sure PostgreSQL is running:

```bash
# Check PostgreSQL status
pg_isready

# Start PostgreSQL (if not running)
sudo service postgresql start  # Linux
brew services start postgresql  # macOS
```

### Import Errors

Make sure you're in the virtual environment and all dependencies are installed:

```bash
source venv/bin/activate
pip install -r requirements.txt
```

### API Key Issues

Verify your Anthropic API key is set correctly:

```bash
# Check environment variable
echo $ANTHROPIC_API_KEY

# Or check .env file
cat .env | grep ANTHROPIC_API_KEY
```

## Support

If you encounter issues:

1. Check the [FAQ](FAQ.md)
2. Search [GitHub Issues](https://github.com/yourusername/apitranslator/issues)
3. Open a new issue with detailed information

## What's Next?

Now that you have the API running:

1. **Explore the API** - Visit http://localhost:8000/docs for interactive documentation
2. **Run Examples** - Try the example scripts in the `examples/` directory
3. **Integrate** - Connect your application to the API
4. **Deploy** - Follow the deployment guide to go to production
