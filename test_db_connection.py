#!/usr/bin/env python3
import asyncio
from app.database import db_health_check, Session
from sqlalchemy import text

async def test_connection():
    """Test PostgreSQL connection"""
    try:
        print("Testing database connection...")
        await db_health_check()
        
        # Test basic query
        async with Session() as session:
            result = await session.execute(text("SELECT version();"))
            version = result.scalar()
            print(f"PostgreSQL Version: {version}")
            
        print("✅ Database connection successful!")
        
    except Exception as e:
        print(f"❌ Database connection failed: {e}")

if __name__ == "__main__":
    asyncio.run(test_connection())