import sys
import os
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError

# Ensure the parent directory is in the path to resolve imports correctly
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.config.config import settings
from backend.database.db import Base, engine
from backend.models.interaction import HCPInteraction

def test_connection():
    # Hide password in logs
    masked_url = settings.DATABASE_URL
    try:
        parts = settings.DATABASE_URL.split('@')
        user_pass = parts[0].split('//')[-1]
        password = user_pass.split(':')[-1]
        masked_url = settings.DATABASE_URL.replace(f":{password}@", ":****@")
    except Exception:
        pass

    print(f"Attempting to connect to PostgreSQL: {masked_url}")
    try:
        # Test connection
        conn = engine.connect()
        print("Connection check: SUCCESS")
        conn.close()
        
        # Test schema generation
        print("Generating database tables if not already present...")
        Base.metadata.create_all(bind=engine)
        print("Database schema generation: SUCCESS")
        
        # Test seeding check
        from backend.database.db import SessionLocal
        from backend.models.interaction import HCPInteraction
        db = SessionLocal()
        try:
            count = db.query(HCPInteraction).count()
            print(f"Current HCP interaction record count in database: {count}")
        finally:
            db.close()
            
        print("\n--- ALL LOCAL POSTGRESQL VERIFICATIONS PASSED SUCCESSFULLY ---")
        return True
    except OperationalError as e:
        print("\n=== DATABASE CONNECTION EXCEPTION ===")
        print(f"Error description: {e}")
        print("\nAction Required:")
        print("1. Ensure PostgreSQL service is running on Windows (Start -> Services -> search for 'postgresql').")
        print("2. Ensure the database 'crm_db' has been created. Connect to psql and run: CREATE DATABASE crm_db;")
        print("3. Check credentials. Update the password in '.env' and 'backend/.env' (replace '<YOUR_PASSWORD>' with your postgres password).")
        return False

if __name__ == "__main__":
    test_connection()
