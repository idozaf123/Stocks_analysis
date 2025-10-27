# Deployment Guide

Complete guide for deploying the Stock Analysis Platform to production.

## Table of Contents
1. [Deployment Options](#deployment-options)
2. [Prerequisites](#prerequisites)
3. [Environment Setup](#environment-setup)
4. [Docker Deployment](#docker-deployment)
5. [Cloud Deployment](#cloud-deployment)
6. [Production Checklist](#production-checklist)
7. [Monitoring & Maintenance](#monitoring--maintenance)

## Deployment Options

### Option 1: Docker Compose (Recommended for Getting Started)
- **Best for:** Development, small deployments, testing
- **Cost:** $50-100/month (single VPS)
- **Complexity:** Low
- **Scalability:** Limited

### Option 2: AWS ECS/EKS
- **Best for:** Production, scalable deployments
- **Cost:** $200-500/month (small-medium scale)
- **Complexity:** Medium
- **Scalability:** High

### Option 3: Vercel + Cloud Services
- **Best for:** Serverless, minimal ops
- **Cost:** $150-300/month
- **Complexity:** Low
- **Scalability:** High

## Prerequisites

### System Requirements
- **OS:** Linux (Ubuntu 22.04 LTS recommended)
- **RAM:** Minimum 8GB, Recommended 16GB
- **Storage:** Minimum 50GB SSD
- **CPU:** 4 cores minimum

### Software Requirements
- Docker 24+ and Docker Compose 2+
- Node.js 18+ LTS
- Python 3.11+
- PostgreSQL 15+
- Redis 7+
- NGINX (for reverse proxy)

### API Keys Required
- Alpha Vantage API key (or alternative)
- Polygon.io API key (optional, for real-time)
- Email service credentials (for alerts)

## Environment Setup

### 1. Clone Repository
```bash
git clone https://github.com/your-org/stocks-analysis.git
cd stocks-analysis
```

### 2. Configure Environment Variables

Create production `.env` file:
```bash
# Copy example
cp .env.example .env.production

# Edit with production values
nano .env.production
```

**Critical Production Variables:**
```bash
# Database (use managed service in production)
DATABASE_URL=postgresql://user:password@prod-db.amazonaws.com:5432/stocks
DATABASE_HOST=prod-db.amazonaws.com
DATABASE_PORT=5432
DATABASE_NAME=stocks_analysis
DATABASE_USER=stocks_user
DATABASE_PASSWORD=<strong_password_here>

# Redis (use managed service)
REDIS_URL=redis://:password@prod-redis.amazonaws.com:6379
REDIS_HOST=prod-redis.amazonaws.com
REDIS_PORT=6379
REDIS_PASSWORD=<redis_password>

# API Keys
ALPHA_VANTAGE_API_KEY=<your_premium_key>
POLYGON_API_KEY=<your_polygon_key>

# JWT (generate strong secrets)
JWT_SECRET=<generate_with_openssl_rand_-hex_64>
JWT_REFRESH_SECRET=<generate_with_openssl_rand_-hex_64>

# Application
NODE_ENV=production
FRONTEND_URL=https://your-domain.com
ANALYSIS_ENGINE_URL=http://analysis-engine:8001
DATA_INTEGRATION_URL=http://data-integration:8002

# Security
ALLOWED_ORIGINS=https://your-domain.com,https://www.your-domain.com
CORS_ENABLED=true

# Logging
LOG_LEVEL=info
SENTRY_DSN=<your_sentry_dsn>
```

### 3. Generate Secrets
```bash
# JWT secrets
openssl rand -hex 64

# Database password
openssl rand -base64 32
```

## Docker Deployment

### Docker Compose Setup

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  # PostgreSQL Database
  postgres:
    image: timescale/timescaledb:latest-pg15
    container_name: stocks_postgres
    environment:
      POSTGRES_DB: stocks_analysis
      POSTGRES_USER: ${DATABASE_USER}
      POSTGRES_PASSWORD: ${DATABASE_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
      - ./database/schema.sql:/docker-entrypoint-initdb.d/schema.sql
    ports:
      - "5432:5432"
    restart: unless-stopped
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DATABASE_USER}"]
      interval: 10s
      timeout: 5s
      retries: 5

  # Redis Cache
  redis:
    image: redis:7-alpine
    container_name: stocks_redis
    command: redis-server --requirepass ${REDIS_PASSWORD}
    volumes:
      - redis_data:/data
    ports:
      - "6379:6379"
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "redis-cli", "ping"]
      interval: 10s
      timeout: 3s
      retries: 5

  # Data Integration Service
  data-integration:
    build:
      context: ./backend/data-integration
      dockerfile: Dockerfile
    container_name: stocks_data_integration
    environment:
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - ALPHA_VANTAGE_API_KEY=${ALPHA_VANTAGE_API_KEY}
      - POLYGON_API_KEY=${POLYGON_API_KEY}
    depends_on:
      postgres:
        condition: service_healthy
      redis:
        condition: service_healthy
    ports:
      - "8002:8002"
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8002/"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Analysis Engine Service
  analysis-engine:
    build:
      context: ./backend/analysis-engine
      dockerfile: Dockerfile
    container_name: stocks_analysis_engine
    environment:
      - DATA_INTEGRATION_URL=http://data-integration:8002
    depends_on:
      - data-integration
    ports:
      - "8001:8001"
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8001/"]
      interval: 30s
      timeout: 10s
      retries: 3

  # API Gateway
  api-gateway:
    build:
      context: ./backend/api-gateway
      dockerfile: Dockerfile
    container_name: stocks_api_gateway
    environment:
      - NODE_ENV=production
      - DATABASE_URL=${DATABASE_URL}
      - REDIS_URL=${REDIS_URL}
      - JWT_SECRET=${JWT_SECRET}
      - ANALYSIS_ENGINE_URL=http://analysis-engine:8001
      - DATA_INTEGRATION_URL=http://data-integration:8002
    depends_on:
      - postgres
      - redis
      - analysis-engine
      - data-integration
    ports:
      - "3001:3001"
    restart: unless-stopped

  # Frontend (Next.js)
  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
      args:
        - NEXT_PUBLIC_API_URL=https://api.your-domain.com
    container_name: stocks_frontend
    environment:
      - NODE_ENV=production
    ports:
      - "3000:3000"
    restart: unless-stopped
    depends_on:
      - api-gateway

  # NGINX Reverse Proxy
  nginx:
    image: nginx:alpine
    container_name: stocks_nginx
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
      - ./ssl:/etc/nginx/ssl:ro
    ports:
      - "80:80"
      - "443:443"
    depends_on:
      - frontend
      - api-gateway
    restart: unless-stopped

volumes:
  postgres_data:
  redis_data:

networks:
  default:
    name: stocks_network
```

### Dockerfiles

**Backend Services Dockerfile:**
```dockerfile
# backend/data-integration/Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    build-essential \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Install TA-Lib
RUN curl -L http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz | tar xz && \
    cd ta-lib && \
    ./configure --prefix=/usr && \
    make && \
    make install && \
    cd .. && \
    rm -rf ta-lib

# Copy requirements
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application
COPY . .

EXPOSE 8002

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8002"]
```

**Frontend Dockerfile:**
```dockerfile
# frontend/Dockerfile
FROM node:18-alpine AS builder

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .
RUN npm run build

FROM node:18-alpine AS runner

WORKDIR /app

ENV NODE_ENV production

COPY --from=builder /app/public ./public
COPY --from=builder /app/.next/standalone ./
COPY --from=builder /app/.next/static ./.next/static

EXPOSE 3000

CMD ["node", "server.js"]
```

### NGINX Configuration

Create `nginx.conf`:
```nginx
events {
    worker_connections 1024;
}

http {
    upstream frontend {
        server frontend:3000;
    }

    upstream api {
        server api-gateway:3001;
    }

    # Rate limiting
    limit_req_zone $binary_remote_addr zone=api_limit:10m rate=100r/m;
    limit_req_zone $binary_remote_addr zone=general_limit:10m rate=1000r/m;

    server {
        listen 80;
        server_name your-domain.com www.your-domain.com;

        # Redirect to HTTPS
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name your-domain.com www.your-domain.com;

        # SSL Configuration
        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;
        ssl_protocols TLSv1.2 TLSv1.3;
        ssl_ciphers HIGH:!aNULL:!MD5;
        ssl_prefer_server_ciphers on;

        # Security Headers
        add_header X-Frame-Options "SAMEORIGIN" always;
        add_header X-Content-Type-Options "nosniff" always;
        add_header X-XSS-Protection "1; mode=block" always;
        add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;

        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection 'upgrade';
            proxy_set_header Host $host;
            proxy_cache_bypass $http_upgrade;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;

            limit_req zone=general_limit burst=20 nodelay;
        }

        # API
        location /api/ {
            proxy_pass http://api;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection 'upgrade';
            proxy_set_header Host $host;
            proxy_cache_bypass $http_upgrade;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;

            limit_req zone=api_limit burst=10 nodelay;
        }

        # WebSocket
        location /ws/ {
            proxy_pass http://api;
            proxy_http_version 1.1;
            proxy_set_header Upgrade $http_upgrade;
            proxy_set_header Connection "Upgrade";
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
            proxy_read_timeout 86400;
        }
    }
}
```

### Deploy with Docker Compose

```bash
# Build images
docker-compose -f docker-compose.prod.yml build

# Start services
docker-compose -f docker-compose.prod.yml up -d

# Check status
docker-compose -f docker-compose.prod.yml ps

# View logs
docker-compose -f docker-compose.prod.yml logs -f

# Stop services
docker-compose -f docker-compose.prod.yml down
```

## Cloud Deployment (AWS)

### Architecture Overview
```
Internet → ALB → ECS Services
                   ├─ Frontend (Fargate)
                   ├─ API Gateway (Fargate)
                   ├─ Analysis Engine (Fargate)
                   └─ Data Integration (Fargate)

Data Layer:
- RDS PostgreSQL (Multi-AZ)
- ElastiCache Redis (Cluster)
- S3 (Static assets, logs)
```

### AWS Services Needed
1. **Compute:** ECS with Fargate
2. **Database:** RDS PostgreSQL
3. **Cache:** ElastiCache Redis
4. **Load Balancer:** Application Load Balancer
5. **Storage:** S3
6. **CDN:** CloudFront
7. **Monitoring:** CloudWatch
8. **Secrets:** Secrets Manager

### Terraform Setup (Infrastructure as Code)

Create `terraform/main.tf`:
```hcl
provider "aws" {
  region = "us-east-1"
}

# VPC
module "vpc" {
  source = "terraform-aws-modules/vpc/aws"

  name = "stocks-analysis-vpc"
  cidr = "10.0.0.0/16"

  azs             = ["us-east-1a", "us-east-1b", "us-east-1c"]
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24", "10.0.3.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24", "10.0.103.0/24"]

  enable_nat_gateway = true
  enable_vpn_gateway = false
}

# RDS PostgreSQL
resource "aws_db_instance" "postgres" {
  identifier           = "stocks-analysis-db"
  engine              = "postgres"
  engine_version      = "15.4"
  instance_class      = "db.t3.medium"
  allocated_storage   = 100
  storage_type        = "gp3"

  db_name  = "stocks_analysis"
  username = var.db_username
  password = var.db_password

  multi_az               = true
  publicly_accessible    = false
  vpc_security_group_ids = [aws_security_group.rds.id]
  db_subnet_group_name   = aws_db_subnet_group.main.name

  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "mon:04:00-mon:05:00"

  skip_final_snapshot = false
  final_snapshot_identifier = "stocks-analysis-final-snapshot"
}

# ElastiCache Redis
resource "aws_elasticache_cluster" "redis" {
  cluster_id           = "stocks-analysis-redis"
  engine              = "redis"
  node_type           = "cache.t3.micro"
  num_cache_nodes     = 1
  parameter_group_name = "default.redis7"
  port                = 6379

  subnet_group_name    = aws_elasticache_subnet_group.main.name
  security_group_ids   = [aws_security_group.redis.id]
}

# ECS Cluster
resource "aws_ecs_cluster" "main" {
  name = "stocks-analysis-cluster"

  setting {
    name  = "containerInsights"
    value = "enabled"
  }
}

# Application Load Balancer
resource "aws_lb" "main" {
  name               = "stocks-analysis-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb.id]
  subnets            = module.vpc.public_subnets

  enable_deletion_protection = true
}
```

### Deployment Steps

1. **Initialize Terraform:**
```bash
cd terraform
terraform init
terraform plan
terraform apply
```

2. **Push Docker Images to ECR:**
```bash
# Login to ECR
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and push
docker build -t stocks-analysis-frontend ./frontend
docker tag stocks-analysis-frontend:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/stocks-analysis-frontend:latest
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/stocks-analysis-frontend:latest
```

3. **Deploy ECS Services:**
```bash
aws ecs update-service --cluster stocks-analysis-cluster --service frontend --force-new-deployment
```

## Production Checklist

### Security
- [ ] SSL certificates installed and configured
- [ ] All secrets in environment variables or secret manager
- [ ] Database backups enabled (daily)
- [ ] Redis persistence configured
- [ ] Rate limiting enabled
- [ ] CORS properly configured
- [ ] Security headers added
- [ ] WAF rules configured (if using CloudFront)
- [ ] DDoS protection enabled

### Performance
- [ ] Database indexes created
- [ ] Redis caching configured
- [ ] CDN configured for static assets
- [ ] Image optimization enabled
- [ ] Compression enabled (gzip/brotli)
- [ ] Database connection pooling
- [ ] API response caching

### Monitoring
- [ ] Application logs configured
- [ ] Error tracking (Sentry)
- [ ] Uptime monitoring
- [ ] Performance monitoring (APM)
- [ ] Database monitoring
- [ ] Alert rules configured

### Backup & Recovery
- [ ] Database backup strategy
- [ ] Disaster recovery plan
- [ ] Rollback procedure documented
- [ ] Data retention policy

## Monitoring & Maintenance

### Health Checks

Monitor these endpoints:
```bash
# Services
curl https://your-domain.com/api/health
curl https://api.your-domain.com/health

# Database
psql -h db-host -U user -c "SELECT 1"

# Redis
redis-cli ping
```

### Log Aggregation

**CloudWatch Logs:**
```bash
aws logs tail /aws/ecs/stocks-analysis --follow
```

**Local logs:**
```bash
docker-compose logs -f --tail=100 api-gateway
```

### Backup Procedures

**Database backup:**
```bash
# Manual backup
pg_dump -h <db-host> -U <user> stocks_analysis > backup_$(date +%Y%m%d).sql

# Restore
psql -h <db-host> -U <user> stocks_analysis < backup_20240115.sql
```

### Scaling

**Horizontal scaling (Docker Compose):**
```bash
docker-compose -f docker-compose.prod.yml up -d --scale api-gateway=3
```

**ECS scaling:**
```bash
aws ecs update-service --cluster stocks-analysis-cluster --service api-gateway --desired-count 3
```

### Updates & Rollbacks

**Zero-downtime deployment:**
```bash
# Pull latest code
git pull origin main

# Build new images
docker-compose -f docker-compose.prod.yml build

# Rolling update
docker-compose -f docker-compose.prod.yml up -d --no-deps api-gateway
```

**Rollback:**
```bash
# Rollback to previous version
docker-compose -f docker-compose.prod.yml up -d --no-deps --force-recreate api-gateway
```

## Cost Optimization

### Monthly Cost Estimates

**Small Deployment (< 1000 users):**
- AWS EC2 (t3.large): $75
- RDS PostgreSQL (db.t3.small): $35
- ElastiCache Redis (cache.t3.micro): $15
- ALB: $20
- Data Transfer: $10
- API Services: $100
**Total: ~$255/month**

**Medium Deployment (1000-10,000 users):**
- ECS Fargate (3 tasks): $150
- RDS PostgreSQL (db.t3.medium, Multi-AZ): $140
- ElastiCache Redis (cache.t3.small): $50
- ALB: $20
- CloudFront: $30
- Data Transfer: $50
- API Services: $200
**Total: ~$640/month**

### Cost Reduction Tips
1. Use Reserved Instances for predictable workloads
2. Enable auto-scaling to match demand
3. Use S3 lifecycle policies for logs
4. Optimize API usage with caching
5. Use spot instances for non-critical tasks

## Support & Troubleshooting

### Common Issues

**Issue: High memory usage**
- Solution: Increase container memory or scale horizontally

**Issue: Database connection pool exhausted**
- Solution: Increase max connections or add read replicas

**Issue: API rate limits hit**
- Solution: Implement better caching or upgrade API plan

### Getting Help
- Documentation: https://docs.your-platform.com
- GitHub Issues: https://github.com/your-org/stocks-analysis/issues
- Discord: https://discord.gg/your-community
- Email: support@your-platform.com
