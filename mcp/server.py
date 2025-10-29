"""Model Context Protocol server for the X10 SDK."""

from __future__ import annotations

from decimal import Decimal
from typing import Any, Dict, Optional

from .state import X10MCPState

try:  # pragma: no cover - optional dependency
    from mcp.server.fastmcp import FastMCP
except ImportError as exc:  # pragma: no cover - make failure explicit for users
    raise ImportError(
        "The 'mcp' package is required to run the X10 MCP server. "
        "Install it with: pip install 'x10-python-trading-starknet[mcp]'"
    ) from exc


def build_server(state: X10MCPState) -> FastMCP:
    """Create an MCP server bound to *state*."""

    server = FastMCP("x10-mcp")

    # Resources
    @server.resource("x10://environments/{environment_name}")
    async def get_environment(environment_name: str) -> Dict[str, Any]:
        """Get information about a specific environment (testnet or mainnet)."""
        environment = state.resolve_environment(environment_name)
        return {
            "name": environment.name,
            "label": environment.label,
            "description": environment.description,
            "apiBaseUrl": environment.config.api_base_url,
            "streamUrl": environment.config.stream_url,
        }

    # Market Tools
    @server.tool()
    async def x10_list_markets(environment: Optional[str] = None) -> Dict[str, Any]:
        """
        List all markets available in the selected environment.
        
        Args:
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.list_markets(environment)

    @server.tool()
    async def x10_market_statistics(market: str, environment: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieve statistics for a single market.
        
        Args:
            market: Market symbol, e.g. BTC-USD
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.get_market_statistics(market, environment)

    @server.tool()
    async def x10_orderbook(market: str, environment: Optional[str] = None) -> Dict[str, Any]:
        """
        Fetch the latest order book snapshot for a market.
        
        Args:
            market: Market symbol, e.g. BTC-USD
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.get_orderbook(market, environment)

    @server.tool()
    async def x10_candles(
        market: str,
        candle_type: str,
        interval: str,
        limit: Optional[int] = None,
        environment: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Retrieve recent candle data for a market.
        
        Args:
            market: Market symbol, e.g. BTC-USD
            candle_type: Candle category, e.g. spot or perpetual
            interval: Time interval enum, e.g. 1m, 1h, 1d
            limit: Maximum number of candles to fetch (1-500)
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.get_candles(
            market=market,
            candle_type=candle_type,
            interval=interval,
            limit=limit,
            environment_name=environment,
        )

    # Account Tools
    @server.tool()
    async def x10_accounts(environment: Optional[str] = None) -> Dict[str, Any]:
        """
        List trading accounts accessible with the configured private key.
        
        Args:
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.list_accounts(environment)

    @server.tool()
    async def x10_use_account(
        account_id: Optional[int] = None,
        account_index: Optional[int] = None,
        force_new_api_key: bool = False,
        environment: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Activate an account for authenticated operations using the provided private key.
        
        Args:
            account_id: Specific account id to activate
            account_index: Account index to activate when id is unknown
            force_new_api_key: Generate a fresh API key instead of reusing an existing one
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.activate_account(
            environment_name=environment,
            account_id=account_id,
            account_index=account_index,
                force_new_api_key=force_new_api_key,
            )

    @server.tool()
    async def x10_active_account(environment: Optional[str] = None) -> Dict[str, Any]:
        """
        Show the currently active account for authenticated calls.
        
        Args:
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.describe_active_account(environment)

    @server.tool()
    async def x10_account_overview(environment: Optional[str] = None) -> Dict[str, Any]:
        """
        Retrieve account information from the trading API (requires an active account).
        
        Args:
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.get_account_overview(environment)

    @server.tool()
    async def x10_balance(environment: Optional[str] = None) -> Dict[str, Any]:
        """
        Fetch the current account balance (requires configured Stark credentials).
        
        Args:
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.get_balance(environment)

    @server.tool()
    async def x10_positions(environment: Optional[str] = None) -> Dict[str, Any]:
        """
        List open perpetual positions (requires configured Stark credentials).
        
        Args:
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.get_positions(environment)

    @server.tool()
    async def x10_open_orders(
        market: Optional[str] = None,
        environment: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        List open orders for the active account (requires configured Stark credentials).
        
        Args:
            market: Optional market filter, e.g. BTC-USD
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.get_open_orders(environment_name=environment, market=market)

    # Order Management Tools
    @server.tool()
    async def x10_place_order(
        market: str,
        amount: str,
        price: str,
        side: str,
        post_only: bool = False,
        reduce_only: bool = False,
        environment: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Place a limit order via the REST API (requires configured Stark credentials).
        
        Args:
            market: Market symbol, e.g. BTC-USD
            amount: Synthetic asset amount, decimal encoded as string
            price: Limit price, decimal encoded as string
            side: Order side (BUY or SELL)
            post_only: Whether the order should be post-only
            reduce_only: Whether the order should reduce position size only
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.place_order(
            market=market,
            amount=Decimal(amount),
            price=Decimal(price),
            side=side,
            post_only=post_only,
            reduce_only=reduce_only,
            environment_name=environment,
        )

    @server.tool()
    async def x10_cancel_order(
        order_id: Optional[int] = None,
        external_id: Optional[str] = None,
        environment: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Cancel an existing order by id or external id (requires configured Stark credentials).
        
        Args:
            order_id: Numeric order id returned by the API
            external_id: External id supplied during order placement
            environment: Optional environment to target (testnet or mainnet). Defaults to server's default.
        """
        return await state.cancel_order(
            environment_name=environment,
            order_id=order_id,
            external_id=external_id,
        )

    # Prompts
    @server.prompt()
    async def x10_help() -> str:
        """Describe how to use the X10 MCP integration."""
        return (
            "Use the available tools to explore markets, activate an account, and manage trading activity. "
            "Provide X10_MCP_L1_PRIVATE_KEY (or --l1-private-key) so the server can derive Stark credentials "
            "and API keys automatically, or start it with explicit Stark credentials if preferred.\n\n"
            "Available tool categories:\n"
            "- Market data: x10_list_markets, x10_market_statistics, x10_orderbook, x10_candles\n"
            "- Account management: x10_accounts, x10_use_account, x10_active_account, x10_account_overview\n"
            "- Portfolio: x10_balance, x10_positions, x10_open_orders\n"
            "- Trading: x10_place_order, x10_cancel_order"
        )

    return server
