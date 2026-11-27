from candle.lexer import Token
from candle.nodes import *

# candle parser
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
            self.pos += 1
        return tok

    def _expectk(self, kind) -> Token:
        tok = self._peek()
        if tok is None:
            raise Exception(f"Expected token kind '{kind}', got nothing ({tok.line})")
        if tok.kind != kind:
            raise Exception(f"Expected token kind '{kind}', got '{tok.kind}' ({tok.line})")
        return self._eat()

    def _expectv(self, value) -> Token:
        tok = self._peek()
        if tok is None:
            raise Exception(f"Expected token '{value}', got nothing ({tok.line})")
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
                while self._peek() and self._peek.kind() != "DEDENT":
                    body.append(self.parsestmt())
            else:
                body = [self.parsestmt()]
            return BlockNode(body)

        # values
        if tok.kind == "NUMBER":
            return LiteralNode(float(tok.value) if "." in tok.value else int(tok.value))
        if tok.kind == "STRING":
            return LiteralNode(tok.value[1:-1])
        if tok.kind == "IDENTIFIER":
            if tok.value == "true":
                return LiteralNode(True)
            if tok.value == "false":
                return LiteralNode(False)
            return VariableNode(tok.value)
        if tok.value in UNOPS:
            return UnOpNode(tok.value, self.parseatom())

        # parentheses
        if tok.value == "(":
            node = self.parseexpr()
            self._expectv(")")
            return node
        
        raise Exception(f"Unexpected token '{tok.value}' ({tok.line})")

    def parseexpr(self, minprec=1) -> Node:
        left = self.parseatom()
        while (tok := self._peek()) is not None:
            prec = self.PRECEDENCE.get(tok.value, 0)
            if prec < minprec:
                break
            op = self._eat().value
            right = self.parseexpr(prec + (0 if op == "**" else 1))
            left = BinOpNode(left, op, right)
        return left

    def parsestmt(self) -> Node:
        tok = self._eat()

        # if
        if tok.value == "if":
            condition = self.parseexpr()
            body = self.parseexpr()
            if self._peek() and self._peek().value == "otherwise":
                self._expectv("otherwise")
                elsebody = self.parseexpr()
            else:
                elsebody = BlockNode([])
            return IfNode(condition, body, elsebody)

        # while
        if tok.value == "while":
            condition = self.parseexpr()
            body = self.parseexpr()
            return WhileNode(condition, body)

        # assignment
        if tok.kind == "IDENTIFIER":
            if self._peek() and self._peek().value == "=":
                self._expectv("=")
                value = self.parseexpr()
                return AssignNode(tok, value)

        # fallback
        return self.parseexpr()

    def parse(self) -> list[Node]:
        nodes = []
        while self._peek() is not None:
            nodes.append(self.parsestmt())
        return nodes