from fastapi import FastAPI

from . import models
from .routes import routers
from .database import Base, engine

app = FastAPI()

for router in routers:
    app.include_router(router)

@app.get("/")
def root():
    return {"message": "CS2 bot API"}

"""
MESSAGE TO TOMMORROW ME: 
 - add KAST info to player stats table 
    - added is_trade to kill event model, need to figure out how to determine trade
 - remember to do alembic revision for every differnt change 
 (not one after changing a bunch of tables)
"""