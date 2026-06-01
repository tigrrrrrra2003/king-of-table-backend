import hmac
import hashlib
import json
from urllib.parse import parse_qs
from fastapi import FastAPI, HTTPException, Request
from pydantic import BaseModel

# Токен бота
BOT_TOKEN = "8774906651:AAEiapRlpcJyAOYcDOdk7sRiezCtylB7bYU"  # или ваш новый
BOT_SECRET = hashlib.sha256(BOT_TOKEN.encode()).digest()

app = FastAPI()

class AuthData(BaseModel):
    initData: str

def verify_telegram_auth(init_data: str):
    parsed = dict(parse_qs(init_data))
    received_hash = parsed.pop('hash')[0]
    data_check_string = '\n'.join([f"{k}={v[0]}" for k, v in sorted(parsed.items())])
    expected_hash = hmac.new(BOT_SECRET, data_check_string.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected_hash, received_hash):
        raise ValueError("Неверная подпись")
    user_json = parsed.get('user', ['{}'])[0]
    return json.loads(user_json)

@app.get("/")
async def root():
    return {"status": "ok", "message": "KING of TABLE API is running"}

@app.get("/health")
async def health():
    return {"status": "healthy"}

@app.post("/auth/telegram")
async def auth_telegram(auth_data: AuthData, request: Request):
    try:
        user = verify_telegram_auth(auth_data.initData)
        return {"ok": True, "user": user}
    except Exception as e:
        raise HTTPException(status_code=403, detail=str(e))