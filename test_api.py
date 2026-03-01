"""
Test script to verify the Interview Simulator API
"""
import requests
import json
from typing import Dict


BASE_URL = "http://localhost:8000"


def print_response(title: str, response: Dict):
    """Pretty print API response"""
    print(f"\n{'='*60}")
    print(f"{title}")
    print(f"{'='*60}")
    print(json.dumps(response, indent=2))
    print(f"{'='*60}\n")


def test_health_check():
    """Test health check endpoint"""
    print("Testing health check...")
    response = requests.get(f"{BASE_URL}/api/v1/health")
    print_response("Health Check", response.json())
    return response.status_code == 200


def test_generate_question():
    """Test question generation"""
    print("Testing question generation...")
    
    payload = {
        "role": "ml_engineer",
        "difficulty": "medium"
    }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/generate-question",
        json=payload
    )
    
    data = response.json()
    print_response("Generated Question", data)
    
    return response.status_code == 200, data


def test_evaluate_answer(question_data: Dict):
    """Test answer evaluation"""
    print("Testing answer evaluation...")
    
    # Use generated question or default
    if question_data:
        payload = {
            "role": "ml_engineer",
            "question": question_data.get("question"),
            "ideal_answer": question_data.get("ideal_answer"),
            "user_answer": "Gradient descent is an optimization algorithm that minimizes cost functions by iteratively updating parameters in the direction of steepest descent. It uses the learning rate to control step size and computes gradients to determine the direction.",
            "keywords": question_data.get("keywords")
        }
    else:
        payload = {
            "role": "ml_engineer",
            "question": "What is overfitting?",
            "ideal_answer": "Overfitting occurs when a model learns the training data too well, including noise and outliers, resulting in poor generalization to new data.",
            "user_answer": "Overfitting is when a model performs very well on training data but poorly on test data because it memorized the training examples.",
            "keywords": ["training data", "generalization", "test data", "memorization"]
        }
    
    response = requests.post(
        f"{BASE_URL}/api/v1/evaluate-answer",
        json=payload
    )
    
    data = response.json()
    print_response("Evaluation Result", data)
    
    # Print simplified summary
    if response.status_code == 200:
        print("\n📊 SCORE SUMMARY:")
        print(f"   Final Score: {data['final_score']:.2f}%")
        print(f"   Embedding Score: {data['embedding_score']:.3f}")
        print(f"   Keyword Score: {data['keyword_score']:.3f}")
        print(f"   Technical Accuracy: {data['technical_accuracy']:.1f}/10")
        print(f"   Clarity: {data['clarity']:.1f}/10")
        print(f"\n💡 Missing Concepts: {', '.join(data['missing_concepts']) if data['missing_concepts'] else 'None'}")
        print(f"\n✨ Improvements:")
        for i, imp in enumerate(data['improvements'], 1):
            print(f"   {i}. {imp}")
        print()
    
    return response.status_code == 200


def test_all_roles():
    """Test question generation for all roles"""
    print("\n" + "="*60)
    print("Testing All Roles")
    print("="*60 + "\n")
    
    roles = ["ml_engineer", "software_engineer", "data_scientist"]
    difficulties = ["easy", "medium", "hard"]
    
    for role in roles:
        for difficulty in difficulties:
            try:
                payload = {
                    "role": role,
                    "difficulty": difficulty
                }
                response = requests.post(
                    f"{BASE_URL}/api/v1/generate-question",
                    json=payload
                )
                if response.status_code == 200:
                    print(f"✅ {role} - {difficulty}")
                else:
                    print(f"⚠️  {role} - {difficulty}: {response.status_code}")
            except Exception as e:
                print(f"❌ {role} - {difficulty}: {str(e)}")


def main():
    """Run all tests"""
    print("\n" + "🚀" * 30)
    print("AI Interview Simulator - API Test Suite")
    print("🚀" * 30 + "\n")
    
    try:
        # Test 1: Health check
        if not test_health_check():
            print("❌ Health check failed. Is the server running?")
            return
        
        print("✅ Health check passed\n")
        
        # Test 2: Generate question
        success, question_data = test_generate_question()
        if not success:
            print("❌ Question generation failed")
            question_data = None
        else:
            print("✅ Question generation passed\n")
        
        # Test 3: Evaluate answer
        if test_evaluate_answer(question_data):
            print("✅ Answer evaluation passed\n")
        else:
            print("❌ Answer evaluation failed\n")
        
        # Test 4: All roles
        test_all_roles()
        
        print("\n" + "✨" * 30)
        print("All tests completed!")
        print("✨" * 30 + "\n")
        
    except requests.exceptions.ConnectionError:
        print("\n❌ ERROR: Could not connect to API")
        print("   Make sure the server is running:")
        print("   cd backend && python -m app.main\n")
    except Exception as e:
        print(f"\n❌ ERROR: {str(e)}\n")


if __name__ == "__main__":
    main()
