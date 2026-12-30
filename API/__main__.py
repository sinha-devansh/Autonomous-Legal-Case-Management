from fastapi import FastAPI
from API.routes import router

app = FastAPI()

app.include_router(router)