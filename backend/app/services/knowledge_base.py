"""
Knowledge Base service — RAG using Qdrant + OpenAI embeddings.

On startup:
  1. All benefit plans are embedded and upserted into Qdrant.
  2. At query time, the user message is embedded and the top-k most
     relevant plan chunks are retrieved and returned to the chat service.

Qdrant is required — the service will fail fast if it's unavailable.
"""
import json
import logging
from functools import lru_cache

from qdrant_client import AsyncQdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct, Filter,
    FieldCondition, MatchValue,
)

from app.config import settings
from app.services.llm_provider import get_llm_provider
from app.utils.data_loader import get_data_store

logger = logging.getLogger(__name__)

VECTOR_SIZE = 1536   # text-embedding-3-small output dimension


class KnowledgeBaseService:
    def __init__(self):
        # Support both local and Qdrant Cloud
        if settings.qdrant_api_key:
            self._client = AsyncQdrantClient(
                url=settings.qdrant_url,
                api_key=settings.qdrant_api_key,
            )
            logger.info("Using Qdrant Cloud at %s", settings.qdrant_url)
        else:
            self._client = AsyncQdrantClient(url=settings.qdrant_url)
            logger.info("Using Qdrant at %s", settings.qdrant_url)
        self._collection = settings.qdrant_collection

    async def initialize(self, force_reindex: bool = False):
        """Create collection and index all plans. Called once at startup."""
        collections = await self._client.get_collections()
        existing = [c.name for c in collections.collections]
        
        if force_reindex and self._collection in existing:
            logger.info("Force re-index requested. Deleting existing collection...")
            await self._client.delete_collection(collection_name=self._collection)
            existing.remove(self._collection)
        
        if self._collection not in existing:
            await self._client.create_collection(
                collection_name=self._collection,
                vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
            )
            logger.info("Created Qdrant collection: %s", self._collection)
            await self._index_plans()
        else:
            logger.info("Qdrant collection already exists: %s", self._collection)

    async def _index_plans(self):
        """Embed each plan AND point solution and upsert into Qdrant."""
        store = get_data_store()
        llm = get_llm_provider()
        
        # Index benefit plans
        plans = store.get_all_plans()
        points = []
        for idx, plan in enumerate(plans):
            text = self._plan_to_text(plan)
            vector = await llm.embed(text)
            points.append(PointStruct(
                id=idx,
                vector=vector,
                payload={
                    "type": "plan",
                    "plan_id": plan["plan_id"],
                    "plan_name": plan.get("plan_name", "")
                },
            ))
        
        # Index point solutions (programs)
        programs = store.get_all_point_solutions()
        for idx, program in enumerate(programs, start=len(plans)):
            text = self._program_to_text(program)
            vector = await llm.embed(text)
            points.append(PointStruct(
                id=idx,
                vector=vector,
                payload={
                    "type": "program",
                    "program_id": program["program_id"],
                    "program_name": program.get("name", "")
                },
            ))
        
        await self._client.upsert(collection_name=self._collection, points=points)
        logger.info("Indexed %d plans and %d programs into Qdrant", len(plans), len(programs))

    def _plan_to_text(self, plan: dict) -> str:
        """Convert a plan dict to a searchable text chunk."""
        parts = [
            plan.get("plan_name", ""),
            plan.get("plan_type", ""),
            plan.get("summary", ""),
            json.dumps(plan.get("cost_sharing", {})),
            json.dumps(plan.get("services", {})),
        ]
        return " ".join(filter(None, parts))[:3000]
    
    def _program_to_text(self, program: dict) -> str:
        """Convert a point solution program to a searchable text chunk."""
        parts = [
            program.get("name", ""),
            program.get("provider", ""),
            program.get("description", ""),
            json.dumps(program.get("covered_services", [])),
            f"Access: {program.get('access', '')}",
        ]
        return " ".join(filter(None, parts))[:3000]

    async def retrieve(self, query: str, top_k: int = 3) -> list[dict]:
        """Return the top-k most relevant plan/program dicts for the query."""
        store = get_data_store()
        llm = get_llm_provider()
        vector = await llm.embed(query)
        results = await self._client.search(
            collection_name=self._collection,
            query_vector=vector,
            limit=top_k,
        )
        
        # Retrieve actual plan or program objects based on type
        items = []
        for r in results:
            if r.payload.get("type") == "plan":
                plan = store.get_plan_by_id(r.payload["plan_id"])
                if plan:
                    items.append(plan)
            elif r.payload.get("type") == "program":
                program = store.get_point_solution_by_id(r.payload["program_id"])
                if program:
                    items.append(program)
        return items


@lru_cache(maxsize=1)
def get_kb_service() -> KnowledgeBaseService:
    return KnowledgeBaseService()
