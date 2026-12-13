# UNO – Full-Stack Web Game (Python & React)

This project is an implementation of the classic UNO card game, powered by a Python backend and a modern React front-end.

I originally developed the core game engine during high school as a command-line project, focusing on game rules, turn management, and basic decision-making for a computer opponent. Later, I expanded the project by building a React front-end to provide an interactive graphical interface on top of the original Python logic.

## 🎮 Game Overview

The application allows you to play a full match of UNO in your browser against a computer opponent:
- **Human player** vs. **Bot player**

### Gameplay features:
- Full UNO rules (colors, numbers, special cards)
- Turn-based system
- Card drawing when no valid move is available
- Automatic win detection when a player reaches zero cards
- Bot decision logic based on rule-based evaluation
- Interactive web interface built with React

## 🤖 Bot Logic (Rule-Based, No Reinforcement Learning)

The bot does not use reinforcement learning or advanced AI techniques. Instead, it follows a deterministic rule-based strategy:

1. **Selecting a Move**
   The bot scans its hand from the first card to the last and plays the first valid card according to UNO rules. If no valid card is found, it draws a card.

2. **Card Validation**
   A card is considered playable if:
   - It matches the color of the current table color
   - It matches the number of the field card
   - It is a special card (which the bot treats as always playable)
   
   *Note: The bot has no priority system for special cards like +2, +4, Skip, or Reverse—it simply plays the first legal card it finds.*

3. **Choosing a Color for Wild Cards**
   When playing a Wild or +4 card, the bot:
   - Counts how many cards it has of each color
   - Chooses the color it has the most cards of
   - Picks a random color in case of a tie

This simple heuristic makes the bot predictable but functional.

## 🛠️ Technologies Used

- **Backend:** Python 3
- **Frontend:** React (JavaScript/TypeScript, HTML, CSS)
- **Containerization:** Docker & Docker Compose

## 🚀 How to Run

1. Clone the repository:
   ```bash
   git clone https://github.com/mattiadane/UNO
   ```
2. Run the game:
   ```bash
   python3 main.py
   ```

The game starts directly in the terminal.

---

## 👤 Author

Developed by **Mattia Danese**  
One of my first programming projects created during high school.
