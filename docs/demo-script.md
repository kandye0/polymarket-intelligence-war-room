# Demo Script

## 30-Second Pitch

Polymarket Intelligence War Room is a realtime AI-assisted dashboard that monitors prediction markets, detects unusual movements, gathers evidence, explains what changed, and simulates paper-trading decisions. It is built as a zero-cost local portfolio project, with an Oracle/APEX-compatible data model for enterprise-style deployment.

## Demo Flow

1. Open War Room dashboard.
2. Show ranked alerts.
3. Click a market with a high anomaly score.
4. Show timeline: price, volume, spread, signal markers.
5. Open AI brief:
   - what changed,
   - why it may matter,
   - what evidence supports it,
   - what is uncertain,
   - what risk flags exist.
6. Show paper-trading simulation:
   - hypothetical entry,
   - exit rule,
   - current PnL,
   - historical performance.
7. Show audit log:
   - agent run time,
   - source list,
   - input data,
   - generated findings.
8. Explain optional APEX mapping:
   - same data model,
   - APEX dashboard for enterprise users,
   - Python workers continue to handle ingestion and agents.

## Interview Talking Points

- Why APEX is not used for the worker engine.
- How realtime ingestion differs from periodic polling.
- How source tracking prevents unverifiable AI claims.
- How paper trading makes the project measurable.
- How the schema can migrate from SQLite to Oracle.
- How the system would be deployed with zero, low, or enterprise budget.

## Technical Risks To Discuss Honestly

- Prediction market data can be noisy and illiquid.
- Signals are not financial advice.
- LLM outputs need source grounding and auditability.
- Free infrastructure limits affect realtime reliability.
- Backtesting can overfit if not designed carefully.

