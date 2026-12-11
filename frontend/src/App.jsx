import { useState, useEffect } from "react";
import { COLOR_MAP, COLOR_LABELS } from "./constants/card";
import UnoCard from "./components/UnoCard";
import ColorPicker from "./components/ColorPicker";
import SetupScreen from "./components/SetupScreen";

const API_URL = "http://localhost:8000/api";

export default function App() {
  const [game, setGame] = useState(null);
  const [playerName, setPlayerName] = useState("Mario");
  const [botCount, setBotCount] = useState(1);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [pendingWildIndex, setPendingWildIndex] = useState(null);

  async function apiCall(endpoint, options = {}) {
    setLoading(true);
    setError("");
    try {
      const res = await fetch(`${API_URL}${endpoint}`, {
        headers: { "Content-Type": "application/json" },
        ...options,
      });
      const data = await res.json();
      if (!res.ok) {
        throw new Error(data.detail || "Errore durante la richiesta");
      }
      setGame(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  useEffect(() => {
    if (!game || game.finish || game.is_human_turn || loading) return;

    // Ritardo casuale tra 1500ms (1.5s) e 2800ms (2.8s)
    const delay = Math.floor(Math.random() * 5000) + 6000;

    const timer = setTimeout(() => {
      apiCall("/game/botplay", { method: "POST" });
    }, delay);

    return () => clearTimeout(timer);
  }, [game, loading]);

  function startNewGame(e) {
    e?.preventDefault();
    setPendingWildIndex(null);
    apiCall("/game/new", {
      method: "POST",
      body: JSON.stringify({ player_name: playerName, bot_count: Number(botCount) }),
    });
  }

  function handleCardClick(index, card) {
    if (!game?.is_human_turn || loading) return;
    if (card.property === "PLUS_FOUR" || card.property === "CHANGE_COLOUR") {
      setPendingWildIndex(index);
      return;
    }
    apiCall("/game/play", {
      method: "POST",
      body: JSON.stringify({ card_index: index }),
    });
  }

  function handleColorSelect(color) {
    const idx = pendingWildIndex;
    setPendingWildIndex(null);
    apiCall("/game/play", {
      method: "POST",
      body: JSON.stringify({ card_index: idx, chosen_color: color }),
    });
  }

  function handleDraw() {
    if (!game?.is_human_turn || loading) return;
    apiCall("/game/draw", { method: "POST" });
  }

  if (!game) {
    return (
      <SetupScreen
        playerName={playerName}
        setPlayerName={setPlayerName}
        botCount={botCount}
        setBotCount={setBotCount}
        onStart={startNewGame}
        loading={loading}
        error={error}
      />
    );
  }

  return (
    <div className="flex min-h-screen flex-col justify-between bg-linear-to-br from-slate-950 via-slate-900 to-slate-800 text-white">
      {/* Topbar */}
      <header className="flex flex-wrap items-center justify-between gap-4 border-b border-white/10 bg-slate-950/60 px-6 py-4 backdrop-blur-md">
        <span className="text-2xl font-black tracking-widest text-amber-400">
          UNO
        </span>

        <div className="flex flex-wrap items-center gap-2 text-xs font-semibold sm:text-sm">
          <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-slate-300">
            Mazzo: <strong className="text-white">{game.deck_count}</strong>
          </span>
          <span className="rounded-full border border-white/10 bg-white/5 px-3 py-1 text-slate-300">
            Giro:{" "}
            <strong className="text-white">
              {game.direction === 1 ? "↻ Orario" : "↺ Antiorario"}
            </strong>
          </span>
          <span className="rounded-full border border-amber-400/30 bg-amber-400/15 px-3 py-1 text-amber-300">
            Turno: <strong>{game.current_player}</strong>
          </span>
        </div>

        <button
          className="cursor-pointer rounded-lg border border-white/15 bg-white/10 px-4 py-2 text-sm font-medium text-slate-200 transition hover:bg-white/20"
          onClick={() => setGame(null)}
        >
          Nuova Partita
        </button>
      </header>

      {/* Banner Errore */}
      {error && (
        <div className="mx-auto mt-4 w-full max-w-xl rounded-xl border border-red-500/30 bg-red-500/15 px-4 py-3 text-center text-sm font-medium text-red-200">
          {error}
        </div>
      )}

      {/* Sezione Avversari (Bot) */}
      {/* Avversari */}
      <section className="flex flex-wrap justify-center gap-4">
        {game.opponents.map((bot, idx) => (
          <div
            key={idx}
            className={`min-w-42.5 rounded-xl border-2 bg-black/35 px-5 py-3 text-center transition-colors ${
              bot.is_current ? "border-[#fdd835]" : "border-transparent"
            }`}
          >
            <h3 className="font-bold">{bot.name}</h3>
            <p className="text-sm text-white/80">{bot.cards_count} carte</p>

            {/* Indicatore turno attivo del bot */}
            {bot.is_current && !game.finish && (
              <span className="mt-1 inline-block animate-pulse text-xs font-semibold text-[#fdd835]">
                Sta pensando...
              </span>
            )}

            <div className="mt-2 flex justify-center gap-1">
              {Array.from({ length: Math.min(bot.cards_count, 7) }).map((_, i) => (
                <span
                  key={i}
                  className="h-5.5 w-3.5 rounded-[3px] border-[1.5px] border-[#e53935] bg-[#111]"
                />
              ))}
            </div>

            {bot.last_action && (
              <div className="mt-2 inline-block rounded-full bg-white/15 px-2.5 py-1 text-[0.8rem] font-semibold text-white">
                {bot.last_action}
              </div>
            )}
          </div>
        ))}
      </section>

      {/* Tavolo Centrale (Mazzo + Scarti) */}
      <main className="my-8 flex flex-wrap items-center justify-center gap-10 px-4">
        {/* Mazzo da pesca */}
        <div className="flex flex-col items-center">
          <button
            onClick={handleDraw}
            disabled={!game.is_human_turn || loading || game.finish}
            title="Pesca una carta"
            className="flex h-36 w-24 cursor-pointer flex-col items-center justify-center rounded-xl border-4 border-white/90 bg-linear-to-br from-rose-600 via-red-700 to-slate-950 text-white shadow-xl transition hover:scale-105 active:scale-95 disabled:cursor-not-allowed disabled:opacity-60 disabled:hover:scale-100"
          >
            <span className="text-2xl font-black tracking-widest text-amber-400 drop-shadow">
              UNO
            </span>
            <small className="mt-1 text-[10px] font-bold tracking-widest text-white/80">
              PESCA
            </small>
          </button>
        </div>

        {/* Pila degli scarti + Colore attivo */}
        <div className="flex flex-col items-center gap-3">
          <UnoCard card={game.top_card} playable={false} disabled />

          <div className="flex items-center gap-2 rounded-full border border-white/10 bg-slate-950/70 px-4 py-1.5 text-xs font-medium text-slate-300">
            Colore attivo:
            <span
              className="inline-block h-3.5 w-3.5 rounded-full border border-white/50 shadow-sm"
              style={{ backgroundColor: COLOR_MAP[game.current_color] || "#888" }}
            />
            <strong className="text-white">
              {COLOR_LABELS[game.current_color] || "-"}
            </strong>
          </div>
        </div>
      </main>

      {/* Banner Vittoria */}
      {game.finish && (
        <div className="mx-auto my-4 flex flex-col items-center gap-4 rounded-2xl border border-amber-400/40 bg-slate-900/95 px-8 py-6 text-center shadow-2xl">
          <h2 className="text-2xl font-black text-amber-400">
            Partita terminata! Vincitore: {game.winner}
          </h2>
          <button
            className="cursor-pointer rounded-xl bg-amber-500 px-6 py-2.5 text-sm font-bold uppercase tracking-wider text-slate-950 transition hover:bg-amber-400"
            onClick={startNewGame}
          >
            Gioca ancora
          </button>
        </div>
      )}

      {/* Area Giocatore Umano */}
      <section className="border-t border-white/10 bg-slate-950/70 px-6 py-5 backdrop-blur-md">
        <div className="mx-auto mb-4 flex max-w-6xl flex-wrap items-center justify-between gap-3">
          <div className="flex flex-wrap items-center gap-3">
            <h3 className="text-base font-bold text-white sm:text-lg">
              La tua mano ({game.human.name}) — {game.human.hand.length} carte
            </h3>

            {/* Ultima azione del giocatore umano */}
            {game.human.last_action && (
              <span className="rounded-full border border-amber-400/40 bg-amber-400/15 px-3 py-0.5 text-xs font-semibold text-amber-200">
                {game.human.last_action}
              </span>
            )}
          </div>

          {game.is_human_turn && !game.finish && (
            <button
              className="cursor-pointer rounded-xl bg-amber-500 px-4 py-2 text-sm font-bold text-slate-950 shadow transition hover:bg-amber-400 disabled:cursor-not-allowed disabled:opacity-50"
              onClick={handleDraw}
              disabled={loading}
            >
              Pesca Carta
            </button>
          )}
        </div>

        <div className="mx-auto flex max-w-6xl flex-wrap items-center justify-center gap-3 pt-3">
          {game.human.hand.map((card, index) => {
            const isPlayable = game.human.playable_indices.includes(index);
            return (
              <UnoCard
                key={index}
                card={card}
                playable={isPlayable}
                disabled={!isPlayable || !game.is_human_turn || loading || game.finish}
                onClick={() => handleCardClick(index, card)}
              />
            );
          })}
        </div>
      </section>

      {pendingWildIndex !== null && (
        <ColorPicker
          onSelect={handleColorSelect}
          onCancel={() => setPendingWildIndex(null)}
        />
      )}
    </div>
  );
}