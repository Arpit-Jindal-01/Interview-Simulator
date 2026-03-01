"""
Example usage of the Interview Simulator API
"""
import requests
import json

# API base URL
BASE_URL = "http://localhost:8000"


def example_1_generate_question():
    """
    Example 1: Generate an interview question
    """
    print("\n" + "="*60)
    print("EXAMPLE 1: Generate Interview Question")
    print("="*60 + "\n")
    
    # Request payload
    payload = {
        "role": "ml_engineer",
        "difficulty": "medium"
    }
    
    # Make API call
    response = requests.post(
        f"{BASE_URL}/api/v1/generate-question",
        json=payload
    )
    
    # Parse response
    question_data = response.json()
    
    print(f"Question: {question_data['question']}\n")
    print(f"Keywords: {', '.join(question_data['keywords'])}\n")
    
    return question_data


def example_2_evaluate_answer(question_data):
    """
    Example 2: Evaluate a user's answer
    """
    print("\n" + "="*60)
    print("EXAMPLE 2: Evaluate Answer")
    print("="*60 + "\n")
    
    # User's answer (simulated)
    user_answer = """
    Gradient descent is an optimization algorithm used in machine learning to minimize 
    the cost function. It works by calculating the gradient (derivative) of the cost 
    function with respect to the parameters and updating the parameters in the 
    opposite direction of the gradient. The learning rate controls how big the steps 
    are. One limitation is that it can get stuck in local minima for non-convex 
    functions. Also, choosing the right learning rate is tricky - too large and it 
    diverges, too small and it's very slow.
    """
    
    # Request payload
    payload = {
        "role": "ml_engineer",
        "question": question_data["question"],
        "ideal_answer": question_data["ideal_answer"],
        "user_answer": user_answer.strip(),
        "keywords": question_data["keywords"]
    }
    
    # Make API call
    response = requests.post(
        f"{BASE_URL}/api/v1/evaluate-answer",
        json=payload
    )
    
    # Parse response
    result = response.json()
    
    # Display results
    print(f"Final Score: {result['final_score']:.2f}%\n")
    
    print("Component Scores:")
    print(f"  • Semantic Similarity: {result['embedding_score']:.3f} (Weight: 40%)")
    print(f"  • Keyword Coverage: {result['keyword_score']:.3f} (Weight: 30%)")
    print(f"  • Technical Accuracy: {result['technical_accuracy']:.1f}/10 (Weight: 20%)")
    print(f"  • Clarity: {result['clarity']:.1f}/10 (Weight: 10%)")
    print(f"  • Depth: {result['depth']:.1f}/10 (Informational)")
    
    if result['missing_concepts']:
        print(f"\nMissing Concepts:")
        for concept in result['missing_concepts']:
            print(f"  - {concept}")
    
    if result['improvements']:
        print(f"\nImprovement Suggestions:")
        for i, suggestion in enumerate(result['improvements'], 1):
            print(f"  {i}. {suggestion}")
    
    return result


def example_3_compare_answers():
    """
    Example 3: Compare multiple answers to the same question
    """
    print("\n" + "="*60)
    print("EXAMPLE 3: Compare Different Answer Qualities")
    print("="*60 + "\n")
    
    question = "What is overfitting in machine learning?"
    ideal_answer = """
    Overfitting occurs when a model learns the training data too well, including its 
    noise and outliers, resulting in poor generalization to new, unseen data. The model 
    performs well on training data but poorly on validation or test data. Prevention 
    methods include using more training data, cross-validation, regularization techniques 
    like L1/L2, reducing model complexity, early stopping, dropout in neural networks, 
    and ensemble methods.
    """
    keywords = ["training data", "generalization", "validation", "regularization", 
                "cross-validation", "model complexity"]
    
    # Three different quality answers
    answers = {
        "Excellent Answer": """
        Overfitting is when a machine learning model learns the training data too well, 
        capturing not just the underlying patterns but also the noise and random 
        fluctuations. This results in excellent performance on training data but poor 
        generalization to new, unseen data. The model essentially memorizes the training 
        examples rather than learning general patterns. We can prevent overfitting through 
        several techniques: using more diverse training data, applying regularization 
        (L1/L2) to penalize model complexity, using cross-validation to validate 
        performance, implementing early stopping during training, adding dropout layers 
        in neural networks, and using ensemble methods to reduce variance.
        """,
        
        "Good Answer": """
        Overfitting happens when a model performs very well on the training data but 
        poorly on test data. It learns the noise in the training set. To prevent it, 
        we can use regularization, get more training data, use cross-validation, or 
        reduce the model's complexity. It's important to check the model on validation 
        data during training.
        """,
        
        "Poor Answer": """
        Overfitting is when the model is too good at learning. The model becomes too 
        complex and doesn't work well on new data. We should make the model simpler 
        to fix this problem.
        """
    }
    
    # Evaluate each answer
    for quality, answer in answers.items():
        payload = {
            "role": "ml_engineer",
            "question": question,
            "ideal_answer": ideal_answer,
            "user_answer": answer.strip(),
            "keywords": keywords
        }
        
        response = requests.post(
            f"{BASE_URL}/api/v1/evaluate-answer",
            json=payload
        )
        
        result = response.json()
        
        print(f"\n{quality}:")
        print(f"  Final Score: {result['final_score']:.1f}%")
        print(f"  Embedding: {result['embedding_score']:.2f} | "
              f"Keywords: {result['keyword_score']:.2f} | "
              f"Technical: {result['technical_accuracy']:.1f}/10 | "
              f"Clarity: {result['clarity']:.1f}/10")


def example_4_different_roles():
    """
    Example 4: Generate questions for different roles
    """
    print("\n" + "="*60)
    print("EXAMPLE 4: Questions for Different Roles")
    print("="*60 + "\n")
    
    roles = [
        ("ml_engineer", "easy"),
        ("software_engineer", "medium"),
        ("data_scientist", "medium")
    ]
    
    for role, difficulty in roles:
        payload = {
            "role": role,
            "difficulty": difficulty
        }
        
        response = requests.post(
            f"{BASE_URL}/api/v1/generate-question",
            json=payload
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"\n{role.replace('_', ' ').title()} ({difficulty}):")
            print(f"  Q: {data['question'][:80]}...")
        else:
            print(f"\n{role}: No questions available")


def main():
    """
    Run all examples
    """
    print("\n" + "🎯" * 30)
    print("AI Interview Simulator - Usage Examples")
    print("🎯" * 30)
    
    try:
        # Example 1: Generate a question
        question_data = example_1_generate_question()
        
        # Example 2: Evaluate an answer
        example_2_evaluate_answer(question_data)
        
        # Example 3: Compare answer qualities
        example_3_compare_answers()
        
        # Example 4: Different roles
        example_4_different_roles()
        
        print("\n" + "✨" * 30)
        print("Examples completed successfully!")
        print("✨" * 30 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to API")
        print("   Make sure the server is running:")
        print("   cd backend && python -m app.main\n")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}\n")


if __name__ == "__main__":
    main()
