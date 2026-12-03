class Agent:
    name = "agent"

    def __init__(self, log=print):
        self._log = log

    def log(self, msg):
        self._log(f"[{self.name}] {msg}")
