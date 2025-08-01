# 🚀 KP RAG Dashboard Setup Guide

This guide will help you set up the database and import data for the KP RAG Dashboard.

## 📋 Prerequisites

1. **Python 3.9+** installed
2. **PostgreSQL** database running
3. **Environment variables** configured (see `.env.example`)

## 🔧 Quick Setup

### 1. Install Dependencies

```bash
cd backend
pip install -r requirements.txt
```

### 2. Configure Environment

Create a `.env` file in the backend directory:

```env
# Database
DATABASE_URL=postgresql+asyncpg://username:password@localhost:5432/kp_rag_db

# OpenAI
OPENAI_API_KEY=your_openai_api_key_here

# Pinecone
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_INDEX_NAME=knowledge-articles

# Environment
ENVIRONMENT=development
```

### 3. Setup Database and Import Data

```bash
# Run the setup script
python setup_database.py
```

This will:
- ✅ Create database tables
- ✅ Generate sample query analysis data
- ✅ Import articles from your CSV file
- ✅ Create sample chat sessions

### 4. Start the Backend Server

```bash
uvicorn app.main:app --reload
```

The API will be available at `http://localhost:8000`

## 📊 Data Sources

The system will import data from:

1. **Articles CSV**: `KP_RAG/Knowledge_Handling/articles_export_cleaned.csv`
2. **Generated Sample Data**: `backend/query_analysis_results.csv`

## 🔍 Verification

After setup, you can verify the data import:

1. **Check API endpoints**:
   - `GET http://localhost:8000/api/v1/articles/` - List articles
   - `GET http://localhost:8000/api/v1/analysis/dashboard/kpis` - Dashboard KPIs

2. **Check database tables**:
   ```sql
   SELECT COUNT(*) FROM articles;
   SELECT COUNT(*) FROM query_analysis_results;
   SELECT COUNT(*) FROM chat_sessions;
   ```

## 🛠️ Manual Setup (Alternative)

If you prefer to run steps manually:

### 1. Create Tables Only

```bash
python -c "
import asyncio
from app.core.database import create_tables
asyncio.run(create_tables())
"
```

### 2. Generate Sample Data

```bash
python scripts/generate_sample_data.py
```

### 3. Import CSV Data

```bash
python scripts/import_csv_data.py
```

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Error**:
   - Check your `DATABASE_URL` in `.env`
   - Ensure PostgreSQL is running
   - Verify database exists

2. **Import Errors**:
   - Check CSV file paths
   - Verify CSV column names match expected format
   - Check file permissions

3. **Missing Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Logs

Check the console output for detailed logs during setup. The script will show:
- ✅ Success messages for each step
- ⚠️ Warnings for missing files
- ❌ Error messages with details

## 📈 Next Steps

After successful setup:

1. **Start Frontend**: `cd ui2 && npm run dev`
2. **Test API**: Visit `http://localhost:8000/docs`
3. **Access Dashboard**: Visit `http://localhost:3000`

## 🔄 Re-running Setup

To re-run the setup (e.g., after schema changes):

```bash
# Drop and recreate tables
python -c "
import asyncio
from app.core.database import engine
asyncio.run(engine.execute('DROP SCHEMA public CASCADE; CREATE SCHEMA public;'))
"

# Run setup again
python setup_database.py
```

---

**Need Help?** Check the main README.md or create an issue in the repository. 