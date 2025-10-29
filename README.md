# Extended Exchange MCP Server

[![MCP](https://img.shields.io/badge/MCP-Compatible-blue)](https://modelcontextprotocol.io)
[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![Extended](https://img.shields.io/badge/Extended-Starknet-blueviolet)](https://extended.exchange)

Model Context Protocol (MCP) server implementation for [Extended Exchange](https://extended.exchange) - enabling AI assistants like Claude Desktop to interact with Extended's perpetual trading platform on Starknet.

## What is this?

This repository contains the **MCP server implementation** for Extended Exchange. It enables Claude Desktop and other MCP-compatible AI assistants to:

- 📊 Access real-time market data (prices, orderbooks, candles)
- 💼 Manage trading accounts and portfolios
- 📈 View positions, balances, and open orders
- 🔄 Place and cancel limit orders
- 🌐 Work with both testnet and mainnet environments

## Quick Start

### Prerequisites

- Python 3.10 or higher
- [uv](https://github.com/astral-sh/uv) (recommended) or pip

### Installation

**Step 1: Install the Extended Python SDK**

The MCP server requires the Extended Python SDK to function:

```bash
pip install "x10-python-trading-starknet[mcp]"
```

This installs:
- The complete Extended Python SDK
- All MCP dependencies
- The `x10-mcp` command-line tool

**Step 2: Verify Installation**

```bash
x10-mcp --help
```

**Step 3: Configure for Claude Desktop**

Add to your `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "x10": {
      "command": "x10-mcp",
      "args": ["--environment", "testnet"],
      "env": {}
    }
  }
}
```

**Step 4: Restart Claude Desktop**

See the [detailed documentation](./mcp/README.md) for authentication setup, all available tools, and advanced configuration.

## Features

### Public Market Data (No Auth Required)
- List all available markets
- Get market statistics and 24h data
- Fetch real-time orderbooks
- Historical candle/OHLCV data

### Account Management (Auth Required)
- List and activate trading accounts
- View account details and overview
- Automatic Stark key derivation from L1 private key

### Portfolio Monitoring (Auth Required)
- Real-time account balance
- Open positions with PnL
- Active orders tracking

### Trading Operations (Auth Required)
- Place limit orders (buy/sell)
- Cancel orders by ID or external ID
- Post-only and reduce-only order support

## Documentation

- **[Complete Setup Guide](./mcp/README.md)** - Full installation and configuration
- **[Authentication Guide](./mcp/AUTHENTICATION.md)** - Two methods: Direct Stark credentials or L1 key
- **[Extended API Docs](https://api.docs.extended.exchange)** - Official Extended Exchange API documentation

## Architecture

```
┌─────────────────┐
│ Claude Desktop  │
│   (MCP Client)  │
└────────┬────────┘
         │ MCP Protocol (stdio)
         │
┌────────▼────────┐
│  x10-mcp Server │  ← This Repository
│   (FastMCP)     │
└────────┬────────┘
         │
┌────────▼────────┐
│ Extended Python │  ← Installed from PyPI
│      SDK        │
└────────┬────────┘
         │ HTTPS/WSS
         │
┌────────▼────────┐
│ Extended API    │
│   (Starknet)    │
└─────────────────┘
```

## Repository Structure

```
extended-mcp/
├── README.md                    # This file
├── mcp/
│   ├── README.md               # Detailed documentation
│   ├── AUTHENTICATION.md       # Auth setup guide
│   ├── __init__.py            # Package initialization
│   ├── cli.py                 # Command-line interface
│   ├── server.py              # FastMCP server implementation
│   └── state.py               # State management & API calls
```

## Example Usage in Claude Desktop

Once configured, you can interact with Extended Exchange through natural language:

**Market Data:**
- "Show me all available markets on Extended testnet"
- "What's the current BTC-USD price and orderbook depth?"
- "Get me 1-hour candles for ETH-USD over the last 24 hours"

**Account & Portfolio:**
- "List my Extended Exchange accounts"
- "What's my current balance and open positions?"
- "Show me all my open orders"

**Trading:**
- "Place a limit buy order for 0.1 BTC at $95,000"
- "Cancel all my open orders for ETH-USD"

## Getting Started

### For Testnet:
1. Visit [Extended Testnet](https://starknet.sepolia.extended.exchange/perp)
2. Connect your wallet and create an account
3. Claim $1,000 test USDC (free!)
4. Get your API credentials from [API Management](https://starknet.sepolia.extended.exchange/api-management)
5. Configure Claude Desktop with your credentials

### For Mainnet:
1. Visit [Extended Mainnet](https://app.extended.exchange/perp)
2. Get credentials from [API Management](https://app.extended.exchange/api-management)
3. Configure Claude Desktop with mainnet credentials

See the [complete guide](./mcp/README.md) for detailed setup instructions.

## Environment Variables

| Variable | Description | Required |
|----------|-------------|----------|
| `X10_MCP_ENVIRONMENT` | `testnet` or `mainnet` | No (default: testnet) |
| `X10_MCP_STARK_VAULT` | Vault number | For trading |
| `X10_MCP_STARK_PRIVATE_KEY` | Stark private key | For trading |
| `X10_MCP_STARK_PUBLIC_KEY` | Stark public key | For trading |
| `X10_MCP_API_KEY` | Extended API key | For trading |
| `X10_MCP_L1_PRIVATE_KEY` | Ethereum private key (alternative auth) | For trading |

## Security Best Practices

- ⚠️ **Never commit private keys** to version control
- 🔐 Use environment variables for credentials  
- 🔄 Rotate API keys regularly
- 🧪 Test on testnet before mainnet
- 💰 Start with small amounts on mainnet

## Contributing

Contributions are welcome! Please feel free to submit issues or pull requests.

## Links

- **Extended Exchange**: https://extended.exchange
- **API Documentation**: https://api.docs.extended.exchange
- **Testnet**: https://starknet.sepolia.extended.exchange/perp
- **Mainnet**: https://app.extended.exchange/perp
- **Discord**: [Extended Community](https://discord.gg/extended)
- **MCP Specification**: https://modelcontextprotocol.io

## License

MIT License - see LICENSE file for details

## Support

- **GitHub Issues**: https://github.com/Akashneelesh/extended-mcp/issues
- **Discord**: [Extended Exchange Discord](https://discord.gg/extended)
- **Documentation**: https://api.docs.extended.exchange

---

Built with ❤️ for the Extended Exchange community

