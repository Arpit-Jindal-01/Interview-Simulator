"""
API endpoints for interview simulation
"""
from fastapi import APIRouter, HTTPException
from ..models.schemas import (
    QuestionRequest,
    QuestionResponse,
    EvaluationRequest,
    EvaluationResponse
)
from ..services.question_service import get_question_service
from ..services.embeddings import get_embedding_service
from ..services.claude_eval import get_claude_service
from ..services.scoring import get_scoring_service


router = APIRouter(prefix="/api/v1", tags=["interview"])


@router.post("/generate-question", response_model=QuestionResponse)
async def generate_question(request: QuestionRequest):
    """
    Generate an interview question based on role and difficulty
    
    Args:
        request: QuestionRequest with role and difficulty
        
    Returns:
        QuestionResponse with question, ideal answer, and keywords
    """
    try:
        question_service = get_question_service()
        
        # Get a random question
        question_data = question_service.get_question(
            role=request.role,
            difficulty=request.difficulty
        )
        
        return QuestionResponse(**question_data)
        
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error generating question: {str(e)}")


@router.post("/evaluate-answer", response_model=EvaluationResponse)
async def evaluate_answer(request: EvaluationRequest):
    """
    Evaluate a user's answer using multiple scoring mechanisms
    
    This endpoint:
    1. Computes semantic similarity using embeddings
    2. Calculates keyword coverage score
    3. Gets structured evaluation from Claude
    4. Combines all signals into a final score
    
    Args:
        request: EvaluationRequest with question, answers, and metadata
        
    Returns:
        EvaluationResponse with comprehensive scoring and feedback
    """
    try:
        # Initialize services
        embedding_service = get_embedding_service()
        claude_service = get_claude_service()
        scoring_service = get_scoring_service()
        
        # Step 1: Compute semantic similarity
        embedding_score, _, _ = embedding_service.compute_semantic_similarity(
            request.ideal_answer,
            request.user_answer
        )
        
        # Step 2: Calculate keyword coverage (if keywords provided)
        keyword_score = 1.0  # Default if no keywords
        keyword_breakdown = {}
        
        if request.keywords and len(request.keywords) > 0:
            keyword_score, keyword_breakdown = scoring_service.calculate_keyword_score(
                request.user_answer,
                request.keywords
            )
        
        # Step 3: Get Claude evaluation
        claude_eval = claude_service.evaluate_answer(
            question=request.question,
            ideal_answer=request.ideal_answer,
            user_answer=request.user_answer
        )
        
        # Step 4: Calculate final score
        final_score, score_breakdown = scoring_service.calculate_final_score(
            embedding_score=embedding_score,
            keyword_score=keyword_score,
            technical_accuracy=claude_eval.technical_accuracy,
            clarity=claude_eval.clarity,
            depth=claude_eval.depth
        )
        
        # Add keyword breakdown to detailed breakdown
        score_breakdown["keyword_analysis"] = keyword_breakdown
        
        # Step 5: Build response
        response = EvaluationResponse(
            final_score=final_score,
            embedding_score=embedding_score,
            keyword_score=keyword_score,
            technical_accuracy=claude_eval.technical_accuracy,
            depth=claude_eval.depth,
            clarity=claude_eval.clarity,
            missing_concepts=claude_eval.missing_concepts,
            improvements=claude_eval.improvement_suggestions,
            detailed_breakdown=score_breakdown
        )
        
        return response
        
    except Exception as e:
        print(f"Error in evaluate_answer: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Error evaluating answer: {str(e)}")


@router.get("/health")
async def health_check():
    """
    Health check endpoint
    
    Returns:
        Status information
    """
    return {
        "status": "healthy",
        "message": "Interview Simulator API is running"
    }
