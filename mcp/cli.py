"""Command line entry point for the X10 MCP server."""

from __future__ import annotations

import argparse
import asyncio
import logging
import os
import sys
from typing import Iterable, Optional

from x10.perpetual.accounts import StarkPerpetualAccount

from .server import build_server
from .state import X10MCPState

ENVIRONMENT_CHOICES = ("testnet", "mainnet")


def _env_int(name: str) -> Optional[int]:
    value = os.getenv(name)
    if value is None:
        return None
    try:
        return int(value)
    except ValueError as exc:  # pragma: no cover - defensive
        raise SystemExit(f"Environment variable {name} must be an integer") from exc


def _env_flag(name: str) -> bool:
    value = os.getenv(name)
    if value is None:
        return False
    return value.lower() in {"1", "true", "yes", "on"}


def _build_static_account(
    *,
    vault: Optional[str],
    private_key: Optional[str],
    public_key: Optional[str],
    api_key: Optional[str],
) -> StarkPerpetualAccount | None:
    provided = [vault, private_key, public_key, api_key]
    if all(provided):
        return StarkPerpetualAccount(
            vault=vault, private_key=private_key, public_key=public_key, api_key=api_key
        )
    if any(provided):
        missing = [
            name
            for name, value in zip(
                ["vault", "stark_private_key", "stark_public_key", "api_key"], provided
            )
            if not value
        ]
        joined = ", ".join(missing)
        raise SystemExit(
            "Incomplete Stark account configuration. Provide either all credentials or none. Missing: "
            + joined
        )
    return None


def _parse_arguments(argv: Optional[Iterable[str]]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Launch the X10 MCP server.")
    parser.add_argument(
        "--environment",
        choices=ENVIRONMENT_CHOICES,
        default=os.getenv("X10_MCP_ENVIRONMENT", "testnet"),
        help="Default environment to target (default: %(default)s).",
    )
    parser.add_argument(
        "--stark-vault",
        dest="vault",
        default=os.getenv("X10_MCP_STARK_VAULT"),
        help="Stark vault identifier for authenticated operations (optional).",
    )
    parser.add_argument(
        "--stark-private-key",
        dest="stark_private_key",
        default=os.getenv("X10_MCP_STARK_PRIVATE_KEY"),
        help="Direct Stark private key in hex for authenticated operations (optional).",
    )
    parser.add_argument(
        "--stark-public-key",
        dest="stark_public_key",
        default=os.getenv("X10_MCP_STARK_PUBLIC_KEY"),
        help="Direct Stark public key in hex for authenticated operations (optional).",
    )
    parser.add_argument(
        "--api-key",
        dest="api_key",
        default=os.getenv("X10_MCP_API_KEY"),
        help="X10 API key for authenticated operations (optional).",
    )
    parser.add_argument(
        "--l1-private-key",
        dest="l1_private_key",
        default=os.getenv("X10_MCP_L1_PRIVATE_KEY"),
        help="Ethereum private key used to derive Stark credentials and manage accounts.",
    )
    parser.add_argument(
        "--account-id",
        dest="account_id",
        type=int,
        default=_env_int("X10_MCP_ACCOUNT_ID"),
        help="Preferred account id when activating trading (optional).",
    )
    parser.add_argument(
        "--account-index",
        dest="account_index",
        type=int,
        default=_env_int("X10_MCP_ACCOUNT_INDEX"),
        help="Preferred account index when activating trading (optional).",
    )
    parser.add_argument(
        "--force-new-api-key",
        dest="force_new_api_key",
        action="store_true",
        default=_env_flag("X10_MCP_FORCE_NEW_API_KEY"),
        help="Create a fresh API key even if one already exists.",
    )
    parser.add_argument(
        "--log-level",
        default=os.getenv("X10_MCP_LOG_LEVEL", "INFO"),
        help="Logging level to use when running the server.",
    )
    return parser.parse_args(list(argv) if argv is not None else None)


def main(argv: Optional[Iterable[str]] = None) -> None:
    args = _parse_arguments(argv)

    logging.basicConfig(
        level=getattr(logging, str(args.log_level).upper(), logging.INFO)
    )
    logger = logging.getLogger(__name__)

    account = _build_static_account(
        vault=args.vault,
        private_key=args.stark_private_key,
        public_key=args.stark_public_key,
        api_key=args.api_key,
    )

    state = X10MCPState(
        default_environment=args.environment,
        stark_account=account,
        l1_private_key=args.l1_private_key,
    )

    if args.l1_private_key:
        try:
            asyncio.run(
                state.activate_account(
                    environment_name=args.environment,
                    account_id=args.account_id,
                    account_index=args.account_index,
                    force_new_api_key=args.force_new_api_key,
                )
            )
            logger.info("Account activated successfully")
        except Exception as exc:  # pragma: no cover - startup validation
            logger.warning(
                "Failed to activate account during startup: %s. "
                "The server will start anyway. Use x10_use_account tool to activate later.",
                exc
            )

    server = build_server(state)

    try:
        server.run(transport="stdio")
    except KeyboardInterrupt:
        logger.info("Shutting down X10 MCP server")
        try:
            asyncio.run(state.close())
        except RuntimeError:
            pass
        sys.exit(0)


if __name__ == "__main__":
    main()
