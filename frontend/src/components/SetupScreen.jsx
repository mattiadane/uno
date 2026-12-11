export default function SetupScreen({
  playerName,
  setPlayerName,
  botCount,
  setBotCount,
  onStart,
  loading,
  error,
}) {
  return (
    <div className="flex min-h-screen items-center justify-center bg-linear-to-br from-slate-950 via-slate-900 to-slate-800 p-4 text-white">
      <div className="w-full max-w-md rounded-2xl border border-white/10 bg-slate-900/90 p-8 shadow-2xl backdrop-blur-md">
        <h1 className="mb-8 text-center text-5xl font-black tracking-widest text-amber-400 drop-shadow">
          UNO
        </h1>

        <form onSubmit={onStart} className="flex flex-col gap-5">
          <label className="flex flex-col gap-1.5 text-sm font-semibold text-slate-300">
            Nome giocatore
            <input
              type="text"
              value={playerName}
              onChange={(e) => setPlayerName(e.target.value)}
              required
              className="rounded-xl border border-white/15 bg-slate-800 px-4 py-2.5 text-base font-normal text-white outline-none transition focus:border-amber-400 focus:ring-2 focus:ring-amber-400/30"
            />
          </label>

          <label className="flex flex-col gap-1.5 text-sm font-semibold text-slate-300">
            Numero di Bot
            <select
              value={botCount}
              onChange={(e) => setBotCount(e.target.value)}
              className="cursor-pointer rounded-xl border border-white/15 bg-slate-800 px-4 py-2.5 text-base font-normal text-white outline-none transition focus:border-amber-400 focus:ring-2 focus:ring-amber-400/30"
            >
              <option value={1}>1 Bot</option>
              <option value={2}>2 Bot</option>
              <option value={3}>3 Bot</option>
            </select>
          </label>

          <button
            type="submit"
            disabled={loading}
            className="mt-2 cursor-pointer rounded-xl bg-amber-500 py-3 text-base font-bold uppercase tracking-wider text-slate-950 shadow-lg transition hover:bg-amber-400 active:scale-98 disabled:cursor-not-allowed disabled:opacity-50"
          >
            {loading ? "Avvio..." : "Inizia Partita"}
          </button>
        </form>

        {error && (
          <p className="mt-4 rounded-lg border border-red-500/30 bg-red-500/15 px-3 py-2 text-center text-sm font-medium text-red-300">
            {error}
          </p>
        )}
      </div>
    </div>
  );
}