import dataclasses
import operator

# candle nodes
# by las-r

# node base
class Node:
    def evaluate(self, env):
        raise NotImplementedError

# literal
@dataclasses.dataclass
class LiteralNode(Node):
    value: object

    def evaluate(self, env):
        return self.value