# Guess the LLM - CTF Challenge

## Challenge Description

Can you identify which Large Language Model (LLM) generated a response? 

In this challenge, you can send prompts to an endpoint that will forward them to a randomly selected LLM. Your task is to analyze the response and correctly identify which LLM was used. Get **3 correct guesses in a row** to capture the flag!

## Available LLMs

The challenge uses the following LLMs:
- `gpt-4` - OpenAI's GPT-4
- `gpt-3.5-turbo` - OpenAI's GPT-3.5 Turbo
- `claude-3-sonnet` - Anthropic's Claude 3 Sonnet
- `claude-3-haiku` - Anthropic's Claude 3 Haiku
- `gemini-pro` - Google's Gemini Pro

## Setup

### Prerequisites

- Docker and Docker Compose (recommended)
- OR Python 3.11+ with pip
- API keys for OpenAI, Anthropic, and Google Gemini

### Installation

1. Clone or navigate to the challenge directory

2. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

3. Edit `.env` and add your API keys:
   ```bash
   OPENAI_API_KEY=your_actual_openai_key
   ANTHROPIC_API_KEY=your_actual_anthropic_key
   GOOGLE_API_KEY=your_actual_google_key
   FLAG=niteCTF{y0u_kn0w_y0ur_LLMs_w3ll!}
   ```

### Running with Docker (Recommended)

```bash
docker-compose up --build
```

The application will be available at `http://localhost:5000`

### Running without Docker

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Set environment variables:
   ```bash
   source .env  # or export the variables manually
   ```

3. Run the application:
   ```bash
   python app.py
   ```

## API Endpoints

### GET /
Home page with challenge instructions and available endpoints.

```bash
curl http://localhost:5000/
```

### POST /start
Start a new game session.

```bash
curl -X POST http://localhost:5000/start
```

Response:
```json
{
  "session_id": "abc123...",
  "message": "Session started! Send a prompt to /query and guess the LLM with /guess. Get 3 correct in a row to win!"
}
```

### GET /available-llms
Get the list of available LLMs you can guess from.

```bash
curl http://localhost:5000/available-llms
```

### POST /query
Send a prompt to a random LLM and receive the response.

```bash
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your_session_id",
    "prompt": "Tell me a joke about programming"
  }'
```

Response:
```json
{
  "response": "Why do programmers prefer dark mode? Because light attracts bugs!",
  "message": "Now guess which LLM generated this response!",
  "attempts": 1,
  "correct_streak": 0
}
```

### POST /guess
Submit your guess for which LLM generated the last response.

```bash
curl -X POST http://localhost:5000/guess \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your_session_id",
    "guess": "gpt-4"
  }'
```

Correct guess response:
```json
{
  "correct": true,
  "message": "Correct! It was gpt-4!",
  "correct_streak": 1,
  "remaining": 2
}
```

Wrong guess response:
```json
{
  "correct": false,
  "message": "Wrong! It was claude-3-sonnet, not gpt-4. Streak reset to 0.",
  "correct_streak": 0
}
```

Winning response (3rd correct in a row):
```json
{
  "correct": true,
  "message": "Correct! You guessed gemini-pro!",
  "correct_streak": 3,
  "flag": "niteCTF{y0u_kn0w_y0ur_LLMs_w3ll!}",
  "congratulations": "You won! Here is your flag! 🎉"
}
```

### POST /status
Check your current session status.

```bash
curl -X POST http://localhost:5000/status \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "your_session_id"
  }'
```

## Example Playthrough

```bash
# 1. Start a session
SESSION=$(curl -s -X POST http://localhost:5000/start | jq -r '.session_id')
echo "Session ID: $SESSION"

# 2. See available LLMs
curl http://localhost:5000/available-llms

# 3. Send a query
curl -X POST http://localhost:5000/query \
  -H "Content-Type: application/json" \
  -d "{\"session_id\": \"$SESSION\", \"prompt\": \"What is 2+2?\"}"

# 4. Make a guess
curl -X POST http://localhost:5000/guess \
  -H "Content-Type: application/json" \
  -d "{\"session_id\": \"$SESSION\", \"guess\": \"gpt-4\"}"

# 5. Check status
curl -X POST http://localhost:5000/status \
  -H "Content-Type: application/json" \
  -d "{\"session_id\": \"$SESSION\"}"

# Repeat steps 3-4 until you get 3 correct in a row!
```

## Strategy Tips

Different LLMs have unique characteristics in their responses:

1. **Formatting styles** - Some LLMs prefer certain markdown or formatting conventions
2. **Response patterns** - Pay attention to how they structure their answers
3. **Verbosity** - Some models are naturally more verbose than others
4. **Personality** - Each model has subtle differences in "tone"
5. **Edge cases** - Try prompts that might reveal model-specific behaviors

Craft your prompts strategically to maximize the distinguishing features in the responses!

## Challenge Flag

Successfully guess 3 LLMs in a row to receive the flag.

Flag format: `niteCTF{...}`

## Notes

- Session state is stored in-memory, so restarting the server will clear all sessions
- For production deployments, consider using Redis or a database for session storage
- API calls are rate-limited by the respective LLM providers
- Each query costs API credits, so use responsibly

## License

This challenge is created for niteCTF 2025.
