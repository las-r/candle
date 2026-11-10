from candle.nodes import *

# candle parser
# by las-r

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.i = 0

    def peek(self):
        if self.i >= len(self.tokens):
            return None
        return self.tokens[self.i]

    def advance(self):
        tok = self.peek()
        if tok is not None:
            self.pos += 1
        return tok

    def expect_kind(self, kind):
        tok = self.peek()
        if tok is None:
            raise Exception(
                f"Error on line {tok.line}:\n"
                f"    PLACEHOLDER."
            )
        if tok.kind != kind:
            raise Exception(
                f"Error on line {tok.line}:\n"
                f"    PLACEHOLDER."
            )
        return self.advance()

    def expect_value(self, value):
        tok = self.peek()
        if tok is None:
            raise Exception(
                f"Error on line {tok.line}:\n"
                f"    PLACEHOLDER."
            )
        if tok.value != value:
            raise Exception(
                f"Error on line {tok.line}:\n"
                f"    PLACEHOLDER."
            )
        return self.advance()