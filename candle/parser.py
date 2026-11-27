from candle.lexer import Token
from candle.nodes import *

# candle parser (wip)
# by las-r

# constants
PRECEDENCE = {
    "or": 1,
    "and": 2,
    "==": 3, "!=": 3,
    "<": 4, ">": 4, "<=": 4, ">=": 4,
    "+": 5, "-": 5,
    "*": 6, "/": 6, "%": 6,
}

# parser
class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    # inner helpers
    def _peek(self) -> Token | None:
        if self.i >= len(self.tokens):
            return None
        return self.tokens[self.i]

    def _eat(self) -> Token | None:
        tok = self._peek()
        if tok is not None:
            self.i += 1
        return tok

    def _expectk(self, kind) -> Token:
        tok = self._peek()
        if tok is None:
            raise Exception(f"Expected token kind '{kind}', got nothing")
        if tok.kind != kind:
            raise Exception(f"Expected token kind '{kind}', got '{tok.kind}' ({tok.line})")
        return self._eat()

    def _expectv(self, value) -> Token:
        tok = self._peek()
        if tok is None:
            raise Exception(f"Expected token '{value}', got nothing")
        if tok.value != value:
            raise Exception(f"Expected token '{value}', got '{tok}' ({tok.line})")
        return self._eat()

    # parsers
    def parseatom(self) -> Node:
        tok = self._eat()
        if tok is None:
            raise Exception("Expected expression, got nothing")

        # block
        if tok.value == "do":
            if self._peek() and self._peek().kind == "NEWLINE":
                self._eat()
                self._expectk("INDENT")
                body = []
                while self._peek() and self._peek().kind != "DEDENT":
                    if self._peek().kind == "NEWLINE":
                        self._eat()
                        continue
                    body.append(self.parsestmt())
                self._expectk("DEDENT")
            else:
                body = [self.parsestmt()]
            return BlockNode(body)

        # values
        if tok.kind == "INTEGER":
            return LiteralNode(int(tok.value))
        if tok.kind == "FLOAT":
            return LiteralNode(float(tok.value))
        if tok.kind == "STRING":
            return LiteralNode(tok.value)
        if tok.kind == "BOOLEAN":
            return LiteralNode(tok.value == "true")
        if tok.kind == "IDENTIFIER":
            return VariableNode(tok.value)
        if tok.value in UNOPS:
            return UnOpNode(tok.value, self.parseatom())

        # parentheses
        if tok.value == "(":
            node = self.parseexpr()
            self._expectv(")")
            return node
        
        raise Exception(f"Unexpected token '{tok.value}' ({tok.line})")

    def parsefrom(self, left, minprec=1):
        while (tok := self._peek()) is not None:
            prec = PRECEDENCE.get(tok.value, 0)
            if prec < minprec:
                break
            op = self._eat().value
            right = self.parseexpr(prec + 1)
            left = BinOpNode(left, op, right)
        return left

    def parseexpr(self, minprec=1) -> Node:
        return self.parsefrom(self.parseatom(), minprec)

    def parsestmt(self) -> Node:
        tok = self._peek()

        # print
        if tok.value == "print":
            self._eat()
            return PrintNode(self.parseexpr())

        # if
        if tok.value == "if":
            self._eat()
            condition = self.parseexpr()
            body = self.parseexpr()
            if self._peek() and self._peek().value == "otherwise":
                self._eat()
                elsebody = self.parseexpr()
            else:
                elsebody = BlockNode([])
            return IfNode(condition, body, elsebody)

        # while
        if tok.value == "while":
            self._eat()
            condition = self.parseexpr()
            body = self.parseexpr()
            return WhileNode(condition, body)

        # assignment
        if tok.kind == "IDENTIFIER":
            self._eat()
            if self._peek() and self._peek().value == "=":
                self._expectv("=")
                value = self.parseexpr()
                return AssignNode(tok.value, value)
            return self.parsefrom(VariableNode(tok.value))

        # fallback
        return self.parseexpr()

    def parse(self) -> list[Node]:
        nodes = []
        while self._peek() is not None:
            if self._peek().kind == "NEWLINE":
                self._eat()
                continue
            nodes.append(self.parsestmt())
        return nodes