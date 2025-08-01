#!/usr/bin/env python3
"""
Database Setup Script
Initializes the database and imports sample data
"""

import asyncio
import sys
from pathlib import Path

# Add the backend directory to the Python path
backend_dir = Path(__file__).parent
sys.path.insert(0, str(backend_dir))

from app.core.database import create_tables
from scripts.import_csv_data import main as import_data
from scripts.generate_sample_data import main as generate_sample_data

async def setup_database():
    """Setup database and import data"""
    print("🚀 Setting up KP RAG Dashboard Database")
    print("=" * 50)
    
    try:
        # Create database tables
        print("📋 Creating database tables...")
        await create_tables()
        print("✅ Database tables created successfully")
        
        # Generate sample data if needed
        print("\n📊 Generating sample data...")
        generate_sample_data()
        print("✅ Sample data generated")
        
        # Import data from CSV files
        print("\n📥 Importing data from CSV files...")
        await import_data()
        print("✅ Data import completed")
        
        print("\n🎉 Database setup completed successfully!")
        print("\nYou can now start the backend server with:")
        print("cd backend && uvicorn app.main:app --reload")
        
    except Exception as e:
        print(f"❌ Database setup failed: {e}")
        sys.exit(1)

if __name__ == "__main__":
    asyncio.run(setup_database()) 