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
- now that event tables/routes are changed fix event extractors
 - add KAST info to player stats table 
    - added is_trade to kill event model, need to figure out how to determine trade
 - remember to do alembic revision for every differnt change 
 (not one after changing a bunch of tables)

 - (for later) do an /update-ranks command for guild leaderboards 
 - do member on member violence stats - only if played on same team/friendly fire dmg
 - if users are in the same guild as a member that uploaded a demo and are also in demo, 
 automatically extract/upload their stats from that demo
 - kills through smokes map ?? just stat maybe
"""