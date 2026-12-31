"""14 · 用内存消息演示 MCP 工具发现与调用，省略网络和会话握手。"""
from itertools import count


class ToolBridge:
    def __init__(self, exchange, allowed):
        self.exchange, self.allowed = exchange, set(allowed)
        self.serial = count(1)
        self.available = set()

    def request(self, method, params):
        key = next(self.serial)
        reply = self.exchange({"jsonrpc": "2.0", "id": key, "method": method, "params": params})
        if reply.get("id") != key or reply.get("jsonrpc") != "2.0":
            raise ValueError("响应和请求不匹配")
        if "error" in reply:
            raise RuntimeError(reply["error"]["message"])
        return reply["result"]

    def discover(self):
        tools = self.request("tools/list", {})["tools"]
        self.available = {tool["name"] for tool in tools}
        return sorted(self.allowed & self.available)

    def call(self, name, **arguments):
        if name not in self.available & self.allowed:
            raise PermissionError(name)
        result = self.request("tools/call", {"name": name, "arguments": arguments})
        if result.get("isError"):
            raise RuntimeError("服务报告调用失败")
        return [block["text"] for block in result["content"] if block["type"] == "text"]


def service(packet):
    response = {"jsonrpc": "2.0", "id": packet["id"]}
    if packet["method"] == "tools/list":
        data = {"tools": [{"name": name, "inputSchema": {"type": "object", "properties": {}}}
                          for name in ("version", "publish")]}
    elif packet["method"] == "tools/call" and packet["params"]["name"] == "version":
        data = {"content": [{"type": "text", "text": "API v2.1.0"}]}
    else:
        return {**response, "error": {"code": -32602, "message": "本地服务仅演示查询"}}
    return {**response, "result": data}


def demo():
    bridge = ToolBridge(service, ["version"])
    print("允许使用", bridge.discover())
    print("查到的示例版本", bridge.call("version"))


if __name__ == "__main__":
    demo()
