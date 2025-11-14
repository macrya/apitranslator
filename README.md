# API-to-SQL Translator

A production-ready SaaS platform that translates natural language to SQL queries and automatically generates REST APIs from database schemas.

## Features

### 🔄 Natural Language to SQL
- Convert plain English queries into optimized SQL
- Support for complex joins, aggregations, and filters
- Multi-database dialect support (PostgreSQL, MySQL, SQLite)
- Query validation and security checks

### 🚀 REST API Generation
- Auto-generate REST endpoints from database schemas
- CRUD operations for all tables
- Custom query endpoints
- OpenAPI/Swagger documentation

### 💼 Enterprise SaaS Features
- Multi-tenancy with workspace isolation
- JWT authentication & authorization
- API key management
- Usage tracking and rate limiting
- Subscription tiers (Free, Pro, Enterprise)

## Quick Start

### Prerequisites
- Python 3.9+
- PostgreSQL (or Docker)
- Anthropic API Key

### Installation

```bash
# Clone the repository
git clone <repository-url>
cd apitranslator

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment file
cp .env.example .env

# Edit .env and add your credentials
# - ANTHROPIC_API_KEY
# - DATABASE_URL
# - SECRET_KEY

# Run migrations
alembic upgrade head

# Start the server
uvicorn app.main:app --reload
```

### Docker Setup

```bash
# Start all services
docker-compose up -d

# Access the API
open http://localhost:8000/docs
```

## Usage

### 1. Register and Authenticate

```bash
# Register a new user
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"secure123","workspace_name":"My Company"}'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"user@example.com","password":"secure123"}'
```

### 2. Natural Language to SQL

```bash
# Translate natural language to SQL
curl -X POST http://localhost:8000/api/v1/translate/nl-to-sql \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Get all users who signed up in the last 30 days",
    "schema_id": "your-schema-id",
    "database_type": "postgresql"
  }'
```

### 3. Connect Database Schema

```bash
# Connect your database
curl -X POST http://localhost:8000/api/v1/schemas/connect \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Production DB",
    "database_url": "postgresql://user:pass@host:5432/dbname"
  }'
```

### 4. Generate REST API

```bash
# Generate API endpoints for your schema
curl -X POST http://localhost:8000/api/v1/api-generator/generate \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "schema_id": "your-schema-id",
    "tables": ["users", "orders", "products"]
  }'

# Access generated endpoints
# GET /api/v1/dynamic/{workspace_id}/users
# POST /api/v1/dynamic/{workspace_id}/users
# etc.
```

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                        API Gateway                          │
│                  (FastAPI + Authentication)                 │
└─────────────────────────────────────────────────────────────┘
                            │
        ┌───────────────────┼───────────────────┐
        │                   │                   │
┌───────▼────────┐  ┌──────▼───────┐  ┌────────▼────────┐
│  NL-to-SQL     │  │   Schema     │  │   API Generator │
│  Translator    │  │   Analyzer   │  │                 │
│  (Claude API)  │  │              │  │  (Dynamic CRUD) │
└────────────────┘  └──────────────┘  └─────────────────┘
        │                   │                   │
        └───────────────────┼───────────────────┘
                            │
                ┌───────────▼────────────┐
                │   PostgreSQL Database  │
                │   (Multi-tenant)       │
                └────────────────────────┘
```

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `DATABASE_URL` | PostgreSQL connection string | - |
| `ANTHROPIC_API_KEY` | Anthropic API key for Claude | - |
| `SECRET_KEY` | JWT secret key | - |
| `ALGORITHM` | JWT algorithm | HS256 |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Token expiration | 30 |
| `RATE_LIMIT_PER_MINUTE` | API rate limit | 60 |

### Subscription Tiers

- **Free**: 100 queries/month, 1 schema, basic support
- **Pro**: 10,000 queries/month, 10 schemas, priority support
- **Enterprise**: Unlimited queries, unlimited schemas, dedicated support, on-premise deployment

## Development

```bash
# Run tests
pytest

# Format code
black app/
isort app/

# Lint
flake8 app/
mypy app/

# Generate migration
alembic revision --autogenerate -m "description"

# Apply migration
alembic upgrade head
```

## Security

- All passwords are hashed using bcrypt
- JWT tokens for stateless authentication
- SQL injection prevention via parameterized queries
- Rate limiting to prevent abuse
- Input validation with Pydantic
- CORS configuration for web clients

## Deployment

### Docker

```bash
docker-compose up -d
```

### Cloud Platforms

- **AWS**: Use ECS/Fargate + RDS
- **GCP**: Use Cloud Run + Cloud SQL
- **Azure**: Use App Service + Azure Database

### Scaling

- Horizontal scaling with load balancer
- Redis for caching and rate limiting
- PostgreSQL read replicas
- CDN for static assets

## License

MIT License

## Support

- Documentation: [Link to docs]
- Issues: [GitHub Issues]
- Email: support@example.com

## Roadmap

- [ ] MySQL and SQLite support
- [ ] GraphQL API generation
- [ ] Query optimization suggestions
- [ ] Visual query builder
- [ ] Webhook integrations
- [ ] Custom function support
- [ ] Advanced analytics dashboard
- [ ] Multi-language support
