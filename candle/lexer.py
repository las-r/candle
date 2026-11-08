from dataclasses import dataclass
import re

# candle lexer
# by las-r

@dataclass
class Token:
    kind: str
    value: str
    line: int

# token pattern
TOKEN_PATTERN = re.compile(
    r'(?P<COMMENT>#[^\n]*)'
    r'|(?P<STRING>"[^"]*")'
    r'|(?P<FLOAT>\d+\.\d+)'
    r'|(?P<INTEGER>\d+)'
    r'|(?P<BOOLEAN>\b(?:true|false)\b)'
    r'|(?P<LOGIC>\b(?:and|or|not)\b)'
    r'|(?P<KEYWORD>\b(?:if|otherwise|every)\b)'
    r'|(?P<IDENTIFIER>[a-zA-Z_]\w*)'
    r'|(?P<OPERATOR>==|!=|<=|>=|[+\-*/%<>=])'
    r'|(?P<PUNCTUATION>[()\[\],])'
    r'|(?P<SPACE>\s+)'
    r'|(?P<MISMATCH>.)'
)

# tokenize function
def tokenize(source):
    tokens = []
    line = 1
    for match in TOKEN_PATTERN.finditer(source):
        kind = match.lastgroup
        value = match.group()
        if kind == ("MISMATCH"):
            raise Exception(
                f"Error on line {line}:\n"
                f"    I don't understand what '{value}' means. Did you make a typo?"
            )
        if kind not in ("COMMENT", "SPACE"):
            tokens.append(Token(kind, value, line))
        line += value.count("\n")
    return tokens