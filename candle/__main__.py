import sys
import candle.lexer
import candle.parser

# candle
# by las-r

def main():
    if len(sys.argv) < 2:
        print("usage: python -m candle <file.aer>")
        return

    file = sys.argv[1]
    with open(file) as f:
        code = f.read()

    tokens = candle.lexer.tokenize(code)
    parser = candle.parser.Parser(tokens)
    nodes = parser.parse()
    env = {}
    for n in nodes:
        n.evaluate(env)

    print(env)

if __name__ == "__main__":
    main()