import React from "react";
import ReactDOM from "react-dom/client";
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bell,
  Database,
  Gauge,
  RadioTower,
  Search,
  ShieldCheck,
  Wallet,
  TrendingUp
} from "lucide-react";
import {
  Area,
  Bar,
  CartesianGrid,
  ComposedChart,
  ReferenceDot,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis
} from "recharts";
import "./styles.css";

type MarketSnapshot = {
  id: number;
  market_id: string;
  best_yes_price: number | null;
  best_no_price: number | null;
  volume: number | null;
  liquidity: number | null;
  spread: number | null;
  captured_at: string;
};

type Market = {
  id: string;
  question: string;
  slug: string | null;
  condition_id: string | null;
  category: string | null;
  active: boolean;
  closed: boolean;
  end_date: string | null;
  updated_at: string;
  latest_snapshot: MarketSnapshot | null;
};

type Signal = {
  id: number;
  market_id: string;
  snapshot_id: number;
  kind: string;
  severity: "low" | "medium" | "high" | "critical" | string;
  score: number;
  title: string;
  explanation: string;
  created_at: string;
  market_question: string | null;
};

type Brief = {
  id: number;
  market_id: string;
  snapshot_id: number;
  title: string;
  summary: string;
  thesis: string;
  risk_level: "low" | "medium" | "high" | string;
  confidence: number;
  recommended_action: string;
  created_at: string;
  market_question: string | null;
};

type PaperPosition = {
  id: number;
  market_id: string;
  snapshot_id: number;
  side: string;
  status: string;
  entry_price: number;
  current_price: number;
  quantity: number;
  notional: number;
  unrealized_pnl: number;
  rationale: string;
  opened_at: string;
  updated_at: string;
  market_question: string | null;
};

type PaperPerformance = {
  open_positions: number;
  closed_positions: number;
  total_notional: number;
  unrealized_pnl: number;
  realized_pnl: number;
  total_pnl: number;
  average_return_pct: number;
  win_rate_pct: number;
  max_drawdown: number;
};

type AgentRun = {
  id: number;
  market_id: string;
  snapshot_id: number;
  agent_name: string;
  status: string;
  input_summary: string;
  output_summary: string;
  duration_ms: number;
  started_at: string;
  finished_at: string;
  market_question: string | null;
};

type LoadState =
  | { status: "loading" }
  | { status: "error"; message: string }
  | {
      status: "ready";
      markets: Market[];
      signals: Signal[];
      positions: PaperPosition[];
      performance: PaperPerformance;
    };

const currency = new Intl.NumberFormat("en-US", {
  maximumFractionDigits: 0
});

const percent = new Intl.NumberFormat("en-US", {
  style: "percent",
  maximumFractionDigits: 1
});

function formatNumber(value: number | null | undefined): string {
  if (value === null || value === undefined) return "-";
  return currency.format(value);
}

function formatPercent(value: number | null | undefined): string {
  if (value === null || value === undefined) return "-";
  return percent.format(value);
}

function scoreMarket(market: Market): number {
  const snapshot = market.latest_snapshot;
  if (!snapshot) return 0;

  const volumeScore = Math.min((snapshot.volume ?? 0) / 25000, 40);
  const liquidityScore = Math.min((snapshot.liquidity ?? 0) / 10000, 25);
  const uncertaintyScore =
    snapshot.best_yes_price === null
      ? 0
      : Math.max(0, 25 - Math.abs(snapshot.best_yes_price - 0.5) * 50);
  const spreadScore = Math.max(0, 10 - (snapshot.spread ?? 0) * 20);

  return Math.round(volumeScore + liquidityScore + uncertaintyScore + spreadScore);
}

