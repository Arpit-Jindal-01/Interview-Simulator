"""
Embedding-based semantic similarity evaluation using SentenceTransformers
"""
from sentence_transformers import SentenceTransformer
import numpy as np
from typing import Tuple


class EmbeddingService:
    """
    Service for generating embeddings and computing semantic similarity
    """
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the embedding model
        
        Args:
            model_name: HuggingFace model identifier
        """
        print(f"Loading embedding model: {model_name}")
        self.model = SentenceTransformer(model_name)
        print("Embedding model loaded successfully")
    
    def get_embedding(self, text: str) -> np.ndarray:
        """
        Generate embedding vector for input text
        
        Args:
            text: Input text string
            
        Returns:
            numpy array representing the embedding
        """
        return self.model.encode(text, convert_to_numpy=True)
    
    def cosine_similarity(self, vec1: np.ndarray, vec2: np.ndarray) -> float:
        """
        Compute cosine similarity between two vectors
        
        Formula: similarity = (A · B) / (||A|| × ||B||)
        
        Args:
            vec1: First embedding vector
            vec2: Second embedding vector
            
        Returns:
            Similarity score between 0 and 1
        """
        dot_product = np.dot(vec1, vec2)
        norm1 = np.linalg.norm(vec1)
        norm2 = np.linalg.norm(vec2)
        
        if norm1 == 0 or norm2 == 0:
            return 0.0
        
        similarity = dot_product / (norm1 * norm2)
        
        # Ensure result is between 0 and 1
        return float(max(0.0, min(1.0, similarity)))
    
    def compute_semantic_similarity(self, text1: str, text2: str) -> Tuple[float, np.ndarray, np.ndarray]:
        """
        Compute semantic similarity between two text strings
        
        Args:
            text1: First text (ideal answer)
            text2: Second text (user answer)
            
        Returns:
            Tuple of (similarity_score, embedding1, embedding2)
        """
        embedding1 = self.get_embedding(text1)
        embedding2 = self.get_embedding(text2)
        similarity = self.cosine_similarity(embedding1, embedding2)
        
        return similarity, embedding1, embedding2
    
    def batch_similarity(self, reference: str, candidates: list[str]) -> list[float]:
        """
        Compute similarity between a reference text and multiple candidates
        
        Args:
            reference: Reference text
            candidates: List of candidate texts
            
        Returns:
            List of similarity scores
        """
        ref_embedding = self.get_embedding(reference)
        candidate_embeddings = [self.get_embedding(text) for text in candidates]
        
        similarities = [
            self.cosine_similarity(ref_embedding, cand_emb)
            for cand_emb in candidate_embeddings
        ]
        
        return similarities


# Global instance (will be initialized in main.py)
embedding_service: EmbeddingService | None = None


def get_embedding_service() -> EmbeddingService:
    """
    Get the global embedding service instance
    """
    global embedding_service
    if embedding_service is None:
        embedding_service = EmbeddingService()
    return embedding_service
