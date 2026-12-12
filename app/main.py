from fastapi import FastAPI

from . import models
from .routes import routers
from .database import Base, engine

app = FastAPI()
Base.metadata.create_all(bind=engine)

for router in routers:
    app.include_router(router)

@app.get("/")
def root():
    return {"message": "CS2 bot API"}

"""
MESSAGE TO TOMMORROW ME: 
 - rebuild tables with new models 
 - add KAST info to player stats table
 - figure out how you will keep track of enemy positions @ time of nade events
"""