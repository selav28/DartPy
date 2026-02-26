from sqlalchemy import Column, ForeignKey, Integer, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class Player(Base):
    __tablename__ = "players"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, index=True)
    nickname = Column(String, nullable=True)
    photo = Column(String, nullable=True)

class PlayerStats(Base):
    __tablename__ = "player_stats"

    id = Column(Integer, primary_key=True, index=True)
    player_id = Column(Integer, ForeignKey("players.id"))
    season = Column(String)
    pg = Column(Integer)
    pp = Column(Integer)
    pf = Column(Integer)
    pc = Column(Integer)
    location = Column(String, default="N/A")

class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    game_type = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)

    current_turn = Column(Integer, default=0)
    finished = Column(Integer, default=0) 

    players = relationship("MatchPlayer", back_populates="match")


class MatchPlayer(Base):
    __tablename__ = "match_players"

    id = Column(Integer, primary_key=True, index=True)
    match_id = Column(Integer, ForeignKey("matches.id"))
    player_id = Column(Integer, ForeignKey("players.id"))
    score = Column(Integer)

    match = relationship("Match", back_populates="players")