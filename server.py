import os
import time
import requests

from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openai import OpenAI

app = FastAPI(title="APEX MARKETS AI")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

TWELVEDATA_API_KEY = os.getenv("TWELVEDATA_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4.1-mini")

client = OpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None


@app.get("/")
def home():
    return {
        "name": "APEX MARKETS",
        "status": "Backend online",
        "message": "Welcome to APEX MARKETS AI"
    }


@app.get("/api/health")
def health():
    return {
        "status": "online",
        "market_key_configured": bool(TWELVEDATA_API_KEY),
        "ai_key_configured": bool(OPENAI_API_KEY)
    }


@app.get("/api/xauusd")
def get_gold(timeframe: str = "M15"):
    if not TWELVEDATA_API_KEY:
        raise HTTPException(
            status_code=503,
            detail="Market API key is not configured"
        )

    allowed = ["1min", "5min", "15min", "30min", "1h", "4h", "1day"]

    if timeframe not in allowed:
        raise HTTPException(status_code=400, detail="Invalid timeframe")

    try:
        response = requests.get(
            "https://api.twelvedata.com/time_series",
            params={
                "symbol": "XAU/USD",
                "interval": timeframe,
                "outputsize": 100,
                "apikey": TWELVEDATA_API_KEY
            },
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        if "values" not in data:
            raise HTTPException(
                status_code=502,
                detail=data.get("message", "Market provider error")
            )

        return {
            "symbol": "XAU/USD",
            "timeframe": timeframe,
            "source": "Twelve Data",
            "values": data["values"]
        }

    except requests.RequestException:
        raise HTTPException(
            status_code=502,
            detail="Unable to reach market data provider"
        )


@app.post("/api/analyze-image")
async def analyze_image(
    image: UploadFile = File(...),
    symbol: str = Form("XAUUSD")
):
    if not client:
        raise HTTPException(
            status_code=503,
            detail="AI API key is not configured"
        )

    if not image.content_type or not image.content_type.startswith("image/"):
        raise HTTPException(status_code=400, detail="Upload an image")

    image_bytes = await image.read()

    if len(image_bytes) > 10_000_000:
        raise HTTPException(status_code=413, detail="Image too large")

    import base64

    encoded = base64.b64encode(image_bytes).decode("utf-8")
    mime = image.content_type

    prompt = f"""
Analyze this {symbol} forex chart screenshot.

Provide:
1. Market trend
2. Support and resistance visible in the image
3. Candlestick observations
4. Possible bullish scenario
5. Possible bearish scenario
6. Potential entry area, only if justified
7. Stop-loss considerations
8. Take-profit considerations
9. Risk assessment
10. Whether the chart is unclear or conditions suggest WAIT

Do not invent prices that cannot be read.
Do not guarantee profits.
Explain uncertainty.
This is educational technical analysis, not financial advice.
"""

    try:
        result = client.responses.create(
            model=OPENAI_MODEL,
            input=[
                {
                    "role": "user",
                    "content": [
                        {"type": "input_text", "text": prompt},
                        {
                            "type": "input_image",
                            "image_url": f"data:{mime};base64,{encoded}"
                        }
                    ]
                }
            ]
        )

        return {
            "symbol": symbol,
            "analysis": result.output_text,
            "source": "OpenAI vision analysis"
        }

    except Exception as e:
        raise HTTPException(
            status_code=502,
            detail="AI analysis request failed"
        )
