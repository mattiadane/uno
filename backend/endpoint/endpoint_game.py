from typing import Optional
from fastapi import APIRouter, HTTPException

from dto.dto_classes import GameStateResponse, NewGameRequest, PlayCardRequest
from models.Game import Game

router = APIRouter(prefix="/api/game", tags=["Game"])

current_game: Optional[Game] = None


def _get_active_game() -> Game:
    if current_game is None:
        raise HTTPException(status_code=404, detail="Nessuna partita attiva.")
    return current_game


@router.post("/new", response_model=GameStateResponse)
def new_game(req: NewGameRequest):
    global current_game
    current_game = Game(req.player_name, req.bot_count)
    return current_game.to_dto()


@router.get("/state", response_model=GameStateResponse)
def get_state():
    game = _get_active_game()
    return game.to_dto()


@router.post("/play", response_model=GameStateResponse)
def play_card(req: PlayCardRequest):
    game = _get_active_game()
    game.human_play(req.card_index, req.chosen_color)
    return game.to_dto()


@router.post("/draw", response_model=GameStateResponse)
def draw_card():
    game = _get_active_game()
    game.human_draw()
    return game.to_dto()


@router.post("/botplay", response_model=GameStateResponse)
def play_botplay():
    game = _get_active_game()
    game.bot_turn()
    return game.to_dto()