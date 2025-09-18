import logging
from fastapi import FastAPI
from .router_wazzup import router as wazzup_router

logging.basicConfig(level=logging.INFO)
app = FastAPI(title="Wazzup FastAPI Demo")

@app.get("/")
def root():
    return {"ok": True, "service": "wazzup-demo"}

app.include_router(wazzup_router)