function useMarkets(): LoadState {
  const [state, setState] = React.useState<LoadState>({ status: "loading" });

  React.useEffect(() => {
    let cancelled = false;

    async function loadMarkets() {
      try {
        const [marketsResponse, signalsResponse, positionsResponse, performanceResponse] = await Promise.all([
          fetch("/api/markets"),
          fetch("/api/signals"),
          fetch("/api/paper/positions"),
          fetch("/api/paper/performance")
        ]);
        if (!marketsResponse.ok) {
          throw new Error(`Markets API returned ${marketsResponse.status}`);
        }
        if (!signalsResponse.ok) {
          throw new Error(`Signals API returned ${signalsResponse.status}`);
        }
        if (!positionsResponse.ok) {
          throw new Error(`Paper positions API returned ${positionsResponse.status}`);
        }
        if (!performanceResponse.ok) {
          throw new Error(`Paper performance API returned ${performanceResponse.status}`);
        }
        const markets = (await marketsResponse.json()) as Market[];
        const signals = (await signalsResponse.json()) as Signal[];
        const positions = (await positionsResponse.json()) as PaperPosition[];
        const performance = (await performanceResponse.json()) as PaperPerformance;
        if (!cancelled) {
          setState({ status: "ready", markets, signals, positions, performance });
        }
      } catch (error) {
        if (!cancelled) {
          setState({
            status: "error",
            message: error instanceof Error ? error.message : "Unknown error"
          });
        }
      }
    }

    loadMarkets();
    const id = window.setInterval(loadMarkets, 15000);
    return () => {
      cancelled = true;
      window.clearInterval(id);
    };
  }, []);

  return state;
}

function useMarketSnapshots(marketId: string | null) {
  const [snapshots, setSnapshots] = React.useState<MarketSnapshot[]>([]);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    if (!marketId) {
      setSnapshots([]);
      return;
    }

    let cancelled = false;

    async function loadSnapshots() {
      try {
        const response = await fetch(`/api/markets/${marketId}/snapshots?limit=80`);
        if (!response.ok) {
          throw new Error(`Snapshots API returned ${response.status}`);
        }
        const data = (await response.json()) as MarketSnapshot[];
        if (!cancelled) {
          setSnapshots(data.reverse());
          setError(null);
        }
      } catch (loadError) {
        if (!cancelled) {
          setError(loadError instanceof Error ? loadError.message : "Unknown error");
        }
      }
    }

    loadSnapshots();
    const id = window.setInterval(loadSnapshots, 15000);
    return () => {
      cancelled = true;
      window.clearInterval(id);
    };
  }, [marketId]);

  return { snapshots, error };
}

function useMarketBrief(marketId: string | null) {
  const [brief, setBrief] = React.useState<Brief | null>(null);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    if (!marketId) {
      setBrief(null);
      return;
    }

    let cancelled = false;

    async function loadBrief() {
      try {
        const response = await fetch(`/api/briefs/markets/${marketId}/latest`);
        if (response.status === 404) {
          if (!cancelled) {
            setBrief(null);
            setError(null);
          }
          return;
        }
        if (!response.ok) {
          throw new Error(`Brief API returned ${response.status}`);
        }
        const data = (await response.json()) as Brief;
        if (!cancelled) {
          setBrief(data);
          setError(null);
        }
      } catch (loadError) {
        if (!cancelled) {
          setError(loadError instanceof Error ? loadError.message : "Unknown error");
        }
      }
    }

    loadBrief();
    const id = window.setInterval(loadBrief, 15000);
    return () => {
      cancelled = true;
      window.clearInterval(id);
    };
  }, [marketId]);

  return { brief, error };
}

function useMarketAgentRuns(marketId: string | null) {
  const [runs, setRuns] = React.useState<AgentRun[]>([]);
  const [error, setError] = React.useState<string | null>(null);

  React.useEffect(() => {
    if (!marketId) {
      setRuns([]);
      return;
    }

    let cancelled = false;

    async function loadRuns() {
      try {
        const response = await fetch(`/api/agent-runs/markets/${marketId}?limit=6`);
        if (!response.ok) {
          throw new Error(`Agent runs API returned ${response.status}`);
        }
        const data = (await response.json()) as AgentRun[];
        if (!cancelled) {
          setRuns(data);
          setError(null);
        }
      } catch (loadError) {
        if (!cancelled) {
          setError(loadError instanceof Error ? loadError.message : "Unknown error");
        }
      }
    }

    loadRuns();
    const id = window.setInterval(loadRuns, 15000);
    return () => {
      cancelled = true;
      window.clearInterval(id);
    };
  }, [marketId]);

  return { runs, error };
}

