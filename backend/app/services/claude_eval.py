"""
Claude-based structured evaluation service
"""
import anthropic
import os
import json
from typing import Dict
from ..models.schemas import ClaudeEvaluation


class ClaudeEvaluationService:
    """
    Service for LLM-based structured evaluation using Claude
    """
    
    def __init__(self):
        """
        Initialize Claude client
        """
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            raise ValueError("ANTHROPIC_API_KEY environment variable not set")
        
        self.client = anthropic.Anthropic(api_key=api_key)
        self.model = "claude-sonnet-4-20250514"  # Latest Claude Sonnet model
    
    def evaluate_answer(self, question: str, ideal_answer: str, user_answer: str) -> ClaudeEvaluation:
        """
        Evaluate user answer using Claude with structured output
        
        Args:
            question: The interview question
            ideal_answer: The expected ideal answer
            user_answer: The user's actual answer
            
        Returns:
            ClaudeEvaluation object with structured scores and feedback
        """
        
        prompt = self._create_evaluation_prompt(question, ideal_answer, user_answer)
        
        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=2000,
                temperature=0.3,  # Lower temperature for more consistent scoring
                messages=[
                    {
                        "role": "user",
                        "content": prompt
                    }
                ]
            )
            
            # Extract the text content from the response
            response_text = response.content[0].text
            
            # Parse the JSON response
            evaluation_data = json.loads(response_text)
            
            # Validate and create ClaudeEvaluation object
            return ClaudeEvaluation(**evaluation_data)
            
        except json.JSONDecodeError as e:
            print(f"Error parsing Claude response: {e}")
            print(f"Response: {response_text}")
            # Return default scores if parsing fails
            return ClaudeEvaluation(
                technical_accuracy=5.0,
                depth=5.0,
                clarity=5.0,
                missing_concepts=["Unable to parse evaluation"],
                improvement_suggestions=["Error occurred during evaluation"]
            )
        except Exception as e:
            print(f"Error calling Claude API: {e}")
            raise
    
    def _create_evaluation_prompt(self, question: str, ideal_answer: str, user_answer: str) -> str:
        """
        Create the evaluation prompt for Claude
        
        Args:
            question: The interview question
            ideal_answer: The expected ideal answer
            user_answer: The user's actual answer
            
        Returns:
            Formatted prompt string
        """
        return f"""You are an expert technical interviewer evaluating a candidate's answer.

**Question:**
{question}

**Ideal Answer:**
{ideal_answer}

**Candidate's Answer:**
{user_answer}

**Task:**
Evaluate the candidate's answer and provide a structured assessment. You must return ONLY a valid JSON object with the following structure (no additional text):

{{
  "technical_accuracy": <float between 0-10>,
  "depth": <float between 0-10>,
  "clarity": <float between 0-10>,
  "missing_concepts": [<list of important concepts not covered>],
  "improvement_suggestions": [<list of specific actionable improvements>]
}}

**Scoring Guidelines:**

1. **technical_accuracy (0-10):** How technically correct is the answer?
   - 9-10: Fully accurate with no errors
   - 7-8: Mostly accurate with minor errors
   - 5-6: Partially accurate with some significant errors
   - 3-4: Multiple significant errors
   - 0-2: Fundamentally incorrect

2. **depth (0-10):** How comprehensive and detailed is the answer?
   - 9-10: Covers all key concepts with excellent depth
   - 7-8: Covers most key concepts with good depth
   - 5-6: Covers basic concepts but lacks depth
   - 3-4: Surface-level coverage only
   - 0-2: Minimal or no coverage

3. **clarity (0-10):** How clear and well-structured is the answer?
   - 9-10: Exceptionally clear and well-organized
   - 7-8: Clear and easy to follow
   - 5-6: Understandable but could be clearer
   - 3-4: Somewhat confusing or poorly organized
   - 0-2: Very unclear or incoherent

4. **missing_concepts:** List 2-5 important concepts from the ideal answer that the candidate didn't mention or covered inadequately.

5. **improvement_suggestions:** Provide 2-5 specific, actionable suggestions for how the candidate can improve their answer.

Return ONLY the JSON object, nothing else."""
    
    def batch_evaluate(self, evaluations: list[Dict]) -> list[ClaudeEvaluation]:
        """
        Evaluate multiple answers in batch
        
        Args:
            evaluations: List of dicts with question, ideal_answer, user_answer
            
        Returns:
            List of ClaudeEvaluation objects
        """
        results = []
        for eval_data in evaluations:
            result = self.evaluate_answer(
                question=eval_data["question"],
                ideal_answer=eval_data["ideal_answer"],
                user_answer=eval_data["user_answer"]
            )
            results.append(result)
        return results


# Global instance (will be initialized when needed)
claude_service: ClaudeEvaluationService | None = None


def get_claude_service() -> ClaudeEvaluationService:
    """
    Get the global Claude service instance
    """
    global claude_service
    if claude_service is None:
        claude_service = ClaudeEvaluationService()
    return claude_service
