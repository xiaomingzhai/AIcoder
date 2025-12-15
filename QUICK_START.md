# Quick Start Guide
## Multi-Agent AI-Assisted Text & Image Coding Platform

Get the platform up and running in 5 minutes!

---

## Prerequisites

- Docker and Docker Compose (recommended)
- OR: Python 3.11+, Node.js 18+, PostgreSQL 14+, Redis 6+

---

## Option 1: Docker Compose (Easiest)

### 1. Clone and Navigate
```bash
cd SoftwareE
```

### 2. Set Environment Variables
```bash
# Generate a secret key
python backend/scripts/generate_kek.py

# Copy and set in docker-compose.yml or .env file
```

### 3. Start Services
```bash
docker-compose up -d
```

### 4. Initialize Database
```bash
docker-compose exec backend python scripts/init_db.py
```

### 5. Create Admin User
```bash
docker-compose exec backend python scripts/create_admin.py admin@example.com password123
```

### 6. Access the Platform
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## Option 2: Manual Setup

### Backend Setup

```bash
# 1. Navigate to backend
cd backend

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Set up environment
cp .env.example .env
# Edit .env with your configuration

# 5. Generate KEK
python scripts/generate_kek.py
# Add the output to .env

# 6. Set up database
createdb coding_platform
alembic upgrade head

# 7. Create admin user
python scripts/create_admin.py admin@example.com password123

# 8. Start Redis (in separate terminal)
redis-server

# 9. Start Celery worker (in separate terminal)
celery -A app.celery_app worker --loglevel=info

# 10. Start FastAPI server
uvicorn app.main:app --reload
```

### Frontend Setup

```bash
# 1. Navigate to frontend
cd frontend

# 2. Install dependencies
npm install

# 3. Set up environment
cp .env.example .env.local
# Edit .env.local with your API URL

# 4. Start development server
npm run dev
```

---

## First Steps

1. **Login**
   - Go to http://localhost:3000
   - Login with your admin credentials

2. **Add API Key**
   - Go to Settings
   - Add your OpenAI/Anthropic/Google API key

3. **Create Project**
   - Click "New Project" on dashboard
   - Fill in project details

4. **Upload Data**
   - Go to project → Data tab
   - Upload CSV/XLSX file
   - Map columns

5. **Configure Coding Scheme**
   - Go to Coding Schemes tab
   - Create codes and definitions

6. **Set Up AI Agents**
   - Go to AI Agents tab
   - Create agents with prompt templates
   - Design pipeline

7. **Run AI Coding**
   - Click "Run AI Coding" button
   - Monitor progress

8. **Human Coding**
   - Go to Coding tab
   - Select items to code
   - Annotate and submit

9. **Evaluate**
   - Go to Evaluation tab
   - Compute metrics
   - View visualizations

---

## Troubleshooting

### Backend won't start
- Check PostgreSQL is running
- Verify DATABASE_URL in .env
- Check Redis is running

### Frontend can't connect
- Verify NEXT_PUBLIC_API_URL in .env.local
- Check backend is running on correct port
- Check CORS settings

### Celery tasks not running
- Verify Redis connection
- Check CELERY_BROKER_URL
- Check worker logs

### Database errors
- Run migrations: `alembic upgrade head`
- Check database connection
- Verify user permissions

---

## Next Steps

- Read the full README.md for detailed documentation
- Check CONTRACTS.md for API reference
- Review DESIGN_SPEC.md for UI guidelines
- See DEPLOYMENT_GUIDE.md for production setup

---

**You're all set! Start coding! 🚀**