function App() {
  const state = useMarkets();
  const [selectedMarketId, setSelectedMarketId] = React.useState<string | null>(null);

  const markets = state.status === "ready" ? state.markets : [];
  const signals = state.status === "ready" ? state.signals : [];
  const positions = state.status === "ready" ? state.positions : [];
  const performance =
    state.status === "ready"
      ? state.performance
      : {
          open_positions: 0,
          closed_positions: 0,
          total_notional: 0,
          unrealized_pnl: 0,
          realized_pnl: 0,
          total_pnl: 0,
          average_return_pct: 0,
          win_rate_pct: 0,
          max_drawdown: 0
        };
  const rankedMarkets = React.useMemo(
    () => [...markets].sort((a, b) => scoreMarket(b) - scoreMarket(a)),
    [markets]
  );
  const selectedMarket =
    rankedMarkets.find((market) => market.id === selectedMarketId) ?? rankedMarkets[0] ?? null;
  const snapshotState = useMarketSnapshots(selectedMarket?.id ?? null);
  const briefState = useMarketBrief(selectedMarket?.id ?? null);
  const agentRunState = useMarketAgentRuns(selectedMarket?.id ?? null);

  const totalVolume = markets.reduce((sum, market) => {
    return sum + (market.latest_snapshot?.volume ?? 0);
  }, 0);
  const avgScore =
    rankedMarkets.length === 0
      ? 0
      : Math.round(rankedMarkets.reduce((sum, market) => sum + scoreMarket(market), 0) / rankedMarkets.length);
  const selectedSignals = selectedMarket
    ? signals.filter((signal) => signal.market_id === selectedMarket.id)
    : [];
  const selectedPositions = selectedMarket
    ? positions.filter((position) => position.market_id === selectedMarket.id)
    : [];

  return (
    <main className="appShell">
      <aside className="sideRail" aria-label="Navigation">
        <div className="brandMark">
          <RadioTower size={24} />
        </div>
        <button className="railButton active" title="War Room" aria-label="War Room">
          <Activity size={20} />
        </button>
        <button className="railButton" title="Signals" aria-label="Signals">
          <Gauge size={20} />
        </button>
        <button className="railButton" title="Evidence" aria-label="Evidence">
          <Search size={20} />
        </button>
        <button className="railButton" title="Data" aria-label="Data">
          <Database size={20} />
        </button>
      </aside>

      <section className="workspace">
        <header className="topBar">
          <div>
            <p className="eyebrow">Polymarket Intelligence</p>
            <h1>War Room</h1>
          </div>
          <div className="statusPill">
            <span className={state.status === "ready" ? "liveDot" : "warnDot"} />
            {state.status === "ready" ? "Local API connected" : "Waiting for API"}
          </div>
        </header>

        <section className="metricsGrid" aria-label="System metrics">
          <Metric icon={<BarChart3 size={18} />} label="Tracked markets" value={String(markets.length)} />
          <Metric icon={<TrendingUp size={18} />} label="Total volume" value={`$${formatNumber(totalVolume)}`} />
          <Metric icon={<Bell size={18} />} label="Active signals" value={String(signals.length)} />
          <Metric icon={<Wallet size={18} />} label="Paper PnL" value={`$${performance.total_pnl.toFixed(2)}`} />
        </section>

        {state.status === "error" ? (
          <section className="emptyState">
            <AlertTriangle size={28} />
            <h2>Backend unavailable</h2>
            <p>{state.message}</p>
          </section>
        ) : (
          <section className="contentGrid">
            <MarketTable
              markets={rankedMarkets}
              signals={signals}
              selectedMarketId={selectedMarket?.id ?? null}
              onSelect={setSelectedMarketId}
            />
            <MarketDetail
              market={selectedMarket}
              signals={selectedSignals}
              positions={selectedPositions}
              snapshots={snapshotState.snapshots}
              snapshotError={snapshotState.error}
              brief={briefState.brief}
              briefError={briefState.error}
              agentRuns={agentRunState.runs}
              agentRunError={agentRunState.error}
              avgScore={avgScore}
            />
          </section>
        )}
      </section>
    </main>
  );
}

