import sys
import traceback
from antlr4 import FileStream, CommonTokenStream
from antlr_generated.MiniCLexer import MiniCLexer
from antlr_generated.MiniCParser import MiniCParser
from visitors.analysis import AnalysisVisitor
from visitors.final_transformer import FinalTransformer

C_HEADERS = """#include <stdio.h>
#include <stdbool.h>

"""

def main():
    if len(sys.argv) < 2:
        print("Usage: python src/main.py <path_to_mc_file>")
        return 1

    input_file = sys.argv[1]
    cleaned_mc_file = "cleaned.mc"
    original_c_file = "obfuscated.c"
    cleaned_c_file = "cleaned.c"

    print(f"--- Processing file: {input_file} ---\n")

    try:
        with open(input_file, 'r', encoding='utf-8') as f:
            original_code = f.read()

        input_stream = FileStream(input_file, encoding='utf-8')
        lexer = MiniCLexer(input_stream)
        stream = CommonTokenStream(lexer)
        parser = MiniCParser(stream)
        tree = parser.program()

        print("--- Pass 1: Analyzing variable usage... ---")
        analysis_visitor = AnalysisVisitor()
        analysis_visitor.visit(tree)
        print("--- Analysis Complete ---\n")
        
        print("--- Pass 2: Applying all transformations... ---")
        final_transformer = FinalTransformer(analysis_visitor.scopes)
        final_transformer.build_rename_maps(tree)
        cleaned_code = final_transformer.visit(tree)
        print("--- Transformation Complete ---\n")

        with open(cleaned_mc_file, 'w', encoding='utf-8') as f:
            f.write(cleaned_code)
        print(f"✅ Successfully saved de-obfuscated code to '{cleaned_mc_file}'")

        with open(original_c_file, 'w', encoding='utf-8') as f:
            f.write(C_HEADERS)
            f.write(original_code)
        print(f"✅ Successfully created runnable C file '{original_c_file}'")

        with open(cleaned_c_file, 'w', encoding='utf-8') as f:
            f.write(C_HEADERS)
            f.write(cleaned_code)
        print(f"✅ Successfully created runnable C file '{cleaned_c_file}'")

        print("\n--- Project Complete ---")
        
        return 0

    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())