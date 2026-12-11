import { COLOR_MAP, getCardDisplay, getCardSubLabel } from "../constants/card";

export default function UnoCard({ card, playable, onClick, disabled }) {
  const bg = card.color ? COLOR_MAP[card.color] : "#1e293b";
  const isLight = card.color === "YELLOW";

  return (
    <button
      style={{ backgroundColor: bg }}
      onClick={onClick}
      disabled={disabled}
      className={`relative flex h-36 w-24 shrink-0 select-none flex-col items-center justify-center rounded-xl border-4 border-white/90 shadow-lg transition-all duration-200 ${
        isLight ? "text-slate-950" : "text-white"
      } ${
        playable
          ? "cursor-pointer -translate-y-3 ring-4 ring-amber-400 shadow-amber-400/30 hover:-translate-y-4 hover:scale-105 active:scale-95"
          : "cursor-default opacity-80"
      } disabled:pointer-events-none`}
    >
      {/* Angolo in alto a sinistra */}
      <span className="absolute left-2 top-1.5 text-sm font-black leading-none drop-shadow-sm">
        {getCardDisplay(card)}
      </span>

      {/* Simbolo/Numero centrale */}
      <span className="text-3xl font-black tracking-tight drop-shadow">
        {getCardDisplay(card)}
      </span>

      {/* Sottotitolo azione (es. +2, Salta, Cambio) */}
      {getCardSubLabel(card) && (
        <span className="mt-1 rounded bg-black/20 px-1.5 py-0.5 text-[10px] font-bold uppercase tracking-wider">
          {getCardSubLabel(card)}
        </span>
      )}

      {/* Angolo in basso a destra (capovolto) */}
      <span className="absolute bottom-1.5 right-2 rotate-180 text-sm font-black leading-none drop-shadow-sm">
        {getCardDisplay(card)}
      </span>
    </button>
  );
}