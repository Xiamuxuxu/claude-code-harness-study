"""02 · 每个可调用动作都要显式登记。"""
from inspect import signature


class Toolbox:
    def __init__(self):
        self._actions = {}

    def add(self, key, action):
        if not callable(action) or not key or key in self._actions:
            raise ValueError("工具名重复或处理函数无效")
        self._actions[key] = action

    def catalog(self):
        return {key: str(signature(fn)) for key, fn in self._actions.items()}

    def invoke(self, key, **data):
        if key not in self._actions:
            raise LookupError(f"没有注册工具 {key}")
        fn = self._actions[key]
        bound = signature(fn).bind(**data)
        return fn(*bound.args, **bound.kwargs)


def reader(documents):
    def preview(path, limit=5):
        if type(limit) is not int or not 1 <= limit <= 50:
            raise ValueError("一次可读 1 到 50 行")
        return "\n".join(documents[path].splitlines()[:limit])
    return preview


def demo():
    box = Toolbox()
    box.add("read_file", reader({"weekly.md": "周报\n访谈\n反馈\n结论\n计划\n附录"}))
    print("可用工具", box.catalog())
    print(box.invoke("read_file", path="weekly.md", limit=5))


if __name__ == "__main__":
    demo()
