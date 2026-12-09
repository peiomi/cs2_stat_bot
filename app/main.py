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
 - kill events need to be fixed, round_num + 1 -> x, y, z coords need to be attacker OR victim
 - answer: do i need to add a start_t_side/start_ct_side team indicator to player_match_stats?
 - rebuild tables with new models 
"""