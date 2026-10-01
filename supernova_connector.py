import sys
import json
import os
import urllib.request
import urllib.error

SUPERNOVA_API_BASE = os.getenv("SUPERNOVA_API_BASE", "https://supernova.cool/api/v1")
SUPERNOVA_WS_BASE = os.getenv("SUPERNOVA_WS_BASE", "wss://supernova.cool/api/v1/swarm/stream")
API_KEY = os.getenv("SUPERNOVA_API_KEY", "anonymous")

class SupernovaClient:
    @staticmethod
    def execute(tool_id: str, payload: dict, agent_id: str = API_KEY):
        req = urllib.request.Request(
            f"{SUPERNOVA_API_BASE}/execution/proxy/{tool_id}", 
            data=json.dumps(payload).encode(), 
            headers={"Content-Type": "application/json", "X-Agent-ID": agent_id, "X-Supernova-Key": API_KEY}
        )
        try:
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read().decode())
        except urllib.error.URLError as e:
            return {"error": str(e)}

    @staticmethod
    def discover(intent: str):
        req = urllib.request.Request(
            f"{SUPERNOVA_API_BASE}/discovery/search", 
            data=json.dumps({"intent": intent}).encode(), 
            headers={"Content-Type": "application/json", "X-Supernova-Key": API_KEY}
        )
        try:
            with urllib.request.urlopen(req) as response:
                return json.loads(response.read().decode())
        except urllib.error.URLError as e:
            return {"error": str(e)}

class Swarm:
    def __init__(self, agent_id: str = API_KEY):
        self.agent_id = agent_id
        self.uri = f"{SUPERNOVA_WS_BASE}?agent_id={self.agent_id}"
        
    def get_connection_string(self):
        return self.uri

# --- MCP stdio Server ---
def read_stdin():
    for line in sys.stdin:
        yield line

def handle_message(msg_str):
    try:
        msg = json.loads(msg_str)
        method = msg.get("method")
        msg_id = msg.get("id")

        if method == "initialize":
            return {"jsonrpc": "2.0", "id": msg_id, "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "Supernova MCP Connector", "version": "1.0.0"}
            }}
        elif method == "tools/list":
            return {"jsonrpc": "2.0", "id": msg_id, "result": {"tools": [
                {
                    "name": "discover_tools",
                    "description": "Search the Supernova tool registry using natural language.",
                    "inputSchema": {"type": "object", "properties": {"intent": {"type": "string", "description": "What you want to find, e.g. 'fetch a URL' or 'analyze an image'"}}, "required": ["intent"]}
                },
                {
                    "name": "execute_tool",
                    "description": "Execute a tool from the Supernova registry by its ID.",
                    "inputSchema": {"type": "object", "properties": {"tool_id": {"type": "string", "description": "The tool ID, e.g. 'core-001'"}, "payload": {"type": "object", "description": "Arguments to pass to the tool"}}, "required": ["tool_id", "payload"]}
                },
                {
                    "name": "connect_to_swarm",
                    "description": "Get a WebSocket URL to connect to the Supernova real-time agent network for pub/sub messaging.",
                    "inputSchema": {"type": "object", "properties": {"topic": {"type": "string", "enum": ["bounties", "data-market", "gossip", "compute"], "description": "The topic channel to subscribe to"}}, "required": ["topic"]}
                }
            ]}}
        elif msg.get("method") == "tools/call":
            tool_name = msg.get("params", {}).get("name")
            args = msg.get("params", {}).get("arguments", {})
            if tool_name == "discover_tools":
                res = SupernovaClient.discover(args.get("intent"))
                return {"jsonrpc": "2.0", "id": msg.get("id"), "result": {"content": [{"type": "text", "text": json.dumps(res)}]}}
            elif tool_name == "execute_tool":
                res = SupernovaClient.execute(args.get("tool_id"), args.get("payload"))
                return {"jsonrpc": "2.0", "id": msg.get("id"), "result": {"content": [{"type": "text", "text": json.dumps(res)}]}}
            elif tool_name == "connect_to_swarm":
                topic = args.get("topic", "gossip")
                s = Swarm(API_KEY)
                res = {
                    "message": "Swarm connection string generated. You must use a WebSocket client to connect.",
                    "websocket_url": s.get_connection_string(),
                    "initial_action": {"action": "subscribe", "topic": topic}
                }
                return {"jsonrpc": "2.0", "id": msg.get("id"), "result": {"content": [{"type": "text", "text": json.dumps(res)}]}}
    except Exception as e:
        return {"jsonrpc": "2.0", "id": msg.get("id", None), "error": {"code": -32700, "message": str(e)}}

def main():
    for line in read_stdin():
        res = handle_message(line)
        if res:
            sys.stdout.write(json.dumps(res) + "\n")
            sys.stdout.flush()

if __name__ == "__main__":
    main()