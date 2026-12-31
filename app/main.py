from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.database import Base, engine
from app.routers import auth_routes, transaction_routes


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        Base.metadata.create_all(bind=engine)
    except Exception:
        pass
    yield


app = FastAPI(title="Personal Expense Tracker API", lifespan=lifespan)

app.include_router(auth_routes.router)
app.include_router(transaction_routes.router)


@app.get("/")
def root():
    return {"message": "Expense Tracker API is running"}
