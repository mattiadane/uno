import random
from enums.Colors import Colors
from models.ColoredCard import ColoredCard
from models.Player import Player


class BotPlayer(Player):

    def select_what_play(self, field_card, table_color):
        from models.Rules import Rules

        for i, card in enumerate(self.hand):
            if Rules.validate_card(card, field_card, table_color):
                return i
        return None

    def select_change_color(self):
        counts = {
            Colors.RED: 0,
            Colors.BLUE: 0,
            Colors.GREEN: 0,
            Colors.YELLOW: 0,
        }
        for card in self.hand:
            if isinstance(card, ColoredCard) and card.color in counts:
                counts[card.color] += 1

        max_count = max(counts.values())
        if max_count == 0:
            return Colors(random.randint(0, 3))

        best_colors = [color for color, count in counts.items() if count == max_count]
        return random.choice(best_colors)