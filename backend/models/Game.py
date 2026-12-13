from typing import Optional, List
from fastapi import HTTPException

from dto.dto_classes import (
    CardDTO,
    GameStateResponse,
    HumanStateDTO,
    OpponentStateDTO,
)
from enums.Colors import Colors
from models.BotPlayer import BotPlayer
from models.ChangeColor import ChangeColor
from models.ColoredCard import ColoredCard
from models.NumberCard import NumberCard
from models.Player import Player
from models.PlusFour import PlusFour
from models.Rules import Rules
from models.SpecialCard import SpecialCard
from models.Table import Table


class Game:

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
            self.players.append(BotPlayer(f"bot_{i + 1}"))

        # Pesca 7 carte a testa
        for p in self.players:
            for _ in range(7):
                self._draw_for_player(p)

    def _draw_for_player(self, player: Player) -> bool:
        card = self.table.draw()
        if card is None:
            # Caso limite: tutte le 108 carte sono già nelle mani dei giocatori
            return False
        player.add_card(card)
        return True

    def _next_index(self, steps: int = 1) -> int:
        return (self.current_index + self.direction * steps) % len(self.players)

    def _execute_card_play(self, player: Player, card, chosen_color_str: Optional[str] = None):
        chosen_color: Optional[Colors] = None

        if isinstance(card, (PlusFour, ChangeColor)) and not isinstance(player, BotPlayer):
            if not chosen_color_str or chosen_color_str not in Colors.__members__:
                raise HTTPException(status_code=400, detail="Colore selezionato non valido.")
            chosen_color = Colors[chosen_color_str]

        self.table.play_card(card)
        next_player = self.players[self._next_index(1)]

        steps, dir_mult = Rules.activate_card_rules(
            card=card,
            player=player,
            next_player=next_player,
            table=self.table,
            chosen_color=chosen_color,
            num_players=len(self.players),
        )
        self.direction *= dir_mult

        if player.get_hand_card_number() == 0:
            self.finish = True
            self.winner = player.name
            return

        self.current_index = self._next_index(steps)

    def bot_turn(self):
        if self.finish or not isinstance(self.players[self.current_index], BotPlayer):
            return

        bot: BotPlayer = self.players[self.current_index]
        top_card = self.table.show_last_played_card()
        color = self.table.current_color
        idx = bot.select_what_play(top_card, color)

        if idx is None:
            if self._draw_for_player(bot):
                self.bot_actions[bot.name] = "Draw a card"
            else:
                self.bot_actions[bot.name] = "Pass (no cards to draw)"
            self.current_index = self._next_index(1)
        else:
            played = bot.play_card(idx)
            self.bot_actions[bot.name] = f"Play {self._card_label(played)}"
            self._execute_card_play(bot, played)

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

        if isinstance(card, (PlusFour, ChangeColor)) and (
            not chosen_color or chosen_color not in Colors.__members__
        ):
            raise HTTPException(status_code=400, detail="Devi scegliere un colore valido.")

        played = human.play_card(card_index)
        self._execute_card_play(human, played, chosen_color)

    def human_draw(self):
        if self.finish:
            raise HTTPException(status_code=400, detail="La partita è terminata.")
        human = self.players[self.current_index]
        if isinstance(human, BotPlayer):
            raise HTTPException(status_code=400, detail="Non è il tuo turno.")

        self._draw_for_player(human)
        self.current_index = self._next_index(1)

    @staticmethod
    def _serialize_card(card) -> CardDTO:
        return CardDTO(
            type=card.type.name,
            property=card.type_property.name,
            color=card.color.name if isinstance(card, ColoredCard) else None,
            number=card.number if isinstance(card, NumberCard) else None,
        )

    @staticmethod
    def _card_label(card) -> str:
        color = f" {card.color.name}" if isinstance(card, ColoredCard) else ""
        if isinstance(card, NumberCard):
            return f"{card.number}{color}"
        return f"{card.type_property.name}{color}"

    def to_dto(self) -> GameStateResponse:
        human = self.players[0]
        top_card = self.table.show_last_played_card()
        current_color = self.table.current_color
        is_human_turn = (not self.finish) and (self.current_index == 0)

        playable_indices = []
        if is_human_turn:
            for i, c in enumerate(human.hand):
                if Rules.validate_card(c, top_card, current_color):
                    playable_indices.append(i)

        return GameStateResponse(
            finish=self.finish,
            winner=self.winner,
            deck_count=self.table.len_deck(),
            current_color=current_color.name if current_color else None,
            top_card=self._serialize_card(top_card) if top_card else None,
            direction=self.direction,
            current_player=self.players[self.current_index].name,
            is_human_turn=is_human_turn,
            human=HumanStateDTO(
                name=human.name,
                hand=[self._serialize_card(c) for c in human.hand],
                playable_indices=playable_indices,
            ),
            opponents=[
                OpponentStateDTO(
                    name=p.name,
                    cards_count=p.get_hand_card_number(),
                    is_current=idx == self.current_index,
                    last_action=self.bot_actions.get(p.name, ""),
                )
                for idx, p in enumerate(self.players)
                if idx != 0
            ],
        )