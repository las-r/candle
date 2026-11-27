from candle.lexer import Token
from candle.nodes import *

# candle parser
# by las-r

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
        tok = self.peek()
        if tok is not None:
            self.pos += 1
        return tok

    def _expectk(self, kind) -> Token:
        tok = self.peek()
        if tok is None:
            raise Exception(f"Expected token kind '{kind}', got nothing ({tok.line})")
        if tok.kind != kind:
            raise Exception(f"Expected token kind '{kind}', got '{tok.kind}' ({tok.line})")
        return self.eat()

    def _expectv(self, value) -> Token:
        tok = self.peek()
        if tok is None:
            raise Exception(f"Expected token '{value}', got nothing ({tok.line})")
        if tok.value != value:
            raise Exception(f"Expected token '{value}', got '{tok}' ({tok.line})")
        return self.eat()