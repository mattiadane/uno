from typing import Optional, List
from pydantic import BaseModel, Field


class NewGameRequest(BaseModel):
    player_name: str = Field(default="Giocatore", min_length=1, max_length=30)
    bot_count: int = Field(default=1, ge=1, le=3)


class PlayCardRequest(BaseModel):
    card_index: int = Field(..., ge=0)
    chosen_color: Optional[str] = None  # "RED", "BLUE", "GREEN", "YELLOW"


class CardDTO(BaseModel):
    type: str
    property: str
    color: Optional[str] = None
    number: Optional[int] = None


class HumanStateDTO(BaseModel):
    name: str
    hand: List[CardDTO]
    playable_indices: List[int]


class OpponentStateDTO(BaseModel):
    name: str
    cards_count: int
    is_current: bool
    last_action: str


class GameStateResponse(BaseModel):
    finish: bool
    winner: Optional[str] = None
    deck_count: int
    current_color: Optional[str] = None
    top_card: Optional[CardDTO] = None
    direction: int
    current_player: str
    is_human_turn: bool
    human: HumanStateDTO
    opponents: List[OpponentStateDTO]