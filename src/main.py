import sys
from antlr4 import FileStream, CommonTokenStream
from antlr_generated.MiniCLexer import MiniCLexer
from antlr_generated.MiniCParser import MiniCParser
# We are no longer using the pretty printer for the final output
from visitors.simplifier import Simplifier

def main():
    if len(sys.argv) < 2:
        print("Usage: python src/main.py <path_to_mc_file>")
        return 1

    input_file = sys.argv[1]
    print(f"--- Processing file: {input_file} ---")

    try:
        input_stream = FileStream(input_file)
        lexer = MiniCLexer(input_stream)
        stream = CommonTokenStream(lexer)
        parser = MiniCParser(stream)
        tree = parser.program()

        # Create an instance of our new simplifier and visit the tree
        simplifier = Simplifier()
        simplified_code = simplifier.visit(tree)

        print("\n--- Simplified Code ---")
        print(simplified_code)

        return 0

    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())