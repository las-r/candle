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
    r'|(?P<NEWLINE>\n)'
    r'|(?P<SPACE>[^\S\n]+)'
    r'|(?P<MISMATCH>.)'
)

# tokenize function
def tokenize(source):
    tokens = []
    indents = [0]
    depth = 0
    indent = 0
    line = 1
    lineStart = True
    
    for match in TOKEN_PATTERN.finditer(source):
        kind = match.lastgroup
        value = match.group()

        # error
        if kind == ("MISMATCH"):
            raise Exception(
                f"Error on line {line}:\n"
                f"    I don't understand what '{value}' means. Did you make a typo?"
            )
        
        # newlines
        if kind == "NEWLINE":
            line += 1
            if depth == 0:
                if not lineStart:
                    tokens.append(Token("NEWLINE", value, line - 1))
                lineStart = True
                indent = 0
            continue
        
        # whitespace
        if kind == "SPACE":
            if lineStart:
                indent = len(value.expandtabs(4))
            continue
        if kind == "COMMENT":
            continue
        
        # indentation
        if lineStart:
            if indent > indents[-1]:
                indents.append(indent)
                tokens.append(Token("INDENT", " " * indent, line))
            else:
                while indent < indents[-1]:
                    indents.pop()
                    tokens.append(Token("DEDENT", "", line))
                if indent != indents[-1]:
                    raise Exception(
                        f"Error on line {line}:\n"
                        f"    This line's indentation doesn't match any block above it."
                    )
            lineStart = False
        
        # brackets
        if value in ("(", "["):
            depth += 1
        elif value in (")", "]"):
            depth = max(0, depth - 1)
        
        tokens.append(Token(kind, value, line))
        line += value.count("\n")
    
    # clean up
    if tokens and tokens[-1].kind != "NEWLINE":
        tokens.append(Token("NEWLINE", "\n", line))
    while len(indents) > 1:
        indents.pop()
        tokens.append(Token("DEDENT", "", line))
    return tokens