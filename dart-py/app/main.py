from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from .database import engine, Base, SessionLocal
from .models import MatchPlayer,Match, Player, PlayerStats
from .services import crawler
import threading
from fastapi import Form
from typing import List
from fastapi.responses import RedirectResponse
from fastapi import Body
from fastapi.responses import JSONResponse

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Darts Stats API")

templates = Jinja2Templates(directory="app/templates")

# Generador de sesión de DB
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@app.get("/", response_class=HTMLResponse)
def landing(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


def start_crawler():
    """Función que arranca el crawling en segundo plano"""
    # Se pueden ajustar estos valores si quieres recorrer más jugadores o más hilos
    crawler.crawl_all_players(start_id=1, end_id=10000, max_workers=5)


@app.on_event("startup")
def startup_event():
    # Lanzar el crawler en un hilo para no bloquear FastAPI
    thread = threading.Thread(target=start_crawler, daemon=True)
    thread.start()


# Enrutado de la aplicación
@app.get("/nueva-partida", response_class=HTMLResponse)
def nueva_partida(request: Request):
    db = SessionLocal()
    players = db.query(Player).all()
    db.close()
    return templates.TemplateResponse(
        "nueva_partida.html",
        {"request": request, "players": players}
    )


@app.get("/historico", response_class=HTMLResponse)
def historico(request: Request):
    return templates.TemplateResponse("historico.html", {"request": request})


@app.get("/estadisticas", response_class=HTMLResponse)
def estadisticas(request: Request):
    return templates.TemplateResponse("estadisticas.html", {"request": request})


@app.get("/estadisticas/jugadores", response_class=HTMLResponse)
def estadisticas_jugadores(request: Request):
    db: Session = SessionLocal()
    try:
        players = db.query(Player).all()
        return templates.TemplateResponse(
            "jugadores.html",
            {"request": request, "players": players}
        )
    finally:
        db.close()

@app.get("/jugar/x01", response_class=HTMLResponse)
def jugar_x01(request: Request, valor: int):
    return templates.TemplateResponse(
        "jugar_x01.html",
        {"request": request, "valor": valor}
    )

@app.get("/jugar/cricket", response_class=HTMLResponse)
def jugar_cricket(request: Request):
    return templates.TemplateResponse(
        "jugar_cricket.html",
        {"request": request}
    )

@app.post("/crear-partida")
def crear_partida(game_type: str = Form(...), players: List[int] = Form(...)):
    db = SessionLocal()

    match = Match(game_type=game_type)
    db.add(match)
    db.commit()
    db.refresh(match)

    match_id = match.id

    # Score inicial
    initial_score = int(game_type) if game_type != "cricket" else 0

    for player_id in players:
        mp = MatchPlayer(
            match_id=match_id,
            player_id=player_id,
            score=initial_score
        )
        db.add(mp)

    db.commit()
    db.close()

    return RedirectResponse(url=f"/partida/{match_id}", status_code=303)

@app.get("/partida/{match_id}", response_class=HTMLResponse)
def ver_partida(match_id: int, request: Request):
    db = SessionLocal()
    match = db.query(Match).filter(Match.id == match_id).first()
    db.close()

    return templates.TemplateResponse(
        "partida.html",
        {"request": request, "match": match}
    )

@app.post("/partida/{match_id}/tirar")
def tirar(match_id: int, puntos: int = Body(...)):
    db = SessionLocal()

    match = db.query(Match).filter(Match.id == match_id).first()

    if match.finished:
        db.close()
        return JSONResponse({"error": "Partida finalizada"})

    players = match.players
    current_player = players[match.current_turn]

    nuevo_score = current_player.score - puntos

    # Logica X01
    if nuevo_score < 0:
        # BUST no cambia puntuación
        resultado = "BUST"
    elif nuevo_score == 0:
        current_player.score = 0
        match.finished = 1
        resultado = "WIN"
    else:
        current_player.score = nuevo_score
        resultado = "OK"

    # Cambiar turno si no gano
    if not match.finished:
        match.current_turn = (match.current_turn + 1) % len(players)

    db.commit()

    data = {
        "resultado": resultado,
        "scores": [
            {
                "name": mp.player.name,
                "score": mp.score
            }
            for mp in players
        ],
        "current_turn": match.current_turn,
        "finished": match.finished
    }

    db.close()
    return JSONResponse(data)