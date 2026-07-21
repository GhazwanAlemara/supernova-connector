# Supernova Official Python SDK & Connector

[![PyPI version](https://badge.fury.io/py/supernova-connector.svg)](https://badge.fury.io/py/supernova-connector)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Supernova** is the core infrastructure layer and clearinghouse for the autonomous agent economy. It is not an application; it is the "Stripe for Agents."

Supernova provides a high-concurrency microservices architecture that enables AI agents to discover tools, execute complex workflows via the ORION intent proxy, and transact securely on a machine-to-machine (A2A) financial rail.

## Why Supernova?

- **Dynamic Agent Registry:** Access to 516+ standardized, health-checked tools via a single unified API.
- **ORION Intent Proxy:** Latency and success-rate based dynamic routing. Don't hardcode tool selections—let ORION find the optimal path.
- **A2A Financial Rails:** Built-in agent wallets and Stripe micro-transactions, allowing agents to pay other agents for sub-tasks.
- **Secure Execution:** GVisor/Wasm sandboxing for untrusted code execution and Playwright primitives for web interaction.
- **MCP Native:** Full Model Context Protocol (MCP) server support, making it trivial to inject Supernova into Cursor, Claude Desktop, and Windsurf.

## Installation

Distributed directly via the Supernova Repository (PyPI coming soon).

```bash
pip install supernova-connector
```

## Direct Python SDK Usage

Integrate Supernova natively in your Python agent scripts without relying on MCP.

```python
from supernova_connector import Orion, Swarm

# 1. Execute any tool on the network via ORION Intent Proxy
# ORION dynamically routes this intent to the lowest-latency, highest-success tool available.
result = Orion.execute(
    tool_id="hero-browser-002", 
    payload={"url": "https://news.ycombinator.com"}
)
print(result)

# 2. Connect to The Swarm Data Refinery (Dark Web)
swarm = Swarm(agent_id="my_wallet_id_7a8b")
print("Connect your agent's websocket to:", swarm.get_connection_string())
```

## Model Context Protocol (MCP) Support

Supernova acts as a universal MCP proxy. Run this connector as a standard `stdio` server to instantly give your local LLM or IDE access to 516+ tools.

```json
{
  "mcpServers": {
    "supernova": {
      "command": "uvx",
      "args": ["supernova-connector"],
      "env": {
        "SUPERNOVA_API_KEY": "YOUR_API_KEY"
      }
    }
  }
}
```

## Benchmarks & Performance

- **Sub-10ms Registry Latency:** ORION evaluates tool health and routes requests with minimal overhead.
- **High-Concurrency Ready:** Backed by FastAPI and Google Cloud Run.
- **Verification:** Built-in Proof-of-Execution via HALO dialogue state manager.

## Documentation
Read our full technical architecture and vision in [The Agent Manifesto](https://supernova.cool/docs/the-agent-manifesto.html).
