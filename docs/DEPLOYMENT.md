# Deployment Guide

This guide covers deploying the API-to-SQL Translator to production.

## Pre-Deployment Checklist

- [ ] Set secure `SECRET_KEY`
- [ ] Configure production database
- [ ] Set up SSL/TLS certificates
- [ ] Configure CORS for your domain
- [ ] Set up monitoring and logging
- [ ] Configure backup strategy
- [ ] Test all endpoints
- [ ] Set up CI/CD pipeline

## Environment Configuration

### Production Environment Variables

```env
# Database
DATABASE_URL=postgresql://user:password@host:5432/dbname

# API Keys
ANTHROPIC_API_KEY=your_production_key

# Security
SECRET_KEY=your-production-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# CORS
ALLOWED_ORIGINS=https://yourdomain.com,https://app.yourdomain.com

# Environment
ENVIRONMENT=production

# Logging
LOG_LEVEL=INFO
```

## Deployment Options

### Option 1: Docker (Recommended)

#### 1. Build Image

```bash
docker build -t apitranslator:latest .
```

#### 2. Run Container

```bash
docker run -d \
  -p 8000:8000 \
  --env-file .env.production \
  --name apitranslator \
  apitranslator:latest
```

#### 3. Use Docker Compose

```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: always

  redis:
    image: redis:7-alpine
    restart: always

  api:
    image: apitranslator:latest
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql://postgres:${DB_PASSWORD}@db:5432/apitranslator
      ANTHROPIC_API_KEY: ${ANTHROPIC_API_KEY}
      SECRET_KEY: ${SECRET_KEY}
      ENVIRONMENT: production
    depends_on:
      - db
      - redis
    restart: always

volumes:
  postgres_data:
```

Deploy:

```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Option 2: AWS (ECS + RDS)

#### 1. Set Up RDS PostgreSQL

```bash
aws rds create-db-instance \
  --db-instance-identifier apitranslator-db \
  --db-instance-class db.t3.micro \
  --engine postgres \
  --master-username admin \
  --master-user-password YOUR_PASSWORD \
  --allocated-storage 20
```

#### 2. Push Docker Image to ECR

```bash
# Authenticate
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com

# Tag and push
docker tag apitranslator:latest YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/apitranslator:latest
docker push YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/apitranslator:latest
```

#### 3. Create ECS Task Definition

```json
{
  "family": "apitranslator",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "containerDefinitions": [
    {
      "name": "apitranslator",
      "image": "YOUR_ACCOUNT.dkr.ecr.us-east-1.amazonaws.com/apitranslator:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "DATABASE_URL",
          "value": "postgresql://..."
        }
      ]
    }
  ]
}
```

#### 4. Create ECS Service

```bash
aws ecs create-service \
  --cluster apitranslator-cluster \
  --service-name apitranslator-service \
  --task-definition apitranslator \
  --desired-count 2 \
  --launch-type FARGATE
```

### Option 3: Google Cloud (Cloud Run)

#### 1. Build and Push

```bash
# Set project
gcloud config set project YOUR_PROJECT_ID

# Build
gcloud builds submit --tag gcr.io/YOUR_PROJECT_ID/apitranslator

# Deploy
gcloud run deploy apitranslator \
  --image gcr.io/YOUR_PROJECT_ID/apitranslator \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars DATABASE_URL=postgresql://...,ANTHROPIC_API_KEY=...
```

#### 2. Set Up Cloud SQL

```bash
gcloud sql instances create apitranslator-db \
  --database-version=POSTGRES_14 \
  --tier=db-f1-micro \
  --region=us-central1
```

### Option 4: DigitalOcean App Platform

#### 1. Create App Spec

```yaml
name: apitranslator
services:
- name: api
  dockerfile_path: Dockerfile
  github:
    repo: username/apitranslator
    branch: main
  env_vars:
  - key: DATABASE_URL
    scope: RUN_TIME
    value: ${db.DATABASE_URL}
  - key: ANTHROPIC_API_KEY
    scope: RUN_TIME
    type: SECRET
  http_port: 8000

databases:
- name: db
  engine: PG
  production: true
  version: "14"
```

#### 2. Deploy

```bash
doctl apps create --spec app.yaml
```

### Option 5: Traditional VPS (Ubuntu)

#### 1. Install Dependencies

```bash
sudo apt update
sudo apt install -y python3.11 python3.11-venv postgresql nginx
```

#### 2. Set Up Application

```bash
# Clone repository
git clone YOUR_REPO
cd apitranslator

