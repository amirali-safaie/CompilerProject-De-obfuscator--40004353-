import sys
from antlr4 import FileStream, CommonTokenStream
from antlr_generated.MiniCLexer import MiniCLexer
from antlr_generated.MiniCParser import MiniCParser

def main():
    if len(sys.argv) < 2:
        print("Usage: python src/main.py <path_to_mc_file>")
        return 1

    input_file = sys.argv[1]
    print(f"--- Parsing file: {input_file} ---")

    try:
        input_stream = FileStream(input_file)
        lexer = MiniCLexer(input_stream)
        stream = CommonTokenStream(lexer)
        parser = MiniCParser(stream)
        tree = parser.program()

        print("\n--- Abstract Syntax Tree (AST) ---")
        print(tree.toStringTree(recog=parser))
        print("\n--- Parsing Succeeded ---")
        return 0

    except FileNotFoundError:
        print(f"Error: File not found at '{input_file}'")
        return 1
    except Exception as e:
        print(f"An error occurred during parsing: {e}")
        return 1

if __name__ == '__main__':
    sys.exit(main())