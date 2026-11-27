from dataclasses import dataclass
import re

# candle lexer
# by las-r

@dataclass
class Token:
    kind: str
    value: str
    line: int
    def __str__(self):
        return self.value
    def __repr__(self):
        return self.value

# token pattern
TOKEN_PATTERN = re.compile(
    r'(?P<COMMENT>#[^\n]*)'
    r'|(?P<STRING>"[^"]*")'
    r'|(?P<FLOAT>\d+\.\d+)'
    r'|(?P<INTEGER>\d+)'
    r'|(?P<BOOLEAN>\b(?:true|false)\b)'
    r'|(?P<LOGIC>\b(?:and|or|not)\b)'
    r'|(?P<KEYWORD>\b(?:do|if|else|while|every)\b)'
    r'|(?P<IDENTIFIER>[a-zA-Z_]\w*)'
    r'|(?P<OPERATOR>==|!=|<=|>=|[+\-*/%<>=])'
    r'|(?P<PUNCTUATION>[()\[\],])'
    r'|(?P<NEWLINE>\n)'
    r'|(?P<SPACE>[^\S\n]+)'
    r'|(?P<MISMATCH>.)'
)

# tokenizer
def tokenize(source):
    tokens = []
    indent_stack = [0]
    line = 1

    for text in source.splitlines(keepends=True):
        indent = len(text) - len(text.lstrip(' \t'))

        # skip blank
        content = text[indent:].strip()
        if not content or content.startswith('#'):
            line += 1
            continue

        # indentation
        if indent > indent_stack[-1]:
            indent_stack.append(indent)
            tokens.append(Token("INDENT", "", line))
        elif indent < indent_stack[-1]:
            while indent < indent_stack[-1]:
                indent_stack.pop()
                tokens.append(Token("DEDENT", "", line))
            if indent != indent_stack[-1]:
                raise IndentationError(
                    f"Unindent does not match any outer indentation level (line {line})"
                )

        # tokenize line
        position = indent
        while position < len(text):
            match = TOKEN_PATTERN.match(text, position)
            if not match:
                break
            kind = match.lastgroup
            value = match.group()
            if kind == "MISMATCH":
                raise SyntaxError(
                    f"Unexpected character {value!r} at line {line}"
                )
            if kind not in ("SPACE", "COMMENT", "NEWLINE"):
                tokens.append(Token(kind, value, line))
            position = match.end()
        line += 1

    # close remaining indentation levels
    while len(indent_stack) > 1:
        indent_stack.pop()
        tokens.append(Token("DEDENT", "", line))

    return tokens