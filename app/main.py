from fastapi import FastAPI
from app.api import grants

app = FastAPI(title="Document Access Grant Service")
app.include_router(grants.router)
