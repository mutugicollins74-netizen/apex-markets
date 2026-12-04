APEX MARKETS AI

Backend API for XAUUSD chart analysis.

FEATURES
- Live market candles through Twelve Data
- AI screenshot analysis through OpenAI
- FastAPI backend
- Android Chrome frontend support

REQUIRED ENVIRONMENT VARIABLES

TWELVEDATA_API_KEY
OPENAI_API_KEY

OPTIONAL

OPENAI_MODEL=gpt-4.1-mini

BUILD COMMAND

pip install -r requirements.txt

START COMMAND

uvicorn server:app --host 0.0.0.0 --port $PORT

IMPORTANT

Never upload API keys to GitHub.
Never commit secrets.
Trading signals are educational only.
No automated trading execution is provided.
