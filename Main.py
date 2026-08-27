from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import yfinance as yf
import ta

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

SIMBOLI = {
    "oro": "GC=F",
    "eur_usd": "EURUSD=X",
    "apple": "AAPL"
}

@app.get("/")
def home():
    return {"status": "ok", "messaggio": "Backend mercati attivo"}

@app.get("/mercati/{nome}")
def dati_mercato(nome: str):
    ticker = SIMBOLI.get(nome)
    if not ticker:
        return {"errore": "mercato non trovato"}

    df = yf.download(ticker, period="1mo", interval="1d")
    df["RSI"] = ta.momentum.rsi(df["Close"], window=14)

    ultimo = df.iloc[-1]
    return {
        "nome": nome,
        "prezzo": round(float(ultimo["Close"]), 2),
        "rsi": round(float(ultimo["RSI"]), 1),
        "variazione_pct": round(float((df["Close"].iloc[-1] / df["Close"].iloc[-2] - 1) * 100), 2)
    }

@app.get("/mercati")
def tutti_i_mercati():
    return {nome: dati_mercato(nome) for nome in SIMBOLI}
