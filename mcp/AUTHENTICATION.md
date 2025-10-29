# X10 MCP Authentication Guide

The X10 MCP server supports **two authentication methods** for trading features.

## Public Access (No Authentication)

For public market data, no authentication is needed:
- `x10_list_markets` - Get all available markets
- `x10_market_statistics` - Get market statistics
- `x10_orderbook` - Get order book snapshots
- `x10_candles` - Get historical candle data

## Authenticated Trading (Choose ONE method)

### Method 1: Direct Stark Credentials (Recommended for existing users)

If you already have an Extended Exchange account and API keys from the [API Management page](https://starknet.sepolia.extended.exchange/api-management), use this method.

**Claude Desktop Config:**
```json
{
  "mcpServers": {
    "x10": {
      "command": "/path/to/uv",
      "args": ["--directory", "/path/to/python_sdk", "run", "--extra", "mcp", "x10-mcp", "--environment", "testnet"],
      "env": {
        "X10_MCP_STARK_VAULT": "12345",
        "X10_MCP_STARK_PRIVATE_KEY": "0xstarkprivate...",
        "X10_MCP_STARK_PUBLIC_KEY": "0xstarkpublic...",
        "X10_MCP_API_KEY": "x10_apikey_..."
      }
    }
  }
}
```

**Where to get these values:**
1. Go to [Extended Testnet](https://starknet.sepolia.extended.exchange/perp)
2. Connect your wallet
3. Navigate to API Management (bottom right)
4. Copy all 4 values:
   - **Vault** → `X10_MCP_STARK_VAULT`
   - **Stark Private Key** → `X10_MCP_STARK_PRIVATE_KEY`
   - **Stark Public Key** → `X10_MCP_STARK_PUBLIC_KEY`
   - **API Key** → `X10_MCP_API_KEY`

**Pros:**
- ✅ Uses your existing account and API keys
- ✅ More stable (doesn't create new API keys)
- ✅ Recommended for production use

### Method 2: L1 Private Key (Auto-derive)

If you have an Ethereum private key, the server can automatically derive Stark keys and create API keys.

**Claude Desktop Config:**
```json
{
  "mcpServers": {
    "x10": {
      "command": "/path/to/uv",
      "args": ["--directory", "/path/to/python_sdk", "run", "--extra", "mcp", "x10-mcp", "--environment", "testnet"],
      "env": {
        "X10_MCP_L1_PRIVATE_KEY": "0xdeadbeef..."
      }
    }
  }
}
```

**Requirements:**
- Your Ethereum wallet must have an Extended Exchange account
- Server will automatically derive Stark keys
- Will create new API keys as needed

**Pros:**
- ✅ Simpler configuration (only one key)
- ✅ Good for testing and development

**Cons:**
- ⚠️ Creates new API keys each session (if not reusing existing)
- ⚠️ Requires L1 private key exposure

## Available Authenticated Tools

Once authenticated, you can use:
- `x10_accounts` - List your trading accounts
- `x10_use_account` - Activate a specific account
- `x10_active_account` - Show currently active account
- `x10_account_overview` - Get account details
- `x10_balance` - Check your balance
- `x10_positions` - View open positions
- `x10_open_orders` - List open orders
- `x10_place_order` - Place a limit order
- `x10_cancel_order` - Cancel an order

## Environment Variables Reference

| Variable | Description | Required For |
|----------|-------------|--------------|
| `X10_MCP_ENVIRONMENT` | `testnet` or `mainnet` | All |
| `X10_MCP_STARK_VAULT` | Vault number from API management | Method 1 |
| `X10_MCP_STARK_PRIVATE_KEY` | Stark private key (hex) | Method 1 |
| `X10_MCP_STARK_PUBLIC_KEY` | Stark public key (hex) | Method 1 |
| `X10_MCP_API_KEY` | API key from Extended | Method 1 |
| `X10_MCP_L1_PRIVATE_KEY` | Ethereum private key (hex) | Method 2 |
| `X10_MCP_ACCOUNT_ID` | Specific account ID to activate | Optional |
| `X10_MCP_ACCOUNT_INDEX` | Account index to activate | Optional |
| `X10_MCP_FORCE_NEW_API_KEY` | Force new API key creation | Optional |
| `X10_MCP_LOG_LEVEL` | Logging level (DEBUG, INFO, etc.) | Optional |

## Troubleshooting

### "Unauthorized response"
- **Method 1**: Verify your API key and Stark keys match your account
- **Method 2**: Ensure your L1 private key has an Extended Exchange account

### "Account not found"
- Create an account at [Extended Testnet](https://starknet.sepolia.extended.exchange/perp)
- Connect the wallet matching your private key
- Claim $1,000 test USDC from the Account section

### "Failed to activate account during startup"
- The server will still start and work for public endpoints
- Use `x10_accounts` tool to list accounts
- Use `x10_use_account` tool to manually activate an account

