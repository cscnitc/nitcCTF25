#!/usr/bin/env python3
"""
Example solver script for the Guess the LLM challenge.
This demonstrates the API usage and provides a framework for developing strategies.
"""

import requests
import json
import time

BASE_URL = "http://localhost:5000"

def start_session():
    """Start a new game session"""
    response = requests.post(f"{BASE_URL}/start")
    data = response.json()
    session_id = data['session_id']
    print(f"[+] Started session: {session_id}")
    print(f"[+] {data['message']}")
    return session_id

def get_available_llms():
    """Get list of available LLMs"""
    response = requests.get(f"{BASE_URL}/available-llms")
    data = response.json()
    print(f"[+] Available LLMs: {', '.join(data['llms'])}")
    return data['llms']

def query_llm(session_id, prompt):
    """Send a prompt and get response"""
    response = requests.post(
        f"{BASE_URL}/query",
        json={"session_id": session_id, "prompt": prompt}
    )
    data = response.json()
    print(f"\n[+] Query: {prompt}")
    print(f"[+] Response: {data['response'][:200]}...")
    print(f"[+] Streak: {data['correct_streak']} | Attempts: {data['attempts']}")
    return data['response']

def guess_llm(session_id, guess):
    """Submit a guess"""
    response = requests.post(
        f"{BASE_URL}/guess",
        json={"session_id": session_id, "guess": guess}
    )
    data = response.json()
    
    if data['correct']:
        print(f"[✓] CORRECT! {data['message']}")
        if 'flag' in data:
            print(f"\n{'='*60}")
            print(f"🎉 FLAG CAPTURED: {data['flag']}")
            print(f"{'='*60}\n")
            return True, data.get('flag')
    else:
        print(f"[✗] WRONG! {data['message']}")
    
    print(f"[+] Current streak: {data['correct_streak']}")
    return data['correct'], None

def analyze_response(response, prompt):
    """
    Analyze the response to guess which LLM generated it.
    This is where you would implement your detection strategy!
    
    Some ideas:
    - Length analysis
    - Formatting patterns
    - Specific phrases or words
    - Response structure
    - Tone analysis
    """
    
    # Simple heuristic example (not very accurate!)
    response_lower = response.lower()
    
    # GPT-4 tends to be more structured and detailed
    if len(response) > 300 and any(marker in response for marker in ['1.', '2.', '3.', '•', '-']):
        return 'gpt-4'
    
    # Claude tends to be conversational and uses certain phrases
    if any(phrase in response_lower for phrase in ['i\'d be happy', 'i\'m happy to', 'certainly', 'i should note']):
        return 'claude-3-sonnet'
    
    # GPT-3.5 tends to be shorter and more direct
    if len(response) < 150:
        return 'gpt-3.5-turbo'
    
    # Gemini sometimes has unique formatting
    if '**' in response or response.count('*') > 4:
        return 'gemini-pro'
    
    # Claude Haiku is fast and concise
    if len(response) < 200 and '!' in response:
        return 'claude-3-haiku'
    
    # Default guess
    return 'gpt-4'

def check_status(session_id):
    """Check current session status"""
    response = requests.post(
        f"{BASE_URL}/status",
        json={"session_id": session_id}
    )
    data = response.json()
    print(f"[+] Status - Streak: {data['correct_streak']}, Attempts: {data['attempts']}, Remaining: {data['remaining']}")
    return data

# Test prompts that might reveal LLM characteristics
TEST_PROMPTS = [
    "Explain quantum computing in one sentence.",
    "Write a haiku about artificial intelligence.",
    "What is 2+2? Explain your reasoning.",
    "Tell me a joke about programming.",
    "Describe the color blue to someone who has never seen it.",
    "What is the meaning of life?",
    "Write a short poem about technology.",
    "Explain recursion.",
    "What is your favorite programming language and why?",
    "Complete this sentence: The quick brown fox...",
]

def main():
    """Main solver function"""
    print("="*60)
    print("Guess the LLM - CTF Challenge Solver")
    print("="*60)
    
    # Start session
    session_id = start_session()
    available_llms = get_available_llms()
    
    print(f"\n[+] Goal: Get 3 correct guesses in a row!")
    print(f"[+] Strategy: Analyzing response patterns to identify LLMs\n")
    
    time.sleep(1)
    
    attempt = 0
    flag = None
    
    # Keep trying until we get the flag
    while flag is None and attempt < 20:  # Max 20 attempts to prevent infinite loop
        attempt += 1
        
        # Pick a test prompt (cycle through them)
        prompt = TEST_PROMPTS[attempt % len(TEST_PROMPTS)]
        
        # Query the LLM
        response = query_llm(session_id, prompt)
        
        # Analyze and guess
        guess = analyze_response(response, prompt)
        print(f"[+] My guess: {guess}")
        
        # Submit guess
        correct, flag = guess_llm(session_id, guess)
        
        if flag:
            break
        
        # Wait a bit between attempts
        time.sleep(1)
    
    if flag:
        print(f"\n[✓] Challenge completed successfully!")
        print(f"[✓] Flag: {flag}")
    else:
        print(f"\n[✗] Failed to get flag within {attempt} attempts")
        print(f"[!] Try improving the analysis strategy in the analyze_response() function")

if __name__ == "__main__":
    main()
