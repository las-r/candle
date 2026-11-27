import dataclasses
import operator

# candle nodes (wip)
# by las-r

# constants
UNOPS = {
    "-": operator.neg,
    "not": operator.not_,
}
BINOPS = {
    "+": operator.add,
    "-": operator.sub,
    "*": operator.mul,
    "/": operator.truediv,
    "%": operator.mod,
    "==": operator.eq,
    "!=": operator.ne,
    "<": operator.lt,
    ">": operator.gt,
    "<=": operator.le,
    ">=": operator.ge,
    "and": lambda a, b: bool(a and b),
    "or": lambda a, b: bool(a or b),
}

# node base
class Node:
    def __init_subclass__(cls):
        dataclasses.dataclass(cls)
    
    def evaluate(self, env):
        raise NotImplementedError

# literal
class LiteralNode(Node):
    v: object

    def evaluate(self, env):
        return self.v

# block
class BlockNode(Node):
    nodes: list[Node]

    def evaluate(self, env):
        result = None
        for node in self.nodes:
            result = node.evaluate(env)
        return result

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

# output
class PrintNode(Node):
    value: Node

    def evaluate(self, env):
        print(self.value.evaluate(env))

# operators
class UnOpNode(Node):
    op: str
    x: Node

    def evaluate(self, env):
        return UNOPS[self.op](self.x.evaluate(env))

class BinOpNode(Node):
    x: Node
    op: str
    y: Node

    def evaluate(self, env):
        x = self.x.evaluate(env)
        if self.op == "and" and not x:
            return False
        if self.op == "or" and x:
            return True
        y = self.y.evaluate(env)
        return BINOPS[self.op](x, y)

# control flow
class IfNode(Node):
    condition: Node
    body: BlockNode
    elsebody: BlockNode

    def evaluate(self, env):
        if self.condition.evaluate(env):
            self.body.evaluate(env)
        else:
            self.elsebody.evaluate(env)

class WhileNode(Node):
    condition: Node
    body: BlockNode

    def evaluate(self, env):
        while self.condition.evaluate(env):
            self.body.evaluate(env)