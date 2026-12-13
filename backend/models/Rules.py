import random
from typing import Optional
from enums.Colors import Colors
from models.BotPlayer import BotPlayer
from models.ChangeColor import ChangeColor
from models.ChangeLap import ChangeLap
from models.ColoredCard import ColoredCard
from models.NumberCard import NumberCard
from models.PlusFour import PlusFour
from models.PlusTwo import PlusTwo
from models.SpecialCard import SpecialCard
from models.StopCard import StopCard


class Rules:

    @staticmethod
    def validate_card(player_card, table_card, table_current_color) -> bool:
        # 1. Carte speciali nere (+4, Cambia Colore): sempre giocabili
        if isinstance(player_card, SpecialCard):
            return True

        # 2. Stesso colore del tavolo
        if isinstance(player_card, ColoredCard) and player_card.color == table_current_color:
            return True

        # 3. Stesso numero
        if isinstance(player_card, NumberCard) and isinstance(table_card, NumberCard):
            return player_card.number == table_card.number

        # 4. Stessa carta azione (+2 su +2, Proibizione su Proibizione, Cambio Giro su Cambio Giro)
        if type(player_card) is type(table_card) and not isinstance(player_card, NumberCard):
            return True

        return False

    @staticmethod
    def reshuffle_if_needed(table):
        table.recycle_played_cards()

    @staticmethod
    def activate_card_rules(
        card,
        player,
        next_player,
        table,
        chosen_color: Optional[Colors] = None,
        num_players: int = 2,
    ) -> tuple[int, int]:
        steps = 1
        direction_multiplier = 1

        if isinstance(card, PlusFour):
            for _ in range(4):
                drawn = table.draw()
                if drawn:
                    next_player.add_card(drawn)
            Rules.change_color(player, table, chosen_color)

        elif isinstance(card, PlusTwo):
            for _ in range(2):
                drawn = table.draw()
                if drawn:
                    next_player.add_card(drawn)

        elif isinstance(card, ChangeColor):
            Rules.change_color(player, table, chosen_color)

        elif isinstance(card, StopCard):
            # Carta Proibizione: salta il giocatore successivo
            steps = 2


        elif isinstance(card, ChangeLap):

            # Inverte sempre la direzione del giro (1 <-> -1)
            direction_multiplier = -1
            # In 2 giocatori (1v1) vale anche come Proibizione (rigioca chi l'ha tirata)
            if num_players <= 2:
                steps = 2

        return steps, direction_multiplier

    @staticmethod
    def change_color(player, table, chosen_color: Optional[Colors] = None):
        if isinstance(player, BotPlayer):
            table.change_table_color(player.select_change_color())
        elif chosen_color is not None:
            table.change_table_color(chosen_color)
        else:
            raise ValueError("Colore non specificato per il cambio colore.")

    @staticmethod
    def select_random_color(table):
        color = Colors(random.randint(0, 3))
        table.change_table_color(color)