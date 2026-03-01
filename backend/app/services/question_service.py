"""
Question generation and management service
"""
import random
from typing import Dict, List
from ..models.schemas import RoleType, DifficultyLevel


# Question bank - structured questions with ideal answers and keywords
QUESTION_BANK = {
    RoleType.ML_ENGINEER: {
        DifficultyLevel.EASY: [
            {
                "question": "What is the difference between supervised and unsupervised learning?",
                "ideal_answer": "Supervised learning uses labeled data where the algorithm learns from input-output pairs. "
                               "The model is trained on examples with known outcomes and can then predict outcomes for new data. "
                               "Unsupervised learning works with unlabeled data where the algorithm tries to find patterns, "
                               "structures, or groupings in the data without predetermined outcomes. Common supervised tasks "
                               "include classification and regression, while unsupervised tasks include clustering and dimensionality reduction.",
                "keywords": ["labeled data", "unlabeled data", "input-output pairs", "classification", "regression", 
                           "clustering", "patterns", "training", "prediction"]
            },
            {
                "question": "Explain what overfitting is and how to prevent it.",
                "ideal_answer": "Overfitting occurs when a model learns the training data too well, including its noise and outliers, "
                               "resulting in poor generalization to new data. The model performs well on training data but poorly on validation "
                               "or test data. Prevention methods include: using more training data, cross-validation, regularization techniques "
                               "(L1/L2), reducing model complexity, early stopping, dropout in neural networks, and ensemble methods.",
                "keywords": ["generalization", "training data", "validation", "regularization", "cross-validation", 
                           "model complexity", "noise", "dropout", "early stopping"]
            }
        ],
        DifficultyLevel.MEDIUM: [
            {
                "question": "Explain gradient descent and its limitations.",
                "ideal_answer": "Gradient descent is an iterative optimization algorithm used to minimize a cost function by updating "
                               "parameters in the direction opposite to the gradient. The update rule is: θ = θ - α * ∇J(θ), where α is "
                               "the learning rate and ∇J(θ) is the gradient. Limitations include: sensitivity to learning rate selection "
                               "(too large causes divergence, too small causes slow convergence), getting stuck in local minima for non-convex "
                               "functions, difficulty with saddle points, computational cost for large datasets, and requiring differentiable functions.",
                "keywords": ["optimization", "cost function", "learning rate", "gradient", "derivative", "iterative", 
                           "minimization", "convergence", "local minima", "parameters"]
            },
            {
                "question": "What is the bias-variance tradeoff in machine learning?",
                "ideal_answer": "The bias-variance tradeoff describes the balance between two sources of model error. Bias is the error from "
                               "incorrect assumptions in the learning algorithm, causing the model to miss relevant relations (underfitting). "
                               "Variance is the error from sensitivity to small fluctuations in training data, causing the model to model noise "
                               "(overfitting). Total error = Bias² + Variance + Irreducible Error. Simple models have high bias and low variance, "
                               "while complex models have low bias and high variance. The goal is to find the sweet spot that minimizes total error.",
                "keywords": ["bias", "variance", "underfitting", "overfitting", "model complexity", "generalization", 
                           "error", "tradeoff", "simple models", "complex models"]
            }
        ],
        DifficultyLevel.HARD: [
            {
                "question": "Explain the attention mechanism in transformers and why it's more effective than RNNs for sequence modeling.",
                "ideal_answer": "Attention mechanism allows models to focus on relevant parts of input sequences when generating outputs. "
                               "In transformers, self-attention computes relationships between all positions in a sequence simultaneously using "
                               "Query, Key, and Value matrices. The attention score is: Attention(Q,K,V) = softmax(QK^T/√d_k)V. This is more "
                               "effective than RNNs because: (1) it processes sequences in parallel rather than sequentially, enabling better "
                               "parallelization, (2) it doesn't suffer from vanishing gradients over long sequences, (3) it captures long-range "
                               "dependencies directly without information bottleneck, (4) it provides interpretability through attention weights.",
                "keywords": ["attention", "transformers", "self-attention", "query", "key", "value", "parallel processing", 
                           "long-range dependencies", "RNN limitations", "vanishing gradients", "sequence modeling", "softmax"]
            }
        ]
    },
    RoleType.SOFTWARE_ENGINEER: {
        DifficultyLevel.EASY: [
            {
                "question": "What is the difference between a stack and a queue?",
                "ideal_answer": "A stack is a Last-In-First-Out (LIFO) data structure where elements are added and removed from the same end "
                               "(the top). Operations include push (add) and pop (remove). A queue is a First-In-First-Out (FIFO) data structure "
                               "where elements are added at one end (rear) and removed from the other end (front). Operations include enqueue (add) "
                               "and dequeue (remove). Stacks are used for function call management, undo operations, and expression evaluation. "
                               "Queues are used for task scheduling, breadth-first search, and buffering.",
                "keywords": ["LIFO", "FIFO", "push", "pop", "enqueue", "dequeue", "data structure", "operations", "ordering"]
            }
        ],
        DifficultyLevel.MEDIUM: [
            {
                "question": "Explain the concept of database indexing and its tradeoffs.",
                "ideal_answer": "Database indexing creates a data structure (typically B-tree or hash table) that improves query performance "
                               "by allowing faster data retrieval. Indexes store sorted references to data locations. Benefits include: significantly "
                               "faster SELECT queries, efficient sorting, and quick searching. Tradeoffs include: slower INSERT, UPDATE, and DELETE "
                               "operations because indexes must be maintained, increased storage space, and potential for index bloat. Best practices "
                               "include indexing frequently queried columns, foreign keys, and columns used in WHERE, JOIN, and ORDER BY clauses.",
                "keywords": ["B-tree", "query performance", "data retrieval", "SELECT", "INSERT", "UPDATE", "DELETE", 
                           "storage overhead", "tradeoffs", "optimization"]
            }
        ],
        DifficultyLevel.HARD: [
            {
                "question": "Explain how database transactions ensure ACID properties.",
                "ideal_answer": "ACID properties ensure reliable database transactions. Atomicity guarantees all operations in a transaction "
                               "complete successfully or none do (all-or-nothing), implemented using transaction logs and rollback mechanisms. "
                               "Consistency ensures transactions move the database from one valid state to another, enforced through constraints and "
                               "triggers. Isolation prevents concurrent transactions from interfering with each other using isolation levels "
                               "(Read Uncommitted, Read Committed, Repeatable Read, Serializable) and locking mechanisms (pessimistic/optimistic). "
                               "Durability guarantees committed transactions persist even after system failures, achieved through write-ahead logging "
                               "and regular checkpoints.",
                "keywords": ["ACID", "atomicity", "consistency", "isolation", "durability", "transactions", "rollback", 
                           "locking", "isolation levels", "write-ahead logging", "concurrent"]
            }
        ]
    },
    RoleType.DATA_SCIENTIST: {
        DifficultyLevel.MEDIUM: [
            {
                "question": "How would you handle missing data in a dataset?",
                "ideal_answer": "Handling missing data requires understanding the missingness mechanism: MCAR (Missing Completely At Random), "
                               "MAR (Missing At Random), or MNAR (Missing Not At Random). Strategies include: (1) Deletion - listwise deletion "
                               "(remove entire rows) or pairwise deletion (remove only missing values), suitable for MCAR with sufficient data. "
                               "(2) Imputation - mean/median/mode imputation for numerical/categorical data, forward/backward fill for time series, "
                               "regression imputation, or multiple imputation. (3) Model-based approaches - algorithms that handle missing values "
                               "natively (XGBoost, LightGBM). (4) Creating a missing indicator feature. Choice depends on data percentage missing, "
                               "missingness pattern, and impact on analysis.",
                "keywords": ["missing data", "MCAR", "MAR", "MNAR", "imputation", "deletion", "mean", "median", 
                           "forward fill", "missingness mechanism", "data quality"]
            }
        ]
    }
}


