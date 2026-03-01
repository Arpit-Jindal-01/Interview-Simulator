"""
Final scoring algorithm combining multiple evaluation signals
"""
from typing import Dict, List, Tuple
import re


class ScoringService:
    """
    Service for calculating final interview scores
    """
    
    # Weights for final score calculation
    WEIGHTS = {
        "embedding": 0.4,      # Semantic similarity
        "keyword": 0.3,        # Keyword coverage
        "technical": 0.2,      # Claude technical accuracy (normalized)
        "clarity": 0.1         # Claude clarity (normalized)
    }
    
    def calculate_keyword_score(self, user_answer: str, keywords: List[str]) -> Tuple[float, Dict]:
        """
        Calculate keyword coverage score
        
        Args:
            user_answer: User's answer text
            keywords: List of important keywords to check
            
        Returns:
            Tuple of (score, detailed_breakdown)
        """
        if not keywords:
            return 1.0, {"matched": [], "missing": [], "coverage": 1.0}
        
        # Normalize user answer to lowercase for matching
        answer_lower = user_answer.lower()
        
        # Track matched and missing keywords
        matched_keywords = []
        missing_keywords = []
        
        for keyword in keywords:
            keyword_lower = keyword.lower()
            
            # Check for exact keyword match or close variants
            # Use word boundaries to avoid partial matches
            pattern = r'\b' + re.escape(keyword_lower) + r'\b'
            
            if re.search(pattern, answer_lower):
                matched_keywords.append(keyword)
            else:
                missing_keywords.append(keyword)
        
        # Calculate coverage
        coverage = len(matched_keywords) / len(keywords) if keywords else 0.0
        
        breakdown = {
            "matched": matched_keywords,
            "missing": missing_keywords,
            "total_keywords": len(keywords),
            "matched_count": len(matched_keywords),
            "coverage": coverage
        }
        
        return coverage, breakdown
    
    def calculate_final_score(
        self,
        embedding_score: float,
        keyword_score: float,
        technical_accuracy: float,  # 0-10 scale
        clarity: float,            # 0-10 scale
        depth: float = None        # Optional, 0-10 scale
    ) -> Tuple[float, Dict]:
        """
        Calculate final interview score using weighted combination
        
        Formula:
        Final Score = (0.4 × Embedding) + (0.3 × Keyword) + 
                     (0.2 × Technical/10) + (0.1 × Clarity/10)
        
        Args:
            embedding_score: Semantic similarity (0-1)
            keyword_score: Keyword coverage (0-1)
            technical_accuracy: Claude technical score (0-10)
            clarity: Claude clarity score (0-10)
            depth: Optional depth score (0-10)
            
        Returns:
            Tuple of (final_score_percentage, detailed_breakdown)
        """
        
        # Normalize Claude scores to 0-1 range
        technical_normalized = technical_accuracy / 10.0
        clarity_normalized = clarity / 10.0
        
        # Calculate weighted sum
        final_score = (
            self.WEIGHTS["embedding"] * embedding_score +
            self.WEIGHTS["keyword"] * keyword_score +
            self.WEIGHTS["technical"] * technical_normalized +
            self.WEIGHTS["clarity"] * clarity_normalized
        )
        
        # Convert to percentage
        final_score_percentage = final_score * 100
        
        # Create detailed breakdown
        breakdown = {
            "final_score": round(final_score_percentage, 2),
            "components": {
                "embedding": {
                    "score": round(embedding_score, 3),
                    "weight": self.WEIGHTS["embedding"],
                    "contribution": round(embedding_score * self.WEIGHTS["embedding"] * 100, 2)
                },
                "keyword": {
                    "score": round(keyword_score, 3),
                    "weight": self.WEIGHTS["keyword"],
                    "contribution": round(keyword_score * self.WEIGHTS["keyword"] * 100, 2)
                },
                "technical": {
                    "score": technical_accuracy,
                    "normalized_score": round(technical_normalized, 3),
                    "weight": self.WEIGHTS["technical"],
                    "contribution": round(technical_normalized * self.WEIGHTS["technical"] * 100, 2)
                },
                "clarity": {
                    "score": clarity,
                    "normalized_score": round(clarity_normalized, 3),
                    "weight": self.WEIGHTS["clarity"],
                    "contribution": round(clarity_normalized * self.WEIGHTS["clarity"] * 100, 2)
                }
            },
            "weights_used": self.WEIGHTS
        }
        
        # Add depth if provided (for informational purposes)
        if depth is not None:
            breakdown["components"]["depth"] = {
                "score": depth,
                "note": "Informational only, not included in final score"
            }
        
        return final_score_percentage, breakdown
    
    def get_performance_level(self, score: float) -> str:
        """
        Get qualitative performance level based on score
        
        Args:
            score: Final score percentage (0-100)
            
        Returns:
            Performance level string
        """
        if score >= 90:
            return "Excellent"
        elif score >= 80:
            return "Very Good"
        elif score >= 70:
            return "Good"
        elif score >= 60:
            return "Fair"
        elif score >= 50:
            return "Needs Improvement"
        else:
            return "Poor"
    
    def generate_score_summary(
        self,
        final_score: float,
        embedding_score: float,
        keyword_score: float,
        technical_accuracy: float,
        clarity: float,
        depth: float
    ) -> str:
        """
        Generate a human-readable score summary
        
        Args:
            final_score: Final percentage score
            embedding_score: Semantic similarity score
            keyword_score: Keyword coverage score
            technical_accuracy: Technical accuracy score (0-10)
            clarity: Clarity score (0-10)
            depth: Depth score (0-10)
            
        Returns:
            Formatted summary string
        """
        performance = self.get_performance_level(final_score)
        
        summary = f"""
Score Summary:
--------------
Overall Performance: {performance} ({final_score:.1f}%)

Component Scores:
  • Semantic Similarity: {embedding_score:.2f}/1.00 ({embedding_score*100:.1f}%)
  • Keyword Coverage: {keyword_score:.2f}/1.00 ({keyword_score*100:.1f}%)
  • Technical Accuracy: {technical_accuracy:.1f}/10.0
  • Answer Clarity: {clarity:.1f}/10.0
  • Answer Depth: {depth:.1f}/10.0

Strengths:
"""
        
        strengths = []
        if embedding_score >= 0.8:
            strengths.append("  ✓ Strong conceptual understanding")
        if keyword_score >= 0.8:
            strengths.append("  ✓ Excellent coverage of key concepts")
        if technical_accuracy >= 8:
            strengths.append("  ✓ High technical accuracy")
        if clarity >= 8:
            strengths.append("  ✓ Clear and well-structured response")
        
        if strengths:
            summary += "\n".join(strengths)
        else:
            summary += "  See improvement suggestions below"
        
        return summary.strip()


# Global instance
scoring_service = ScoringService()


def get_scoring_service() -> ScoringService:
    """
    Get the global scoring service instance
    """
    return scoring_service
