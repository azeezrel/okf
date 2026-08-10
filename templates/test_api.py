import requests
import json

# Test the API directly
url = "http://localhost:5000/api/ask"
data = {
    "question": "What is the onboarding process for new customers?",
    "conversation_id": "test-123",
    "model": "local",  # Explicitly request Local LLM
    "temperature": 0.0
}

print("=" * 60)
print("📤 SENDING REQUEST TO API")
print(f"   Model: {data['model']}")
print(f"   Question: {data['question']}")
print("=" * 60)

response = requests.post(url, json=data)
result = response.json()

print("\n📥 RESPONSE:")
print(f"   Model Used: {result.get('model_used', 'unknown')}")
print(f"   Answer: {result['answer'][:200]}...")
print("=" * 60)