class QuestionService:
    """
    Service for generating and managing interview questions
    """
    
    def __init__(self):
        self.question_bank = QUESTION_BANK
    
    def get_question(self, role: RoleType, difficulty: DifficultyLevel) -> Dict:
        """
        Get a random question for the specified role and difficulty
        
        Args:
            role: Role type (e.g., ML_ENGINEER)
            difficulty: Difficulty level (EASY, MEDIUM, HARD)
            
        Returns:
            Dictionary containing question, ideal_answer, and keywords
        """
        # Check if role exists
        if role not in self.question_bank:
            raise ValueError(f"No questions available for role: {role}")
        
        # Check if difficulty exists for this role
        if difficulty not in self.question_bank[role]:
            raise ValueError(f"No {difficulty} questions available for role: {role}")
        
        # Get random question from the pool
        questions = self.question_bank[role][difficulty]
        selected_question = random.choice(questions)
        
        # Generate unique question ID
        question_id = f"{role.value}_{difficulty.value}_{hash(selected_question['question']) % 10000}"
        
        return {
            "question_id": question_id,
            "question": selected_question["question"],
            "ideal_answer": selected_question["ideal_answer"],
            "keywords": selected_question["keywords"]
        }
    
    def get_all_questions(self, role: RoleType = None) -> Dict:
        """
        Get all questions, optionally filtered by role
        
        Args:
            role: Optional role filter
            
        Returns:
            Dictionary of all questions
        """
        if role:
            return self.question_bank.get(role, {})
        return self.question_bank
    
    def add_question(self, role: RoleType, difficulty: DifficultyLevel, 
                    question: str, ideal_answer: str, keywords: List[str]) -> None:
        """
        Add a new question to the bank
        
        Args:
            role: Role type
            difficulty: Difficulty level
            question: Question text
            ideal_answer: Ideal answer text
            keywords: List of important keywords
        """
        if role not in self.question_bank:
            self.question_bank[role] = {}
        
        if difficulty not in self.question_bank[role]:
            self.question_bank[role][difficulty] = []
        
        self.question_bank[role][difficulty].append({
            "question": question,
            "ideal_answer": ideal_answer,
            "keywords": keywords
        })


# Global instance
question_service = QuestionService()


def get_question_service() -> QuestionService:
    """
    Get the global question service instance
    """
    return question_service
