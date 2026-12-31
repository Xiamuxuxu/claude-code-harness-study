"""07 · 目录与正文分开，只在点名时读正文。"""
class Handbooks:
    def __init__(self):
        self._index = {}
        self._loaders = {}
        self._pages = {}

    def register(self, name, use_when, load):
        if name in self._index or not callable(load):
            raise ValueError("需要独立名称和正文读取函数")
        self._index[name] = use_when
        self._loaders[name] = load

    def index(self):
        return self._index.copy()

    def open(self, name, *, refresh=False):
        if refresh or name not in self._pages:
            text = self._loaders[name]()
            if not isinstance(text, str) or not text.strip():
                raise ValueError("手册没有正文")
            self._pages[name] = text
        return self._pages[name]


def demo():
    shelf = Handbooks()
    shelf.register("code-review", "检查代码修改", lambda: "列出风险、证据和缺失的测试。")
    shelf.register("writing", "校对文章", lambda: "逐个核实数字的出处。")
    print("先看目录", shelf.index())
    print("选中后读取", shelf.open("code-review"))


if __name__ == "__main__":
    demo()
