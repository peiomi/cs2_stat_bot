from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import models
from .routes import routers
from .database import Base, engine

app = FastAPI()

# there is no traditional frontend yet (just a discord bot)
# but it is prepared for one 

origins = [
    "http://localhost.tiangolo.com",
    "https://localhost.tiangolo.com",
    "http://localhost",
    "http://localhost:8080",
    "http://localhost:5173" # for React development change port if different 
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

for router in routers:
    app.include_router(router)

@app.get("/")
def root():
    return {"message": "CS2 bot API"}

"""
MESSAGE TO TOMMORROW ME: 
- i need to make sure event extraction logic makes sense for 
users uploading demos that were already uploaded by another user
- finish snapshot extraction/loading

- daurnt forget to update alembic if you make changes to the table beyond is_trade
- make tests for event extractors 


- (for later) do an /update-ranks command for guild leaderboards 
- do member on member violence stats - only if played on same team/friendly fire dmg
- if users are in the same guild as a member that uploaded a demo and are also in demo, 
automatically extract/upload their stats from that demo
- kills through smokes map ?? just stat maybe
- trade dashboard for guild/teammates
# of trades, were they in a position to trade
"""