"""Runtime helpers for the X10 MCP server."""

from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass
from decimal import Decimal
from typing import Any, Dict, Iterable, MutableMapping, Optional, Tuple, get_args
from uuid import uuid4

from x10.perpetual.accounts import AccountModel, StarkPerpetualAccount
from x10.perpetual.configuration import MAINNET_CONFIG, TESTNET_CONFIG, EndpointConfig
from x10.perpetual.trading_client.trading_client import PerpetualTradingClient
from x10.perpetual.user_client.user_client import OnBoardedAccount, UserClient
from x10.utils.http import ResponseStatus


def _coerce_literal(value: str, literal, *, label: str) -> str:
    """Validate and normalize literal-based parameters."""

    options = {option.lower(): option for option in get_args(literal)}
    key = value.lower()
    if key not in options:
        valid = ", ".join(options.values())
        raise ValueError(f"Invalid {label} '{value}'. Expected one of: {valid}")
    return options[key]


JsonSerializable = Dict[str, Any]


@dataclass(frozen=True)
class MCPEnvironment:
    """Describes an environment exposed through the MCP server."""

    name: str
    label: str
    description: str
    config: EndpointConfig


@dataclass
class ManagedAccount:
    """Represents an account activated for authenticated trading."""

    account: AccountModel
    api_key: str
    stark_account: StarkPerpetualAccount
    public_key_hex: str

    def to_payload(self, *, active: bool) -> Dict[str, Any]:
        api_keys = self.account.api_keys or []
        return {
            "id": self.account.id,
            "description": self.account.description,
            "accountIndex": self.account.account_index,
            "vaultId": self.account.l2_vault,
            "status": self.account.status,
            "publicKey": self.public_key_hex,
            "apiKeyCount": len(api_keys),
            "hasApiKey": bool(api_keys or self.api_key),
            "isActive": active,
        }


