# Deployment Guide
## Multi-Agent AI-Assisted Text & Image Coding Platform

This guide provides step-by-step instructions for deploying the platform to production.

---

## Prerequisites

- Python 3.11+
- Node.js 18+
- PostgreSQL 14+
- Redis 6+
- AWS S3 or GCP Cloud Storage account
- Domain name (optional, for production)

---

## Backend Deployment

### 1. Environment Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Environment Variables

Create `.env` file:

```bash
# Application
APP_NAME=Multi-Agent Coding Platform
DEBUG=False
ENVIRONMENT=production

# Database
DATABASE_URL=postgresql+asyncpg://user:password@host:5432/coding_platform

# JWT
SECRET_KEY=<generate-strong-secret-key>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=60

# Encryption (Generate with: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())")
KEY_ENCRYPTION_KEY=<generated-kek>

# Celery
CELERY_BROKER_URL=redis://localhost:6379/0
CELERY_RESULT_BACKEND=redis://localhost:6379/0

# Object Storage (Choose one)
STORAGE_PROVIDER=s3
AWS_ACCESS_KEY_ID=<your-key>
AWS_SECRET_ACCESS_KEY=<your-secret>
AWS_REGION=us-east-1
AWS_S3_BUCKET=<your-bucket>

# Or for GCS:
# STORAGE_PROVIDER=gcs
# GCS_BUCKET=<your-bucket>
# GCS_CREDENTIALS_PATH=/path/to/credentials.json

# CORS
CORS_ORIGINS=["https://yourdomain.com"]
```

### 3. Database Setup

```bash
# Create database
createdb coding_platform

# Run migrations
alembic upgrade head
```

### 4. Start Services

```bash
# Start Redis
redis-server

# Start Celery worker (in separate terminal)
celery -A app.celery_app worker --loglevel=info

# Start FastAPI server
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

### 5. Production Deployment (Recommended)

**Using Gunicorn:**
```bash
pip install gunicorn
gunicorn app.main:app -w 4 -k uvicorn.workers.UvicornWorker --bind 0.0.0.0:8000
```

**Using Docker:**
```dockerfile
# Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

---

## Frontend Deployment

### 1. Environment Setup

```bash
cd frontend
npm install
```

### 2. Environment Variables

Create `.env.local`:

```bash
NEXT_PUBLIC_API_URL=https://api.yourdomain.com/api/v1
```

### 3. Build

```bash
npm run build
```

### 4. Start Production Server

```bash
npm start
```

### 5. Production Deployment

**Using Vercel (Recommended for Next.js):**
```bash
npm install -g vercel
vercel
```

**Using Docker:**
```dockerfile
FROM node:18-alpine
WORKDIR /app
COPY package*.json ./
RUN npm install
COPY . .
RUN npm run build
CMD ["npm", "start"]
```

---

## Docker Compose (Full Stack)

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  db:
    image: postgres:14
    environment:
      POSTGRES_DB: coding_platform
      POSTGRES_USER: user
      POSTGRES_PASSWORD: password
    volumes:
      - postgres_data:/var/lib/postgresql/data

  redis:
    image: redis:6-alpine

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      DATABASE_URL: postgresql+asyncpg://user:password@db:5432/coding_platform
      CELERY_BROKER_URL: redis://redis:6379/0
    depends_on:
      - db
      - redis

  celery:
    build: ./backend
    command: celery -A app.celery_app worker --loglevel=info
    environment:
      DATABASE_URL: postgresql+asyncpg://user:password@db:5432/coding_platform
      CELERY_BROKER_URL: redis://redis:6379/0
    depends_on:
      - db
      - redis

  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      NEXT_PUBLIC_API_URL: http://backend:8000/api/v1

volumes:
  postgres_data:
```

---

## Security Checklist

- [ ] Change all default passwords
- [ ] Use strong SECRET_KEY (32+ characters)
- [ ] Generate secure KEY_ENCRYPTION_KEY
- [ ] Enable HTTPS/TLS
- [ ] Configure CORS properly
- [ ] Set up firewall rules
- [ ] Use environment variables (never commit secrets)
- [ ] Enable database backups
- [ ] Set up monitoring and logging
- [ ] Configure rate limiting
- [ ] Use secret manager for KEK (AWS KMS, GCP Secrets Manager)

---

## Monitoring

### Health Checks

- Backend: `GET /health`
- Frontend: Check Next.js health endpoint
- Database: Connection pool status
- Redis: Connection status
- Celery: Worker status

### Logging

- Backend logs: Application logs via Python logging
- Frontend logs: Browser console + server logs
- Task logs: Celery worker logs

---

## Scaling

### Horizontal Scaling

- **Backend:** Run multiple FastAPI instances behind load balancer
- **Celery:** Add more workers: `celery -A app.celery_app worker --concurrency=4`
- **Database:** Use read replicas for read-heavy operations
- **Redis:** Use Redis Cluster for high availability

### Vertical Scaling

- Increase database connection pool size
- Increase Celery worker concurrency
- Add more memory for large file processing

---

## Backup Strategy

1. **Database:** Daily automated backups
2. **Object Storage:** Enable versioning
3. **Configuration:** Version control all configs
4. **API Keys:** Encrypted backups (never plaintext)

---

## Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check DATABASE_URL format
   - Verify PostgreSQL is running
   - Check firewall rules

2. **Celery Tasks Not Running**
   - Verify Redis connection
   - Check worker logs
   - Ensure tasks are imported

3. **File Upload Failures**
   - Check object storage credentials
   - Verify bucket permissions
   - Check file size limits

4. **API Key Decryption Errors**
   - Verify KEY_ENCRYPTION_KEY is set
   - Check key format (must be valid Fernet key)

---

## Support

For issues or questions, refer to:
- README.md - Setup instructions
- CONTRACTS.md - API documentation
- PRD.md - Requirements and specifications

---

**Platform is ready for production deployment!** 🚀

