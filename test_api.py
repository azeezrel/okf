import requests
import json

# Test the API directly
url = "http://localhost:5000/api/ask"

# First test: Mock mode
print("=" * 60)
print("📤 TEST 1: MOCK MODE")
print("=" * 60)

data_mock = {
    "question": "What is the onboarding process for new customers?",
    "conversation_id": "test-mock",
    "model": "mock",
    "temperature": 0.0
}

response = requests.post(url, json=data_mock)
result = response.json()

print(f"📥 Model Used: {result.get('model_used', 'unknown')}")
print(f"📥 Answer: {result['answer'][:200]}...")
print("=" * 60)

# Second test: Local LLM
print("\n" + "=" * 60)
print("📤 TEST 2: LOCAL LLM")
print("=" * 60)

data_local = {
    "question": "What is the onboarding process for new customers?",
    "conversation_id": "test-local",
    "model": "local",
    "temperature": 0.0
}

response = requests.post(url, json=data_local)
result = response.json()

print(f"📥 Model Used: {result.get('model_used', 'unknown')}")
print(f"📥 Answer: {result['answer'][:200]}...")
print("=" * 60)

# Compare
print("\n" + "=" * 60)
print("📊 COMPARISON")
print("=" * 60)

print("\n🔍 Are the answers different?")
if data_mock["question"] == data_local["question"]:
    print("   ❌ SAME QUESTION")
else:
    print("   ✅ DIFFERENT QUESTIONS")

print("\n🔍 Are the answers the same?")
mock_answer = result.get('answer', '') if 'result' in locals() else ''
local_answer = result.get('answer', '') if 'result' in locals() else ''

print("=" * 60)