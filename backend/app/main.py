from fastapi import FastAPI

from backend.app.api.accounts import router as accounts_router
from backend.app.api.health import router as health_router
from backend.app.api.transactions import router as transactions_router
from backend.app.core.config import settings

app = FastAPI(title=settings.app_name)

@app.get("/")
def root():
    return "welcome to offline_payment_sim" 
app.include_router(health_router)
app.include_router(accounts_router)
app.include_router(transactions_router)