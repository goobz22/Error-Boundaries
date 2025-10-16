"""
Knowledge Base system for Error Boundaries game engine.

This package provides semantic search, concept graphs, and change tracking
for the bot orchestration system.
"""

from .knowledge_base import KnowledgeBase
from .embeddings import (
    generate_embedding,
    generate_embeddings,
    get_embedding_generator,
    EmbeddingGenerator
)
from .graph_db import GraphDB

__all__ = [
    'KnowledgeBase',
    'generate_embedding',
    'generate_embeddings',
    'get_embedding_generator',
    'EmbeddingGenerator',
    'GraphDB'
]

__version__ = '1.0.0'
