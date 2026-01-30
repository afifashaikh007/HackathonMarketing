"""
Database connection and configuration using Motor (async MongoDB driver)
"""
from motor.motor_asyncio import AsyncIOMotorClient
import os
from dotenv import load_dotenv

load_dotenv()

# MongoDB connection string
MONGODB_URL = os.getenv('MONGODB_URL', 'mongodb://localhost:27017/')
DATABASE_NAME = os.getenv('DATABASE_NAME', 'campaignforge')
# If True, app will start even when MongoDB fails (uses in-memory storage)
MONGODB_OPTIONAL = os.getenv('MONGODB_OPTIONAL', 'true').lower() in ('1', 'true', 'yes')
# Dev only: set to 1/true to work around Atlas "tlsv1 alert internal error" on Windows
MONGODB_TLS_INSECURE = os.getenv('MONGODB_TLS_INSECURE', '').lower() in ('1', 'true', 'yes')

# Global database connection
client = None
database = None


async def connect_to_mongo():
    """Connect to MongoDB. On failure, leaves client/database as None so app uses in-memory storage."""
    global client, database
    try:
        connect_kwargs = {}
        if 'mongodb+srv://' in MONGODB_URL:
            connect_kwargs['tls'] = True
            connect_kwargs['serverSelectionTimeoutMS'] = 10000
            # On Windows, Atlas often fails with "tlsv1 alert internal error". This workaround helps.
            if MONGODB_TLS_INSECURE:
                connect_kwargs['tlsAllowInvalidCertificates'] = True
        client = AsyncIOMotorClient(MONGODB_URL, **connect_kwargs)
        database = client[DATABASE_NAME]
        await client.admin.command('ping')
        print(f"✅ Connected to MongoDB: {DATABASE_NAME}")
        return database
    except Exception as e:
        print(f"❌ Error connecting to MongoDB: {str(e)}")
        client = None
        database = None
        if not MONGODB_OPTIONAL:
            raise
        print("⚠️ Continuing without MongoDB (in-memory storage). Set MONGODB_OPTIONAL=false to fail startup.")
        print("   To try fixing Atlas SSL on Windows, add to backend/.env:  MONGODB_TLS_INSECURE=true")
        return None

async def close_mongo_connection():
    """Close MongoDB connection"""
    global client
    if client is not None:
        client.close()
        print("MongoDB connection closed")

def get_database():
    """Get database instance"""
    return database

def get_clients_collection():
    """Get clients collection"""
    db = get_database()
    return db.clients if db is not None else None

def get_content_collection():
    """Get content collection"""
    db = get_database()
    return db.content if db is not None else None

def get_campaigns_collection():
    """Get campaigns collection"""
    db = get_database()
    return db.campaigns if db is not None else None
