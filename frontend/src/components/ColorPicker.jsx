import { COLOR_MAP, COLOR_LABELS } from "../constants/card";

export default function ColorPicker({ onSelect, onCancel }) {
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/70 p-4 backdrop-blur-sm">
      <div className="w-full max-w-sm rounded-2xl border border-white/10 bg-slate-900 p-6 text-center text-white shadow-2xl">
        <h3 className="mb-5 text-lg font-bold tracking-wide">
          Scegli il nuovo colore
        </h3>

        <div className="mb-6 grid grid-cols-2 gap-3">
          {Object.keys(COLOR_MAP).map((color) => (
            <button
              key={color}
              className="cursor-pointer rounded-xl py-4 text-sm font-bold uppercase tracking-wider text-white shadow-md transition-transform hover:scale-105 active:scale-95"
              style={{ backgroundColor: COLOR_MAP[color] }}
              onClick={() => onSelect(color)}
            >
              {COLOR_LABELS[color]}
            </button>
          ))}
        </div>

        <button
          className="w-full cursor-pointer rounded-lg border border-white/20 bg-white/10 px-4 py-2 text-sm font-medium text-slate-200 transition hover:bg-white/20"
          onClick={onCancel}
        >
          Annulla
        </button>
      </div>
    </div>
  );
}