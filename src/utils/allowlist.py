import re

class Allowlist:
    def __init__(self, patterns):
        self.patterns = [re.compile(p) for p in patterns]

    def permit(self, url: str) -> bool:
        if not self.patterns:
            return False
        return any(p.search(url) for p in self.patterns)
