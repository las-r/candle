import dataclasses
import operator

# candle nodes
# by las-r

# node base
class Node:
    def __init_subclass__(cls):
        dataclasses.dataclass(cls, slots=True)
    
    def evaluate(self, env):
        raise NotImplementedError

# literal
class LiteralNode(Node):
    v: object

    def evaluate(self, env):
        return self.v

# variable
class VariableNode(Node):
    name: str

    def evaluate(self, env):
        return env[self.name]

class AssignNode(Node):
    name: str
    value: Node

    def evaluate(self, env):
        env[self.name] = self.value.evaluate(env)