class X10MCPState:
    """State container shared across MCP tool handlers."""

    def __init__(
        self,
        *,
        default_environment: str = "testnet",
        stark_account: StarkPerpetualAccount | None = None,
        l1_private_key: str | None = None,
    ) -> None:
        self._environments: Dict[str, MCPEnvironment] = {
            "testnet": MCPEnvironment(
                name="testnet",
                label="Starknet Sepolia Testnet",
                description="Public test environment for Extended Exchange perpetuals.",
                config=TESTNET_CONFIG,
            ),
            "mainnet": MCPEnvironment(
                name="mainnet",
                label="Starknet Mainnet",
                description="Production environment for Extended Exchange perpetuals.",
                config=MAINNET_CONFIG,
            ),
        }
        if default_environment not in self._environments:
            raise ValueError(f"Unknown environment '{default_environment}'")
        self._default_environment = default_environment
        self._static_stark_account = stark_account
        self._l1_private_key = l1_private_key
        self._managed_accounts: Dict[str, ManagedAccount] = {}
        self._clients: MutableMapping[str, PerpetualTradingClient] = {}
        self._client_credentials: Dict[str, Optional[str]] = {}
        self._user_clients: Dict[str, UserClient] = {}
        self._lock = asyncio.Lock()

    @property
    def default_environment(self) -> MCPEnvironment:
        return self._environments[self._default_environment]

    def list_environments(self) -> Iterable[MCPEnvironment]:
        return self._environments.values()

    def resolve_environment(self, name: Optional[str]) -> MCPEnvironment:
        if name is None:
            return self.default_environment
        try:
            return self._environments[name]
        except KeyError as exc:  # pragma: no cover - defensive
            raise ValueError(f"Unknown environment '{name}'") from exc

    async def close(self) -> None:
        async with self._lock:
            clients = list(self._clients.values())
            self._clients.clear()
            self._client_credentials.clear()
            user_clients = list(self._user_clients.values())
            self._user_clients.clear()
        for client in clients:
            await client.close()
        for user_client in user_clients:
            await user_client.close_session()

    async def _get_user_client(self, environment: MCPEnvironment) -> UserClient:
        if not self._l1_private_key:
            raise RuntimeError(
                "Account management tools require an L1 private key."
            )
        async with self._lock:
            client = self._user_clients.get(environment.name)
            if client is None:
                key = self._l1_private_key
                client = UserClient(environment.config, l1_private_key=lambda: key)
                self._user_clients[environment.name] = client
        return client

    def _active_credentials(self, environment_name: str) -> Tuple[Optional[StarkPerpetualAccount], Optional[str]]:
        managed = self._managed_accounts.get(environment_name)
        if managed is not None:
            return managed.stark_account, f"managed:{managed.account.id}"
        if self._static_stark_account is not None:
            return self._static_stark_account, "static"
        return None, "unauthenticated"

    async def _get_client(self, environment: MCPEnvironment) -> PerpetualTradingClient:
        stark_account, credential_key = self._active_credentials(environment.name)
        async with self._lock:
            current = self._clients.get(environment.name)
            current_key = self._client_credentials.get(environment.name)
            if current is None or current_key != credential_key:
                if current is not None:
                    del self._clients[environment.name]
                client = PerpetualTradingClient(environment.config, stark_account=stark_account)
                self._clients[environment.name] = client
                self._client_credentials[environment.name] = credential_key
                old_client = current if current is not None else None
            else:
                client = current
                old_client = None
        if old_client is not None:
            await old_client.close()
        return client

    def _require_credentials(self, environment: MCPEnvironment) -> None:
        stark_account, _ = self._active_credentials(environment.name)
        if stark_account is None:
            raise RuntimeError(
                "Authenticated operations require an active Stark account. "
                "Use the x10.use_account tool first or provide credentials at startup."
            )

    async def list_markets(
        self, environment_name: Optional[str] = None
    ) -> JsonSerializable:
        environment = self.resolve_environment(environment_name)
        client = await self._get_client(environment)
        response = await client.markets_info.get_markets()
        markets = [market.model_dump(mode="json") for market in response.data or []]
        return {
            "environment": environment.name,
            "markets": markets,
        }

    async def get_market_statistics(
        self, market: str, environment_name: Optional[str] = None
    ) -> JsonSerializable:
        environment = self.resolve_environment(environment_name)
        client = await self._get_client(environment)
        response = await client.markets_info.get_market_statistics(market_name=market)
        return {
            "environment": environment.name,
            "market": market,
            "statistics": response.data.model_dump(mode="json")
            if response.data
            else None,
        }

    async def get_orderbook(
        self, market: str, environment_name: Optional[str] = None
    ) -> JsonSerializable:
        environment = self.resolve_environment(environment_name)
        client = await self._get_client(environment)
        response = await client.markets_info.get_orderbook_snapshot(market_name=market)
        payload = response.data.model_dump(mode="json") if response.data else None
        return {
            "environment": environment.name,
            "market": market,
            "orderbook": payload,
        }

    async def get_candles(
        self,
        *,
        market: str,
        candle_type: str,
        interval: str,
        limit: Optional[int] = None,
        environment_name: Optional[str] = None,
    ) -> JsonSerializable:
        from x10.perpetual.candles import CandleInterval, CandleType

        environment = self.resolve_environment(environment_name)
        client = await self._get_client(environment)
        normalized_type = _coerce_literal(candle_type, CandleType, label="candle_type")
        normalized_interval = _coerce_literal(
            interval, CandleInterval, label="interval"
        )
        response = await client.markets_info.get_candles_history(
            market_name=market,
            candle_type=normalized_type,
            interval=normalized_interval,
            limit=limit,
        )
        candles = [item.model_dump(mode="json") for item in response.data or []]
        return {
            "environment": environment.name,
            "market": market,
            "candles": candles,
        }

    async def list_accounts(self, environment_name: Optional[str] = None) -> JsonSerializable:
        environment = self.resolve_environment(environment_name)
        user_client = await self._get_user_client(environment)
        onboarded_accounts = await user_client.get_accounts()
        active = self._managed_accounts.get(environment.name)

        accounts_payload = [
            self._serialize_onboarded_account(onboarded, active)
            for onboarded in onboarded_accounts
        ]
        return {
            "environment": environment.name,
            "accounts": accounts_payload,
        }

    def _serialize_onboarded_account(
        self, onboarded: OnBoardedAccount, active: Optional[ManagedAccount]
    ) -> Dict[str, Any]:
        account = onboarded.account
        api_keys = account.api_keys or []
        return {
            "id": account.id,
            "description": account.description,
            "accountIndex": account.account_index,
            "vaultId": account.l2_vault,
            "status": account.status,
            "publicKey": onboarded.l2_key_pair.public_hex,
            "apiKeyCount": len(api_keys),
            "hasApiKey": bool(api_keys),
            "isActive": active is not None and active.account.id == account.id,
        }

    async def activate_account(
        self,
        *,
        environment_name: Optional[str] = None,
        account_id: Optional[int] = None,
        account_index: Optional[int] = None,
        force_new_api_key: bool = False,
    ) -> JsonSerializable:
        if account_id is not None and account_index is not None:
            raise ValueError("Provide either account_id or account_index, not both")
        environment = self.resolve_environment(environment_name)
        user_client = await self._get_user_client(environment)
        onboarded_accounts = await user_client.get_accounts()
        if not onboarded_accounts:
            raise RuntimeError("No accounts available for the provided private key")

        selected: Optional[OnBoardedAccount] = None
        if account_id is not None:
            selected = next(
                (acc for acc in onboarded_accounts if acc.account.id == account_id),
                None,
            )
        elif account_index is not None:
            selected = next(
                (
                    acc
                    for acc in onboarded_accounts
                    if acc.account.account_index == account_index
                ),
                None,
            )
        else:
            selected = onboarded_accounts[0]

        if selected is None:
            raise ValueError("Requested account not found for the provided credentials")

        api_key = None
        if not force_new_api_key:
            api_keys = selected.account.api_keys or []
            if api_keys:
                api_key = api_keys[0]

        if api_key is None:
            description = f"mcp-{uuid4()}"
            api_key = await user_client.create_account_api_key(
                account=selected.account,
                description=f"MCP session key {description}",
            )
            keys = selected.account.api_keys or []
            keys.insert(0, api_key)
            selected.account.api_keys = keys

        stark_account = StarkPerpetualAccount(
            vault=selected.account.l2_vault,
            private_key=selected.l2_key_pair.private_hex,
            public_key=selected.l2_key_pair.public_hex,
            api_key=api_key,
        )
        managed_account = ManagedAccount(
            account=selected.account,
            api_key=api_key,
            stark_account=stark_account,
            public_key_hex=selected.l2_key_pair.public_hex,
        )

        async with self._lock:
            self._managed_accounts[environment.name] = managed_account
            old_client = self._clients.pop(environment.name, None)
            self._client_credentials.pop(environment.name, None)
        if old_client is not None:
            await old_client.close()

        return {
            "environment": environment.name,
            "account": managed_account.to_payload(active=True),
        }

    async def describe_active_account(
        self, environment_name: Optional[str] = None
    ) -> JsonSerializable:
        environment = self.resolve_environment(environment_name)
        managed = self._managed_accounts.get(environment.name)
        if managed is not None:
            return {
                "environment": environment.name,
                "account": managed.to_payload(active=True),
                "source": "managed",
            }
        if self._static_stark_account is not None:
            return {
                "environment": environment.name,
                "account": {
                    "description": "Static Stark credentials provided at startup.",
                },
                "source": "static",
            }
        return {
            "environment": environment.name,
            "account": None,
            "source": "unauthenticated",
        }

    async def get_account_overview(
        self, environment_name: Optional[str] = None
    ) -> JsonSerializable:
        environment = self.resolve_environment(environment_name)
        self._require_credentials(environment)
        client = await self._get_client(environment)
        response = await client.account.get_account()
        account = response.data.model_dump(mode="json") if response.data else None
        if account and "apiKeys" in account:
            # Avoid leaking raw API keys
            api_keys = account["apiKeys"] or []
            account["apiKeys"] = {"count": len(api_keys)}
        return {
            "environment": environment.name,
            "account": account,
        }

    async def get_balance(
        self, environment_name: Optional[str] = None
    ) -> JsonSerializable:
        environment = self.resolve_environment(environment_name)
        self._require_credentials(environment)
        client = await self._get_client(environment)
        response = await client.account.get_balance()
        return {
            "environment": environment.name,
            "balance": response.data.model_dump(mode="json") if response.data else None,
        }

    async def get_positions(
        self, environment_name: Optional[str] = None
    ) -> JsonSerializable:
        environment = self.resolve_environment(environment_name)
        self._require_credentials(environment)
        client = await self._get_client(environment)
        response = await client.account.get_positions()
        positions = [item.model_dump(mode="json") for item in response.data or []]
        return {
            "environment": environment.name,
            "positions": positions,
        }

    async def get_open_orders(
        self,
        *,
        environment_name: Optional[str] = None,
        market: Optional[str] = None,
    ) -> JsonSerializable:
        environment = self.resolve_environment(environment_name)
        self._require_credentials(environment)
        client = await self._get_client(environment)
        markets = [market] if market else None
        response = await client.account.get_open_orders(market_names=markets)
        orders = [item.model_dump(mode="json") for item in response.data or []]
        return {
            "environment": environment.name,
            "orders": orders,
        }

    async def cancel_order(
        self,
        *,
        environment_name: Optional[str] = None,
        order_id: Optional[int] = None,
        external_id: Optional[str] = None,
    ) -> JsonSerializable:
        if order_id is None and external_id is None:
            raise ValueError("Provide either order_id or external_id")
        environment = self.resolve_environment(environment_name)
        self._require_credentials(environment)
        client = await self._get_client(environment)
        if order_id is not None:
            response = await client.orders.cancel_order(order_id)
        else:
            response = await client.orders.cancel_order_by_external_id(external_id)  # type: ignore[arg-type]
        status = response.status.value if response else ResponseStatus.ERROR.value
        payload: Dict[str, Any] = {
            "environment": environment.name,
            "status": status,
        }
        if order_id is not None:
            payload["orderId"] = order_id
        if external_id is not None:
            payload["externalId"] = external_id
        if response and response.error:
            payload["error"] = response.error.model_dump(mode="json")
        return payload

    async def place_order(
        self,
        *,
        market: str,
        amount: Decimal,
        price: Decimal,
        side: str,
        environment_name: Optional[str] = None,
        post_only: bool = False,
        reduce_only: bool = False,
    ) -> JsonSerializable:
        self_trade_side = side.upper()
        from x10.perpetual.orders import OrderSide

        environment = self.resolve_environment(environment_name)
        self._require_credentials(environment)
        client = await self._get_client(environment)
        response = await client.place_order(
            market_name=market,
            amount_of_synthetic=amount,
            price=price,
            side=OrderSide[self_trade_side],
            post_only=post_only,
            reduce_only=reduce_only,
        )
        payload: Dict[str, Any] = {
            "environment": environment.name,
            "order": response.data.model_dump(mode="json") if response.data else None,
        }
        if response.error:
            payload["error"] = response.error.model_dump(mode="json")
        return payload

    @staticmethod
    def to_json(data: JsonSerializable) -> str:
        return json.dumps(data, indent=2, sort_keys=True)
