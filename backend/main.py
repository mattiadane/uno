from typing import Optional, List
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from enums.Colors import Colors
from models.BotPlayer import BotPlayer
from models.ChangeColor import ChangeColor
from models.ChangeLap import ChangeLap
from models.ColoredCard import ColoredCard
from models.NumberCard import NumberCard
from models.Player import Player
from models.PlusFour import PlusFour
from models.PlusTwo import PlusTwo
from models.Rules import Rules
from models.SpecialCard import SpecialCard
from models.StopCard import StopCard
from models.Table import Table

app = FastAPI(title="UNO API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class NewGameRequest(BaseModel):
    player_name: str = "Giocatore"
    bot_count: int = 1


class PlayCardRequest(BaseModel):
    card_index: int
    chosen_color: Optional[str] = None  # "RED", "BLUE", "GREEN", "YELLOW"


class WebUnoGame:

    def __init__(self, player_name: str, bot_count: int):
        self.table = Table()
        self.table.shuffle()
        self.players: List[Player] = []
        self.current_index = 0
        self.direction = 1
        self.finish = False
        self.bot_actions: dict[str, str] = {}
        self.winner: Optional[str] = None

        # Carta iniziale sul tavolo
        first_card = self.table.draw()
        self.table.play_card(first_card)
        if isinstance(first_card, SpecialCard):
            Rules.select_random_color(self.table)

        # Creazione giocatori (umano + bot)
        human = Player(player_name.strip() or "Giocatore")
        self.players.append(human)

        for i in range(max(1, min(bot_count, 3))):
            bot_name = f"bot_{i+1}"
            self.players.append(BotPlayer(bot_name))

        # Pesca 7 carte a testa
        for p in self.players:
            for _ in range(7):
                self._draw_for_player(p)


    def _recycle_deck_if_needed(self):
        if self.table.check_deck_is_empty() and len(self.table.played_cards) > 1:
            top = self.table.played_cards.pop()
            self.table.deck.mazzo.extend(self.table.played_cards)
            self.table.played_cards = [top]
            self.table.shuffle()

    def _draw_for_player(self, player: Player) :
        self._recycle_deck_if_needed()
        card = self.table.draw()
        if card is None:
            self.finish = True
            self.winner = "Pareggio (mazzo esaurito)"
            return False
        player.add_card(card)
        return True

    def _next_index(self, steps: int = 1) -> int:
        return (self.current_index + self.direction * steps) % len(self.players)

    def _apply_card_effects(self, card, player: Player, chosen_color: Optional[str] = None) -> int:
        steps = 1
        next_player = self.players[self._next_index(1)]

        if isinstance(card, PlusFour):
            for _ in range(4):
                self._draw_for_player(next_player)
            self._set_table_color(player, chosen_color)
        elif isinstance(card, PlusTwo):
            for _ in range(2):
                self._draw_for_player(next_player)
        elif isinstance(card, ChangeColor):
            self._set_table_color(player, chosen_color)
        elif isinstance(card, ChangeLap):
            self.direction *= -1
        elif isinstance(card, StopCard):
            steps = 2

        return steps

    def _set_table_color(self, player: Player, chosen_color: Optional[str]):
        if isinstance(player, BotPlayer):
            self.table.current_color = player.select_change_color()
        else:
            if not chosen_color or chosen_color not in Colors.__members__:
                raise HTTPException(status_code=400, detail="Colore selezionato non valido.")
            self.table.current_color = Colors[chosen_color]

    def bot_turn(self):
        if not self.finish and isinstance(self.players[self.current_index], BotPlayer):
            bot: BotPlayer = self.players[self.current_index]
            top_card = self.table.show_last_played_card()
            color = self.table.current_color
            idx = bot.select_what_play(top_card, color)

            if idx is None:
                if self._draw_for_player(bot):
                    self.bot_actions[bot.name] = "Pesca una carta"
                steps = 1
            else:
                card = bot.hand[idx]
                if not Rules.validate_card(card, top_card, color):
                    if self._draw_for_player(bot):
                        self.bot_actions[bot.name] = "Pesca una carta"
                    steps = 1
                else:
                    played = bot.play_card(idx)
                    self.bot_actions[bot.name] = f"Gioca {self._card_label(played)}"
                    self.table.play_card(played)
                    steps = self._apply_card_effects(played, bot)

            if bot.get_hand_card_number() == 0:
                self.finish = True
                self.winner = bot.name
                return

            self.current_index = self._next_index(steps)

    def human_play(self, card_index: int, chosen_color: Optional[str]):
        if self.finish:
            raise HTTPException(status_code=400, detail="La partita è terminata.")
        human = self.players[self.current_index]
        if isinstance(human, BotPlayer):
            raise HTTPException(status_code=400, detail="Non è il tuo turno.")
        if card_index < 0 or card_index >= human.get_hand_card_number():
            raise HTTPException(status_code=400, detail="Indice carta non valido.")

        card = human.hand[card_index]
        top_card = self.table.show_last_played_card()
        color = self.table.current_color

        if not Rules.validate_card(card, top_card, color):
            raise HTTPException(status_code=400, detail="Carta non giocabile su quella attuale.")

        if isinstance(card, (PlusFour, ChangeColor)) and not chosen_color:
            raise HTTPException(status_code=400, detail="Devi scegliere un colore.")

        played = human.play_card(card_index)
        self.table.play_card(played)
        steps = self._apply_card_effects(played, human, chosen_color)

        if human.get_hand_card_number() == 0:
            self.finish = True
            self.winner = human.name
            return

        self.current_index = self._next_index(steps)

    def human_draw(self):
        if self.finish:
            raise HTTPException(status_code=400, detail="La partita è terminata.")
        human = self.players[self.current_index]
        if isinstance(human, BotPlayer):
            raise HTTPException(status_code=400, detail="Non è il tuo turno.")

        self._draw_for_player(human)

        if not self.finish:
            self.current_index = self._next_index(1)

    @staticmethod
    def _serialize_card(card) -> dict:
        return {
            "type": card.type.name,
            "property": card.type_property.name,
            "color": card.color.name if isinstance(card, ColoredCard) else None,
            "number": card.number if isinstance(card, NumberCard) else None,
        }

    @staticmethod
    def _card_label(card) -> str:
        color = f" {card.color.name}" if isinstance(card, ColoredCard) else ""
        if isinstance(card, NumberCard):
            return f"{card.number}{color}"
        return f"{card.type_property.name}{color}"

    def to_dict(self) -> dict:
        human = self.players[0]
        top_card = self.table.show_last_played_card()
        current_color = self.table.current_color
        is_human_turn = (not self.finish) and (self.current_index == 0)

        playable_indices = []
        if is_human_turn:
            for i, c in enumerate(human.hand):
                if Rules.validate_card(c, top_card, current_color):
                    playable_indices.append(i)

        return {
            "finish": self.finish,
            "winner": self.winner,
            "deck_count": self.table.len_deck(),
            "current_color": current_color.name if current_color else None,
            "top_card": self._serialize_card(top_card),
            "direction": self.direction,
            "current_player": self.players[self.current_index].name,
            "is_human_turn": is_human_turn,
            "human": {
                "name": human.name,
                "hand": [self._serialize_card(c) for c in human.hand],
                "playable_indices": playable_indices,
            },
            "opponents": [
                {
                    "name": p.name,
                    "cards_count": p.get_hand_card_number(),
                    "is_current": idx == self.current_index,
                    "last_action" : self.bot_actions.get(p.name, ""),
                }
                for idx, p in enumerate(self.players)
                if idx != 0
            ]
        }


current_game: Optional[WebUnoGame] = None


@app.post("/api/game/new")
def new_game(req: NewGameRequest):
    global current_game
    current_game = WebUnoGame(req.player_name, req.bot_count)
    return current_game.to_dict()


@app.get("/api/game/state")
def get_state():
    if current_game is None:
        raise HTTPException(status_code=404, detail="Nessuna partita attiva.")
    return current_game.to_dict()


@app.post("/api/game/play")
def play_card(req: PlayCardRequest):
    if current_game is None:
        raise HTTPException(status_code=404, detail="Nessuna partita attiva.")
    current_game.human_play(req.card_index, req.chosen_color)
    return current_game.to_dict()


@app.post("/api/game/draw")
def draw_card():
    if current_game is None:
        raise HTTPException(status_code=404, detail="Nessuna partita attiva.")
    current_game.human_draw()
    return current_game.to_dict()


@app.post("/api/game/botplay")
def play_botplay():
    if current_game is None:
        raise HTTPException(status_code=404, detail="Nessuna partita attiva.")
    current_game.bot_turn()
    return current_game.to_dict()
