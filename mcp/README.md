# Extended Exchange MCP Server

[![MCP](https://img.shields.io/badge/MCP-Compatible-blue)](https://modelcontextprotocol.io)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Extended](https://img.shields.io/badge/Extended-Starknet-blueviolet)](https://extended.exchange)

Model Context Protocol (MCP) server for [Extended Exchange](https://extended.exchange) - a hybrid perpetuals trading platform on Starknet. Enables AI assistants like Claude Desktop to interact with Extended's trading API.

## Overview

This MCP server provides:
- **Public Market Data**: Markets, statistics, orderbooks, candles
- **Account Management**: List accounts, activate accounts, view account details
- **Portfolio Monitoring**: Balances, positions, open orders
- **Trading Operations**: Place and cancel limit orders

Built with [FastMCP](https://github.com/modelcontextprotocol/python-sdk) and the [Extended Python SDK](https://github.com/Akashneelesh/extended-mcp).

## Prerequisites

- **Python 3.10 or higher**
- **[uv](https://github.com/astral-sh/uv)** (recommended) or pip
- **Extended Exchange account** (optional, for trading features)
  - [Testnet](https://starknet.sepolia.extended.exchange/perp)
  - [Mainnet](https://app.extended.exchange/perp)

## Installation

### Important: This MCP server is part of the Extended Python SDK

This `x10/mcp` directory contains the MCP server implementation, but it **requires the complete Extended Python SDK** to run. The server imports from `x10.perpetual`, `x10.utils`, and other SDK modules.

### Step 1: Install the Extended Python SDK

Install the complete SDK package from PyPI with the MCP extra:

```bash
# Using pip (installs SDK + MCP dependencies)
pip install "x10-python-trading-starknet[mcp]"

# Or using uv (recommended)
uv pip install "x10-python-trading-starknet[mcp]"
```

This single command installs:
- ✅ The complete Extended Python SDK (`x10` package)
- ✅ All MCP dependencies (`mcp[cli]>=1.10.1`)
- ✅ The `x10-mcp` command-line tool

### Step 2: Verify Installation

Test that the MCP server can start:

```bash
# Using the installed command
x10-mcp --help

# Or via uv
uv run --extra mcp x10-mcp --help
```

You should see the command help output with all available options.

### Alternative: Install from Source (Development)

If you want to develop or modify the MCP server:

```bash
# Clone the repository
git clone https://github.com/Akashneelesh/extended-mcp.git
cd extended-mcp

# Install in development mode with MCP extra
pip install -e ".[mcp]"

# Or using uv
uv sync --extra mcp
```

This installs the SDK from the local repository, allowing you to make changes to both the SDK and MCP server.

## Configuration

### For Public Data Only (No Authentication)

You can use the MCP server for public market data without any credentials:

```bash
x10-mcp --environment testnet
```

This gives you access to:
- `x10_list_markets` - Get all available markets
- `x10_market_statistics` - Get market statistics
- `x10_orderbook` - Get order book snapshots
- `x10_candles` - Get historical candle data

### For Trading Features (Authentication Required)

Choose **one** of these two authentication methods:

#### Method 1: Direct Stark Credentials (Recommended)

Use credentials from the [API Management page](https://starknet.sepolia.extended.exchange/api-management):

**Set environment variables:**
```bash
export X10_MCP_STARK_VAULT="12345"
export X10_MCP_STARK_PRIVATE_KEY="0xstarkprivate..."
export X10_MCP_STARK_PUBLIC_KEY="0xstarkpublic..."
export X10_MCP_API_KEY="x10_apikey_..."
```

**Or use command-line flags:**
```bash
x10-mcp --environment testnet \
  --stark-vault 12345 \
  --stark-private-key 0xstarkprivate... \
  --stark-public-key 0xstarkpublic... \
  --api-key x10_apikey_...
```

#### Method 2: L1 Private Key (Auto-Derive)

The server can automatically derive Stark keys from your Ethereum private key:

```bash
export X10_MCP_L1_PRIVATE_KEY="0xdeadbeef..."
x10-mcp --environment testnet
```

Or:
```bash
x10-mcp --environment testnet --l1-private-key 0xdeadbeef...
```

See [AUTHENTICATION.md](./AUTHENTICATION.md) for detailed authentication information.

## Claude Desktop Integration

### Step 1: Locate Claude Desktop Config

- **macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
- **Windows**: `%APPDATA%/Claude/claude_desktop_config.json`
- **Linux**: `~/.config/Claude/claude_desktop_config.json`

### Step 2: Add MCP Server Configuration

#### For Public Data Only:
```json
{
  "mcpServers": {
    "x10": {
      "command": "uv",
      "args": ["run", "--extra", "mcp", "x10-mcp", "--environment", "testnet"],
      "env": {}
    }
  }
}
```

#### With Direct Stark Credentials:
```json
{
  "mcpServers": {
    "x10": {
      "command": "uv",
      "args": ["run", "--extra", "mcp", "x10-mcp", "--environment", "testnet"],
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

#### With L1 Private Key:
```json
{
  "mcpServers": {
    "x10": {
      "command": "uv",
      "args": ["run", "--extra", "mcp", "x10-mcp", "--environment", "testnet"],
      "env": {
        "X10_MCP_L1_PRIVATE_KEY": "0xdeadbeef..."
      }
    }
  }
}
```

### Step 3: Restart Claude Desktop

Quit and reopen Claude Desktop completely for the changes to take effect.

## Available Tools

### Public Market Data (No Authentication Required)

| Tool | Description |
|------|-------------|
| `x10_list_markets` | List all available markets |
| `x10_market_statistics` | Get statistics for a specific market |
| `x10_orderbook` | Fetch order book snapshot |
| `x10_candles` | Get historical candle data |

### Account Management (Authentication Required)

| Tool | Description |
|------|-------------|
| `x10_accounts` | List all trading accounts |
| `x10_use_account` | Activate a specific account |
| `x10_active_account` | Show currently active account |
| `x10_account_overview` | Get detailed account information |

### Portfolio (Authentication Required)

| Tool | Description |
|------|-------------|
| `x10_balance` | Check account balance |
| `x10_positions` | View open positions |
| `x10_open_orders` | List open orders |

### Trading (Authentication Required)

| Tool | Description |
|------|-------------|
| `x10_place_order` | Place a limit order |
| `x10_cancel_order` | Cancel an existing order |

### Prompts

| Prompt | Description |
|--------|-------------|
| `x10_help` | Guide on using the X10 MCP integration |

## Environment Variables Reference

| Variable | Description | Required |
|----------|-------------|----------|
| `X10_MCP_ENVIRONMENT` | `testnet` or `mainnet` | No (default: testnet) |
| `X10_MCP_STARK_VAULT` | Vault number from API management | For Method 1 |
| `X10_MCP_STARK_PRIVATE_KEY` | Stark private key (hex) | For Method 1 |
| `X10_MCP_STARK_PUBLIC_KEY` | Stark public key (hex) | For Method 1 |
| `X10_MCP_API_KEY` | API key from Extended | For Method 1 |
| `X10_MCP_L1_PRIVATE_KEY` | Ethereum private key (hex) | For Method 2 |
| `X10_MCP_ACCOUNT_ID` | Specific account ID to activate | No |
| `X10_MCP_ACCOUNT_INDEX` | Account index to activate | No |
| `X10_MCP_FORCE_NEW_API_KEY` | Force new API key creation | No |
| `X10_MCP_LOG_LEVEL` | Logging level (DEBUG, INFO, etc.) | No (default: INFO) |

## Usage Examples

### In Claude Desktop

Once configured, you can interact with Extended Exchange through natural language:

**Market Data:**
- "Show me all available markets on Extended Exchange testnet"
- "What's the current BTC-USD price and orderbook?"
- "Get me 1-hour candles for ETH-USD"

**Account Management:**
- "List my Extended Exchange accounts"
- "Activate my first trading account"
- "What's my current account balance?"

**Trading:**
- "Show my open positions"
- "Place a limit buy order for 0.1 BTC at $95,000"
- "Cancel all my open orders"

### Command Line Testing

Test individual components:

```bash
# List all markets (public, no auth)
echo '{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2024-11-05","capabilities":{},"clientInfo":{"name":"test","version":"1.0"}}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/call","params":{"name":"x10_list_markets","arguments":{}}}' | x10-mcp --environment testnet
```

## Getting API Credentials

### For Testnet:
1. Visit [Extended Testnet](https://starknet.sepolia.extended.exchange/perp)
2. Connect your wallet
3. Create an account
4. Claim $1,000 test USDC (Account section, bottom right)
5. Go to [API Management](https://starknet.sepolia.extended.exchange/api-management)
6. Copy your credentials:
   - Vault number
   - Stark Private Key
   - Stark Public Key
   - API Key

### For Mainnet:
1. Visit [Extended Mainnet](https://app.extended.exchange/perp)
2. Follow the same steps
3. Get credentials from [API Management](https://app.extended.exchange/api-management)

## Troubleshooting

### "Unauthorized response"
- **Solution**: Verify your API key and Stark keys match your account
- Check you're using the correct environment (testnet vs mainnet)
- Ensure credentials are from the [API Management page](https://starknet.sepolia.extended.exchange/api-management)

### "Server disconnected" or "Failed to activate account"
- **Solution**: The server will still start for public endpoints
- Use `x10_accounts` tool to list accounts
- Use `x10_use_account` tool to manually activate an account

### "Module not found: mcp"
- **Solution**: Install the MCP extra:
  ```bash
  pip install "x10-python-trading-starknet[mcp]"
  ```

### "Command not found: x10-mcp"
- **Solution**: Ensure the package is installed and in your PATH
- Or use: `uv run --extra mcp x10-mcp`

### Claude Desktop not showing tools
- Verify the config file syntax is valid JSON
- Check Claude Desktop logs:
  - macOS: `~/Library/Logs/Claude/mcp-server-x10.log`
- Restart Claude Desktop completely (quit and reopen)

## Architecture

```
┌─────────────────┐
│ Claude Desktop  │
│   (MCP Client)  │
└────────┬────────┘
         │ MCP Protocol (stdio)
         │
┌────────▼────────┐
│  x10-mcp Server │
│   (FastMCP)     │
└────────┬────────┘
         │
┌────────▼────────┐
│ Extended Python │
│      SDK        │
└────────┬────────┘
         │ HTTPS/WSS
         │
┌────────▼────────┐
│ Extended API    │
│   (Starknet)    │
└─────────────────┘
```

## Security Best Practices

- ⚠️ **Never commit private keys** to version control
- 🔐 Use environment variables for credentials
- 🔄 Rotate API keys regularly
- 🧪 Test on testnet before mainnet
- 💰 Start with small amounts on mainnet
- 🔒 Keep your `claude_desktop_config.json` secure

## Development

### Running from Source

To develop or modify the MCP server, you need the complete Extended SDK repository:

```bash
# Clone the repository
git clone https://github.com/Akashneelesh/extended-mcp.git
cd extended-mcp

# Install in development mode with MCP dependencies
pip install -e ".[mcp]"
# Or using uv
uv sync --extra mcp

# Run the server
x10-mcp --environment testnet
# Or via uv
uv run --extra mcp x10-mcp --environment testnet
```

**Note**: You cannot run the MCP server by cloning only the `x10/mcp` directory. You need the entire repository because the server depends on other SDK modules (`x10.perpetual`, `x10.utils`, etc.).

### Project Structure

```
x10/mcp/
├── README.md              # This file
├── AUTHENTICATION.md      # Authentication guide
├── __init__.py           # Package init
├── cli.py                # CLI entry point
├── server.py             # FastMCP server implementation
└── state.py              # State management and API calls
```

## Links

- **Extended Exchange**: https://extended.exchange
- **Extended API Docs**: https://api.docs.extended.exchange
- **Testnet**: https://starknet.sepolia.extended.exchange/perp
- **Mainnet**: https://app.extended.exchange/perp
- **MCP Documentation**: https://modelcontextprotocol.io
- **FastMCP**: https://github.com/modelcontextprotocol/python-sdk
- **Extended Python SDK**: https://github.com/Akashneelesh/extended-mcp

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## License

See the main repository LICENSE file.

## Support

- **Discord**: [Extended Exchange Discord](https://discord.com/channels/1193905940076953660/1214882006475997244)
- **GitHub Issues**: https://github.com/Akashneelesh/extended-mcp/issues
- **Documentation**: https://api.docs.extended.exchange

---

Built with ❤️ for the Extended Exchange community
