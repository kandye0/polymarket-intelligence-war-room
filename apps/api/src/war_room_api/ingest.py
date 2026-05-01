import argparse
import asyncio

from war_room_api.db import SessionLocal, init_db
from war_room_api.services.ingestion import ingest_markets


async def _ingest_markets(limit: int, offline_sample: bool, source: str) -> None:
    init_db()
    resolved_source = "sample" if offline_sample else source
    with SessionLocal() as session:
        try:
            run = await ingest_markets(session, limit=limit, source=resolved_source)
        except Exception as exc:
            message = str(exc) or exc.__class__.__name__
            print(f"ingestion failed: {message}")
            raise SystemExit(1) from None
        print(
            f"ingestion {run.status}: seen={run.rows_seen} written={run.rows_written} run_id={run.id}"
        )


def main() -> None:
    parser = argparse.ArgumentParser(prog="war-room-ingest")
    subparsers = parser.add_subparsers(dest="command", required=True)

    markets_parser = subparsers.add_parser("markets")
    markets_parser.add_argument("--limit", type=int, default=100)
    markets_parser.add_argument(
        "--source",
        choices=["auto", "polymarket", "sample"],
        default="polymarket",
        help="Choose data source. Auto tries Polymarket first, then sample fallback.",
    )
    markets_parser.add_argument(
        "--offline-sample",
        action="store_true",
        help="Deprecated alias for --source sample.",
    )

    args = parser.parse_args()
    if args.command == "markets":
        asyncio.run(
            _ingest_markets(
                limit=args.limit,
                offline_sample=args.offline_sample,
                source=args.source,
            )
        )


if __name__ == "__main__":
    main()