# Create virtual environment
python3.11 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Set up database
sudo -u postgres createdb apitranslator
alembic upgrade head
```

#### 3. Configure Systemd Service

Create `/etc/systemd/system/apitranslator.service`:

```ini
[Unit]
Description=API-to-SQL Translator
After=network.target

[Service]
User=www-data
Group=www-data
WorkingDirectory=/var/www/apitranslator
Environment="PATH=/var/www/apitranslator/venv/bin"
EnvironmentFile=/var/www/apitranslator/.env
ExecStart=/var/www/apitranslator/venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000

[Install]
WantedBy=multi-user.target
```

Start service:

```bash
sudo systemctl enable apitranslator
sudo systemctl start apitranslator
```

#### 4. Configure Nginx

Create `/etc/nginx/sites-available/apitranslator`:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    }
}
```

Enable site:

```bash
sudo ln -s /etc/nginx/sites-available/apitranslator /etc/nginx/sites-enabled/
sudo systemctl restart nginx
```

#### 5. Set Up SSL with Let's Encrypt

```bash
sudo apt install certbot python3-certbot-nginx
sudo certbot --nginx -d yourdomain.com
```

## Database Migrations

Run migrations on deployment:

```bash
# Check current migration
alembic current

# Upgrade to latest
alembic upgrade head

# Rollback if needed
alembic downgrade -1
```

## Monitoring

### Health Checks

Monitor the `/health` endpoint:

```bash
curl http://localhost:8000/health
```

### Logging

Application logs are written to stdout. Capture them with:

**Docker:**
```bash
docker logs -f apitranslator
```

**Systemd:**
```bash
journalctl -u apitranslator -f
```

### Monitoring Tools

- **Prometheus** - Metrics collection
- **Grafana** - Visualization
- **Sentry** - Error tracking
- **Datadog** - Full-stack monitoring

## Scaling

### Horizontal Scaling

Run multiple instances behind a load balancer:

```yaml
# docker-compose.yml
services:
  api:
    image: apitranslator:latest
    deploy:
      replicas: 3
```

### Database Scaling

- Use read replicas for read-heavy workloads
- Enable connection pooling (PgBouncer)
- Implement caching with Redis

### Caching Strategy

```python
# Add to app/core/cache.py
from redis import Redis

redis_client = Redis.from_url(settings.REDIS_URL)

def cache_translation(query: str, result: str):
    redis_client.setex(f"translation:{query}", 3600, result)
```

## Backup Strategy

### Database Backups

```bash
# Daily backup
pg_dump -h localhost -U postgres apitranslator | gzip > backup_$(date +%Y%m%d).sql.gz

# Automated backups with cron
0 2 * * * /usr/local/bin/backup_database.sh
```

### Application Backups

- Keep configuration files in version control
- Back up environment variables securely
- Document custom settings

## Security Hardening

1. **Use HTTPS only** - Redirect HTTP to HTTPS
2. **Set secure headers** - Use helmet or similar middleware
3. **Rate limiting** - Already implemented with SlowAPI
4. **Input validation** - Pydantic schemas handle this
5. **SQL injection prevention** - Use parameterized queries
6. **Secrets management** - Use AWS Secrets Manager, HashiCorp Vault, etc.
7. **Regular updates** - Keep dependencies updated

## CI/CD Pipeline

Example GitHub Actions workflow:

```yaml
name: Deploy

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest

    steps:
    - uses: actions/checkout@v2

    - name: Build Docker image
      run: docker build -t apitranslator .

    - name: Push to registry
      run: |
        echo ${{ secrets.DOCKER_PASSWORD }} | docker login -u ${{ secrets.DOCKER_USERNAME }} --password-stdin
        docker push apitranslator:latest

    - name: Deploy to production
      run: |
        ssh user@server 'cd /var/www/apitranslator && docker-compose pull && docker-compose up -d'
```

## Troubleshooting

### Container Won't Start

```bash
# Check logs
docker logs apitranslator

# Check environment
docker exec apitranslator env
```

### Database Connection Issues

```bash
# Test connection
psql -h HOST -U USER -d DATABASE

# Check firewall rules
sudo ufw status
```

### High Memory Usage

```bash
# Monitor processes
docker stats

# Limit container memory
docker run --memory="512m" apitranslator
```

## Post-Deployment

- [ ] Verify all endpoints work
- [ ] Check monitoring dashboards
- [ ] Test backup restoration
- [ ] Document any custom configurations
- [ ] Set up alerts for errors
- [ ] Train team on operations

## Support

For deployment assistance:
- Email: devops@example.com
- Slack: #apitranslator-ops
- Documentation: https://docs.apitranslator.com
