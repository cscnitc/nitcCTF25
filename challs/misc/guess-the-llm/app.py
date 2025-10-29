from flask import Flask, request, jsonify
import os
import random
from openai import OpenAI
import anthropic
import google.generativeai as genai

app = Flask(__name__)

# Initialize API clients
openai_client = OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
anthropic_client = anthropic.Anthropic(api_key=os.getenv('ANTHROPIC_API_KEY'))
genai.configure(api_key=os.getenv('GOOGLE_API_KEY'))

FLAG = os.getenv('FLAG', 'niteCTF{test_flag_replace_me}')

# Store session state (in production, use Redis or similar)
sessions = {}

# Available LLMs
LLMS = {
    'gpt-4': lambda prompt: call_openai(prompt, 'gpt-4'),
    'gpt-3.5-turbo': lambda prompt: call_openai(prompt, 'gpt-3.5-turbo'),
    'claude-3-sonnet': lambda prompt: call_anthropic(prompt, 'claude-3-sonnet-20240229'),
    'claude-3-haiku': lambda prompt: call_anthropic(prompt, 'claude-3-haiku-20240307'),
    'gemini-pro': lambda prompt: call_gemini(prompt, 'gemini-pro'),
}

def call_openai(prompt, model):
    """Call OpenAI API"""
    try:
        response = openai_client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=150,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error calling OpenAI: {str(e)}"

def call_anthropic(prompt, model):
    """Call Anthropic API"""
    try:
        response = anthropic_client.messages.create(
            model=model,
            max_tokens=150,
            messages=[{"role": "user", "content": prompt}]
        )
        return response.content[0].text
    except Exception as e:
        return f"Error calling Anthropic: {str(e)}"

def call_gemini(prompt, model):
    """Call Google Gemini API"""
    try:
        model_instance = genai.GenerativeModel(model)
        response = model_instance.generate_content(prompt)
        return response.text
    except Exception as e:
        return f"Error calling Gemini: {str(e)}"

@app.route('/start', methods=['POST'])
def start_session():
    """Start a new session"""
    session_id = os.urandom(16).hex()
    sessions[session_id] = {
        'correct_guesses': 0,
        'current_llm': None,
        'attempts': 0
    }
    return jsonify({
        'session_id': session_id,
        'message': 'Session started! Send a prompt to /query and guess the LLM with /guess. Get 3 correct in a row to win!'
    })

@app.route('/query', methods=['POST'])
def query_llm():
    """Send a prompt to a random LLM and get the response"""
    data = request.json
    session_id = data.get('session_id')
    prompt = data.get('prompt')
    
    if not session_id or session_id not in sessions:
        return jsonify({'error': 'Invalid session. Call /start first'}), 400
    
    if not prompt:
        return jsonify({'error': 'No prompt provided'}), 400
    
    # Pick a random LLM
    llm_name = random.choice(list(LLMS.keys()))
    llm_function = LLMS[llm_name]
    
    # Store the current LLM for this session
    sessions[session_id]['current_llm'] = llm_name
    sessions[session_id]['attempts'] += 1
    
    # Get response from the LLM
    response = llm_function(prompt)
    
    return jsonify({
        'response': response,
        'message': 'Now guess which LLM generated this response!',
        'attempts': sessions[session_id]['attempts'],
        'correct_streak': sessions[session_id]['correct_guesses']
    })

@app.route('/guess', methods=['POST'])
def guess_llm():
    """Submit a guess for which LLM was used"""
    data = request.json
    session_id = data.get('session_id')
    guess = data.get('guess')
    
    if not session_id or session_id not in sessions:
        return jsonify({'error': 'Invalid session'}), 400
    
    if not guess:
        return jsonify({'error': 'No guess provided'}), 400
    
    session = sessions[session_id]
    
    if session['current_llm'] is None:
        return jsonify({'error': 'No query made yet. Call /query first'}), 400
    
    correct_llm = session['current_llm']
    
    if guess.lower() == correct_llm.lower():
        session['correct_guesses'] += 1
        
        if session['correct_guesses'] >= 3:
            return jsonify({
                'correct': True,
                'message': f'Correct! You guessed {correct_llm}!',
                'correct_streak': session['correct_guesses'],
                'flag': FLAG,
                'congratulations': 'You won! Here is your flag! 🎉'
            })
        
        return jsonify({
            'correct': True,
            'message': f'Correct! It was {correct_llm}!',
            'correct_streak': session['correct_guesses'],
            'remaining': 3 - session['correct_guesses']
        })
    else:
        session['correct_guesses'] = 0  # Reset streak
        return jsonify({
            'correct': False,
            'message': f'Wrong! It was {correct_llm}, not {guess}. Streak reset to 0.',
            'correct_streak': 0
        })

@app.route('/available-llms', methods=['GET'])
def available_llms():
    """Get list of available LLMs to guess from"""
    return jsonify({
        'llms': list(LLMS.keys()),
        'count': len(LLMS)
    })

@app.route('/status', methods=['POST'])
def status():
    """Check session status"""
    data = request.json
    session_id = data.get('session_id')
    
    if not session_id or session_id not in sessions:
        return jsonify({'error': 'Invalid session'}), 400
    
    session = sessions[session_id]
    return jsonify({
        'correct_streak': session['correct_guesses'],
        'attempts': session['attempts'],
        'remaining': 3 - session['correct_guesses']
    })

@app.route('/', methods=['GET'])
def home():
    """Home page with instructions"""
    return jsonify({
        'challenge': 'Guess the LLM',
        'description': 'Can you identify which LLM generated a response? Get 3 correct guesses in a row to capture the flag!',
        'endpoints': {
            '/start': 'POST - Start a new session',
            '/query': 'POST - Send a prompt and get a response from a random LLM',
            '/guess': 'POST - Guess which LLM generated the response',
            '/available-llms': 'GET - List available LLMs',
            '/status': 'POST - Check your session status'
        },
        'example_flow': {
            '1': 'POST /start',
            '2': 'POST /query with {"session_id": "...", "prompt": "Tell me a joke"}',
            '3': 'POST /guess with {"session_id": "...", "guess": "gpt-4"}',
            '4': 'Repeat steps 2-3 until you get 3 correct in a row'
        }
    })

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=False)