function Metric({
  icon,
  label,
  value
}: {
  icon: React.ReactNode;
  label: string;
  value: string;
}) {
  return (
    <article className="metric">
      <div className="metricIcon">{icon}</div>
      <div>
        <p>{label}</p>
        <strong>{value}</strong>
      </div>
    </article>
  );
}

function MarketTable({
  markets,
  signals,
  selectedMarketId,
  onSelect
}: {
  markets: Market[];
  signals: Signal[];
  selectedMarketId: string | null;
  onSelect: (id: string) => void;
}) {
  const signalCounts = React.useMemo(() => {
    return signals.reduce<Record<string, number>>((counts, signal) => {
      counts[signal.market_id] = (counts[signal.market_id] ?? 0) + 1;
      return counts;
    }, {});
  }, [signals]);

  return (
    <section className="panel marketPanel">
      <div className="panelHeader">
        <div>
          <p className="eyebrow">Radar</p>
          <h2>Ranked markets</h2>
        </div>
        <span className="panelBadge">{markets.length} active</span>
      </div>

      <div className="tableWrap">
        <table>
          <thead>
            <tr>
              <th>Score</th>
              <th>Market</th>
              <th>YES</th>
              <th>Volume</th>
              <th>Spread</th>
              <th>Signals</th>
            </tr>
          </thead>
          <tbody>
            {markets.map((market) => {
              const score = scoreMarket(market);
              return (
                <tr
                  key={market.id}
                  className={market.id === selectedMarketId ? "selectedRow" : ""}
                  onClick={() => onSelect(market.id)}
                >
                  <td>
                    <span className="scoreBadge">{score}</span>
                  </td>
                  <td>
                    <div className="marketQuestion">{market.question}</div>
                    <div className="marketMeta">{market.category ?? "Uncategorized"}</div>
                  </td>
                  <td>{formatPercent(market.latest_snapshot?.best_yes_price)}</td>
                  <td>${formatNumber(market.latest_snapshot?.volume)}</td>
                  <td>{formatPercent(market.latest_snapshot?.spread)}</td>
                  <td>
                    <span className="signalCount">{signalCounts[market.id] ?? 0}</span>
                  </td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function MarketDetail({
  market,
  signals,
  positions,
  snapshots,
  snapshotError,
  brief,
  briefError,
  agentRuns,
  agentRunError,
  avgScore
}: {
  market: Market | null;
  signals: Signal[];
  positions: PaperPosition[];
  snapshots: MarketSnapshot[];
  snapshotError: string | null;
  brief: Brief | null;
  briefError: string | null;
  agentRuns: AgentRun[];
  agentRunError: string | null;
  avgScore: number;
}) {
  if (!market) {
    return (
      <section className="panel detailPanel emptyState">
        <Activity size={28} />
        <h2>No market data yet</h2>
        <p>Run ingestion to populate the War Room.</p>
      </section>
    );
  }

  const snapshot = market.latest_snapshot;
  const score = scoreMarket(market);

  return (
    <section className="panel detailPanel">
      <div className="panelHeader">
        <div>
          <p className="eyebrow">Selected market</p>
          <h2>{market.question}</h2>
        </div>
        <span className="scoreLarge">{score}</span>
      </div>

      <div className="probabilityBlock">
        <div>
          <span>YES probability</span>
          <strong>{formatPercent(snapshot?.best_yes_price)}</strong>
        </div>
        <div className="probabilityTrack">
          <span style={{ width: `${Math.max(0, Math.min(100, (snapshot?.best_yes_price ?? 0) * 100))}%` }} />
        </div>
      </div>

      <div className="detailStats">
        <DetailStat label="NO price" value={formatPercent(snapshot?.best_no_price)} />
        <DetailStat label="Volume" value={`$${formatNumber(snapshot?.volume)}`} />
        <DetailStat label="Liquidity" value={`$${formatNumber(snapshot?.liquidity)}`} />
        <DetailStat label="Spread" value={formatPercent(snapshot?.spread)} />
      </div>

      <section className="briefBlock">
        <div className="briefHeader">
          <AlertTriangle size={18} />
          <span>Agent briefing</span>
        </div>
        {brief ? (
          <>
            <div className="briefMeta">
              <span className={`riskPill ${brief.risk_level}`}>{brief.risk_level} risk</span>
              <span>{brief.confidence}/100 confidence</span>
            </div>
            <p>{brief.summary}</p>
            <p>{brief.thesis}</p>
            <strong className="briefAction">{brief.recommended_action}</strong>
          </>
        ) : (
          <p>
            No brief exists yet. Current average radar score is {avgScore}. Run ingestion to
            generate deterministic agent briefs.
          </p>
        )}
        {briefError ? <p className="briefError">{briefError}</p> : null}
      </section>

      <section className="signalsBlock">
        <div className="signalsHeader">
          <Bell size={18} />
          <span>Signals</span>
        </div>
        {signals.length === 0 ? (
          <p className="mutedText">No signals for this market yet.</p>
        ) : (
          <div className="signalList">
            {signals.map((signal) => (
              <article className={`signalItem ${signal.severity}`} key={signal.id}>
                <div>
                  <span className="signalKind">{signal.kind.replaceAll("_", " ")}</span>
                  <h3>{signal.title}</h3>
                  <p>{signal.explanation}</p>
                </div>
                <strong>{signal.score}</strong>
              </article>
            ))}
          </div>
        )}
      </section>

      <SnapshotChart snapshots={snapshots} signals={signals} error={snapshotError} />
      <PaperPositions positions={positions} />
      <AgentRunAudit runs={agentRuns} error={agentRunError} />
    </section>
  );
}

function DetailStat({ label, value }: { label: string; value: string }) {
  return (
    <div className="detailStat">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function SnapshotChart({
  snapshots,
  signals,
  error
}: {
  snapshots: MarketSnapshot[];
  signals: Signal[];
  error: string | null;
}) {
  const signalBySnapshot = React.useMemo(() => {
    return signals.reduce<Record<number, Signal>>((bySnapshot, signal) => {
      const current = bySnapshot[signal.snapshot_id];
      if (!current || signal.score > current.score) {
        bySnapshot[signal.snapshot_id] = signal;
      }
      return bySnapshot;
    }, {});
  }, [signals]);

  const chartData = snapshots.map((snapshot, index) => ({
    label: `${index + 1}`,
    time: new Date(snapshot.captured_at).toLocaleTimeString([], {
      hour: "2-digit",
      minute: "2-digit"
    }),
    yes: snapshot.best_yes_price === null ? null : Number((snapshot.best_yes_price * 100).toFixed(2)),
    volume: snapshot.volume === null ? 0 : Number((snapshot.volume / 1000).toFixed(1)),
    signalScore: signalBySnapshot[snapshot.id]?.score ?? null,
    signalTitle: signalBySnapshot[snapshot.id]?.title ?? null,
    index: index + 1
  }));
  const signalMarkers = chartData.filter((point) => point.signalScore !== null && point.yes !== null);

  return (
    <section className="chartBlock">
      <div className="chartHeader">
        <div>
          <span>Snapshot timeline</span>
          <strong>{snapshots.length} points</strong>
        </div>
        {error ? <em>{error}</em> : null}
      </div>

      {chartData.length === 0 ? (
        <p className="mutedText">No snapshots available for this market yet.</p>
      ) : (
        <div className="chartFrame">
          <ResponsiveContainer width="100%" height={240}>
            <ComposedChart data={chartData} margin={{ top: 14, right: 14, left: -18, bottom: 0 }}>
              <defs>
                <linearGradient id="yesPrice" x1="0" x2="0" y1="0" y2="1">
                  <stop offset="5%" stopColor="#245e4f" stopOpacity={0.46} />
                  <stop offset="95%" stopColor="#245e4f" stopOpacity={0.04} />
                </linearGradient>
              </defs>
              <CartesianGrid stroke="rgba(31, 61, 52, 0.14)" vertical={false} />
              <XAxis dataKey="label" tick={{ fill: "#66776f", fontSize: 11 }} tickLine={false} axisLine={false} />
              <YAxis
                yAxisId="price"
                domain={[0, 100]}
                tick={{ fill: "#66776f", fontSize: 11 }}
                tickFormatter={(value) => `${value}%`}
                tickLine={false}
                axisLine={false}
              />
              <YAxis yAxisId="volume" hide />
              <Tooltip
                formatter={(value, name) => {
                  if (name === "volume") return [`$${value}k`, "Volume"];
                  return [`${value}%`, "YES"];
                }}
                labelFormatter={(label, payload) => {
                  const point = payload?.[0]?.payload;
                  return point?.time ? `Snapshot ${label} at ${point.time}` : `Snapshot ${label}`;
                }}
                contentStyle={{
                  border: "1px solid rgba(31, 61, 52, 0.18)",
                  borderRadius: 8,
                  background: "#fffaf0"
                }}
              />
              <Bar
                yAxisId="volume"
                dataKey="volume"
                fill="rgba(240, 184, 79, 0.42)"
                radius={[4, 4, 0, 0]}
                isAnimationActive={false}
              />
              <Area
                yAxisId="price"
                type="monotone"
                dataKey="yes"
                stroke="#245e4f"
                strokeWidth={3}
                fill="url(#yesPrice)"
                connectNulls
                isAnimationActive={false}
              />
              {signalMarkers.map((point) => (
                <ReferenceDot
                  key={`${point.label}-${point.signalScore}`}
                  yAxisId="price"
                  x={point.label}
                  y={point.yes ?? 0}
                  r={5}
                  fill="#b84a3f"
                  stroke="#fffaf0"
                  strokeWidth={2}
                />
              ))}
            </ComposedChart>
          </ResponsiveContainer>
        </div>
      )}
    </section>
  );
}

function PaperPositions({ positions }: { positions: PaperPosition[] }) {
  return (
    <section className="paperBlock">
      <div className="signalsHeader">
        <ShieldCheck size={18} />
        <span>Paper positions</span>
      </div>
      {positions.length === 0 ? (
        <p className="mutedText">No simulated position for this market yet.</p>
      ) : (
        <div className="paperList">
          {positions.map((position) => (
            <article className="paperItem" key={position.id}>
              <div>
                <span className="signalKind">{position.side} / {position.status}</span>
                <h3>${position.notional.toFixed(0)} notional</h3>
                <p>{position.rationale}</p>
              </div>
              <strong className={position.unrealized_pnl >= 0 ? "positivePnl" : "negativePnl"}>
                ${position.unrealized_pnl.toFixed(2)}
              </strong>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}

function AgentRunAudit({ runs, error }: { runs: AgentRun[]; error: string | null }) {
  return (
    <section className="auditBlock">
      <div className="signalsHeader">
        <Database size={18} />
        <span>Agent audit trail</span>
      </div>
      {error ? <p className="briefError">{error}</p> : null}
      {runs.length === 0 ? (
        <p className="mutedText">No agent runs recorded for this market yet.</p>
      ) : (
        <div className="auditList">
          {runs.map((run) => (
            <article className="auditItem" key={run.id}>
              <div className="auditTopline">
                <strong>{run.agent_name}</strong>
                <span>{run.duration_ms}ms</span>
              </div>
              <p>{run.input_summary}</p>
              <p>{run.output_summary}</p>
            </article>
          ))}
        </div>
      )}
    </section>
  );
}

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
