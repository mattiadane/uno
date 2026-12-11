export const COLOR_MAP = {
  RED: "#e53935",
  BLUE: "#1e88e5",
  GREEN: "#43a047",
  YELLOW: "#fdd835",
};

export const COLOR_LABELS = {
  RED: "Rosso",
  BLUE: "Blu",
  GREEN: "Verde",
  YELLOW: "Giallo",
};

export function getCardDisplay(card) {
  if (!card) return "";
  switch (card.property) {
    case "NUMBER":
      return String(card.number);
    case "PROHIBITION":
      return "⊘";
    case "CHANGE_LAP":
      return "⇄";
    case "PLUS_TWO":
      return "+2";
    case "PLUS_FOUR":
      return "+4";
    case "CHANGE_COLOUR":
      return "🎨";
    default:
      return "?";
  }
}

export function getCardSubLabel(card) {
  if (!card) return "";
  switch (card.property) {
    case "PROHIBITION":
      return "STOP";
    case "CHANGE_LAP":
      return "GIRO";
    case "PLUS_TWO":
      return "PESCA 2";
    case "PLUS_FOUR":
      return "JOLLY +4";
    case "CHANGE_COLOUR":
      return "COLORE";
    default:
      return "";
  }
}