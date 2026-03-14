class BoqLine:
    def __init__(self, data):
        self._data = data
        self.index = ""

    def to_dict(self):
        return {"line": {"index": self.index} | self._data}
