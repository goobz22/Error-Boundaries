"""
Embedding utilities for the Knowledge Base system.
Provides functions to generate embeddings from text for semantic search.
"""

import hashlib
import json
from typing import List, Union
import numpy as np


class EmbeddingGenerator:
    """
    Generates embeddings for text using a simple but effective method.
    Can be replaced with more sophisticated models (sentence-transformers, OpenAI, etc.)
    """

    def __init__(self, embedding_dim: int = 384):
        """
        Initialize the embedding generator.

        Args:
            embedding_dim: Dimensionality of the embeddings
        """
        self.embedding_dim = embedding_dim
        self._word_vectors = {}
        self._initialize_word_vectors()

    def _initialize_word_vectors(self):
        """Initialize a simple word vector space using hash-based seeding."""
        # Common game development terms to seed the vector space
        game_dev_vocabulary = [
            'game', 'player', 'level', 'score', 'health', 'enemy', 'quest', 'objective',
            'sprite', 'texture', 'render', 'camera', 'viewport', 'layer', 'particle',
            'collision', 'physics', 'damage', 'combat', 'inventory', 'item', 'npc',
            'story', 'dialogue', 'character', 'choice', 'cutscene', 'narrative',
            'win', 'lose', 'condition', 'mechanic', 'system', 'component', 'entity',
            'action', 'state', 'event', 'trigger', 'animation', 'sound', 'music',
            'ui', 'hud', 'menu', 'button', 'input', 'control', 'keyboard', 'mouse',
            'save', 'load', 'checkpoint', 'respawn', 'death', 'victory', 'defeat'
        ]

        for word in game_dev_vocabulary:
            self._word_vectors[word.lower()] = self._generate_vector_for_word(word)

    def _generate_vector_for_word(self, word: str) -> np.ndarray:
        """Generate a deterministic vector for a word using hash seeding."""
        # Use hash to seed random number generator for deterministic vectors
        seed = int(hashlib.md5(word.lower().encode()).hexdigest(), 16) % (2**32)
        rng = np.random.RandomState(seed)
        vector = rng.randn(self.embedding_dim)
        # Normalize
        return vector / np.linalg.norm(vector)

    def _get_word_vector(self, word: str) -> np.ndarray:
        """Get or generate vector for a word."""
        word_lower = word.lower()
        if word_lower not in self._word_vectors:
            self._word_vectors[word_lower] = self._generate_vector_for_word(word)
        return self._word_vectors[word_lower]

    def generate_embedding(self, text: Union[str, dict]) -> List[float]:
        """
        Generate an embedding for the given text.

        Args:
            text: Text string or dictionary to embed

        Returns:
            List of floats representing the embedding
        """
        # Convert dict to text if needed
        if isinstance(text, dict):
            text = json.dumps(text, sort_keys=True)

        # Tokenize (simple whitespace + punctuation splitting)
        words = text.lower().replace(',', ' ').replace('.', ' ').replace(':', ' ').split()

        if not words:
            # Return zero vector for empty text
            return [0.0] * self.embedding_dim

        # Average word vectors
        vectors = [self._get_word_vector(word) for word in words if word]

        if not vectors:
            return [0.0] * self.embedding_dim

        # Average and normalize
        avg_vector = np.mean(vectors, axis=0)
        norm = np.linalg.norm(avg_vector)
        if norm > 0:
            avg_vector = avg_vector / norm

        return avg_vector.tolist()

    def generate_embeddings(self, texts: List[Union[str, dict]]) -> List[List[float]]:
        """
        Generate embeddings for multiple texts.

        Args:
            texts: List of text strings or dictionaries

        Returns:
            List of embeddings
        """
        return [self.generate_embedding(text) for text in texts]

    def cosine_similarity(self, embedding1: List[float], embedding2: List[float]) -> float:
        """
        Calculate cosine similarity between two embeddings.

        Args:
            embedding1: First embedding
            embedding2: Second embedding

        Returns:
            Similarity score between -1 and 1
        """
        vec1 = np.array(embedding1)
        vec2 = np.array(embedding2)

        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)

        if norm1 == 0 or norm2 == 0:
            return 0.0

        return float(np.dot(vec1, vec2) / (norm1 * norm2))


# Global embedding generator instance
_embedding_generator = None


def get_embedding_generator(embedding_dim: int = 384) -> EmbeddingGenerator:
    """
    Get or create the global embedding generator instance.

    Args:
        embedding_dim: Dimensionality of embeddings

    Returns:
        EmbeddingGenerator instance
    """
    global _embedding_generator
    if _embedding_generator is None:
        _embedding_generator = EmbeddingGenerator(embedding_dim)
    return _embedding_generator


def generate_embedding(text: Union[str, dict], embedding_dim: int = 384) -> List[float]:
    """
    Generate an embedding for text.

    Args:
        text: Text to embed
        embedding_dim: Dimensionality of embedding

    Returns:
        Embedding vector
    """
    generator = get_embedding_generator(embedding_dim)
    return generator.generate_embedding(text)


def generate_embeddings(texts: List[Union[str, dict]], embedding_dim: int = 384) -> List[List[float]]:
    """
    Generate embeddings for multiple texts.

    Args:
        texts: List of texts to embed
        embedding_dim: Dimensionality of embeddings

    Returns:
        List of embedding vectors
    """
    generator = get_embedding_generator(embedding_dim)
    return generator.generate_embeddings(texts)


def cosine_similarity(embedding1: List[float], embedding2: List[float]) -> float:
    """
    Calculate cosine similarity between embeddings.

    Args:
        embedding1: First embedding
        embedding2: Second embedding

    Returns:
        Similarity score
    """
    generator = get_embedding_generator()
    return generator.cosine_similarity(embedding1, embedding2)
