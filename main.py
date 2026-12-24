from routers import users

from .database import engine, Base
from fastapi import FastAPI

Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(
    users.router,
)
