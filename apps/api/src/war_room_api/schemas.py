from datetime import datetime

from pydantic import BaseModel, ConfigDict


class HealthResponse(BaseModel):
    status: str
    app: str


class MarketSnapshotOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    market_id: str
    best_yes_price: float | None
    best_no_price: float | None
    volume: float | None
    liquidity: float | None
    spread: float | None
    captured_at: datetime


class MarketOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    question: str
    slug: str | None
    condition_id: str | None
    category: str | None
    active: bool
    closed: bool
    end_date: datetime | None
    updated_at: datetime
    latest_snapshot: MarketSnapshotOut | None = None


class SignalOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    market_id: str
    snapshot_id: int
    kind: str
    severity: str
    score: int
    title: str
    explanation: str
    created_at: datetime
    market_question: str | None = None


class BriefOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    market_id: str
    snapshot_id: int
    title: str
    summary: str
    thesis: str
    risk_level: str
    confidence: int
    recommended_action: str
    created_at: datetime
    market_question: str | None = None


class PaperPositionOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    market_id: str
    snapshot_id: int
    side: str
    status: str
    entry_price: float
    current_price: float
    quantity: float
    notional: float
    unrealized_pnl: float
    rationale: str
    opened_at: datetime
    updated_at: datetime
    market_question: str | None = None


class PaperPerformanceOut(BaseModel):
    open_positions: int
    closed_positions: int
    total_notional: float
    unrealized_pnl: float
    realized_pnl: float
    total_pnl: float
    average_return_pct: float
    win_rate_pct: float
    max_drawdown: float


class AgentRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    market_id: str
    snapshot_id: int
    agent_name: str
    status: str
    input_summary: str
    output_summary: str
    duration_ms: int
    started_at: datetime
    finished_at: datetime
    market_question: str | None = None


class IngestionRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    source: str
    status: str
    rows_seen: int
    rows_written: int
    error_message: str | None
    started_at: datetime
    finished_at: datetime | None


class SourceHealthOut(BaseModel):
    name: str
    url: str
    status: str
    http_status: int | None
    latency_ms: int
    error_message: str | None
