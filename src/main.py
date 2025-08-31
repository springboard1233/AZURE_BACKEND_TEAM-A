from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .routes import api_router


app = FastAPI(title="Azure Demand Forecasting API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173", "http://127.0.0.1:3000", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "ok", "service": "azure-demand-forecasting-backend"}


app.include_router(api_router, prefix="/api")


