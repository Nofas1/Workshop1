from fastapi import FastAPI

from .routes import router

app = FastAPI(
    title="Eurostat Country Data API",
    description="API for Eurostat data covering Poland, Austria, and Spain.",
    version="1.0.0",
)

app.include_router(router)
