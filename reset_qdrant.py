"""
Script to delete and recreate Qdrant collection.
Run this after code changes to force re-indexing.
"""
import asyncio
from qdrant_client import AsyncQdrantClient
from dotenv import load_dotenv
import os

load_dotenv()

async def reset_collection():
    client = AsyncQdrantClient(
        url=os.getenv("QDRANT_URL"),
        api_key=os.getenv("QDRANT_API_KEY")
    )
    
    collection_name = os.getenv("QDRANT_COLLECTION", "benefit_plans")
    
    try:
        # Delete existing collection
        await client.delete_collection(collection_name=collection_name)
        print(f"✅ Deleted collection: {collection_name}")
    except Exception as e:
        print(f"⚠️  Collection doesn't exist or error: {e}")
    
    print(f"✅ Collection reset complete. Restart the server to re-index.")
    await client.close()

if __name__ == "__main__":
    asyncio.run(reset_collection())
