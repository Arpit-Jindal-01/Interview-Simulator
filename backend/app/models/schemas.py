"""
Pydantic models for request/response validation
"""
from pydantic import BaseModel, Field
from typing import List, Optional
from enum import Enum


class RoleType(str, Enum):
    ML_ENGINEER = "ml_engineer"
    SOFTWARE_ENGINEER = "software_engineer"
    DATA_SCIENTIST = "data_scientist"
    BACKEND_ENGINEER = "backend_engineer"
    FRONTEND_ENGINEER = "frontend_engineer"


class DifficultyLevel(str, Enum):
    EASY = "easy"
    MEDIUM = "medium"
    HARD = "hard"


class QuestionRequest(BaseModel):
    role: RoleType
    difficulty: DifficultyLevel


class QuestionResponse(BaseModel):
    question: str
    ideal_answer: str
    keywords: List[str]
    question_id: str


class EvaluationRequest(BaseModel):
    role: RoleType
    question: str
    ideal_answer: str
    user_answer: str
    keywords: Optional[List[str]] = None


class ClaudeEvaluation(BaseModel):
    technical_accuracy: float = Field(ge=0, le=10, description="Score from 0-10")
    depth: float = Field(ge=0, le=10, description="Score from 0-10")
    clarity: float = Field(ge=0, le=10, description="Score from 0-10")
    missing_concepts: List[str]
    improvement_suggestions: List[str]


class EvaluationResponse(BaseModel):
    final_score: float = Field(description="Final score as percentage (0-100)")
    embedding_score: float = Field(ge=0, le=1, description="Semantic similarity score")
    keyword_score: float = Field(ge=0, le=1, description="Keyword coverage score")
    technical_accuracy: float = Field(ge=0, le=10, description="Claude technical score")
    depth: float = Field(ge=0, le=10, description="Claude depth score")
    clarity: float = Field(ge=0, le=10, description="Claude clarity score")
    missing_concepts: List[str]
    improvements: List[str]
    detailed_breakdown: dict


class HealthResponse(BaseModel):
    status: str
    message: str
