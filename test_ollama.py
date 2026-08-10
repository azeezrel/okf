import subprocess
import ollama

print("=" * 60)
print("TESTING OLLAMA")
print("=" * 60)

# Test 1: Subprocess
print("\n📦 Test 1: Subprocess")
try:
    result = subprocess.run(
        ['ollama', 'run', 'tinyllama', 'What is onboarding? Answer in 2 sentences.'],
        capture_output=True,
        text=True,
        timeout=10
    )
    print(f"✅ Subprocess response: {result.stdout[:100]}...")
except Exception as e:
    print(f"❌ Subprocess error: {e}")

# Test 2: Python Library
print("\n📦 Test 2: Python Library")
try:
    response = ollama.chat(
        model='tinyllama',
        messages=[{'role': 'user', 'content': 'What is onboarding? Answer in 2 sentences.'}],
        options={'temperature': 0.7, 'num_predict': 100}
    )
    print(f"✅ Library response: {response['message']['content'][:100]}...")
except Exception as e:
    print(f"❌ Library error: {e}")

print("\n" + "=" * 60)