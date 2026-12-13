from enums.Colors import Colors
from models.ColoredCard import ColoredCard
from models.Deck import Deck


class Table:

    def __init__(self):
        self.deck = Deck()
        self.played_cards = []
        self.current_color = Colors.BLUE

    def shuffle(self):
        self.deck.shuffle()

    def clear(self):
        self.deck.clear()
        self.played_cards.clear()

    def recycle_played_cards(self):
        """Rimescola gli scarti nel mazzo lasciando sul tavolo l'ultima carta giocata."""
        if self.deck.check_deck_is_empty() and len(self.played_cards) > 1:
            top = self.played_cards.pop()
            self.deck.mazzo.extend(self.played_cards)
            self.played_cards = [top]
            self.shuffle()

    def draw(self):
        self.recycle_played_cards()
        return self.deck.draw()

    def len_deck(self):
        return self.deck.len_deck()

    def check_deck_is_empty(self):
        return self.deck.check_deck_is_empty()

    def play_card(self, card):
        self.played_cards.append(card)
        if isinstance(card, ColoredCard):
            self.current_color = card.color
        else:
            self.current_color = None

    def show_last_played_card(self):
        if not self.played_cards:
            return None
        return self.played_cards[-1]

    def change_table_color(self, color: Colors) -> Colors:
        self.current_color = color
        return self.current_color