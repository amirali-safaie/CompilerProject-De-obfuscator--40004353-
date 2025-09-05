import sys
import json
import traceback
from antlr4 import FileStream, CommonTokenStream
from antlr_generated.MiniCLexer import MiniCLexer
from antlr_generated.MiniCParser import MiniCParser
from visitors.analysis import AnalysisVisitor
# Import the Renamer, which is now our final visitor
from visitors.renamer import Renamer

def main():
    if len(sys.argv) < 3:
        print("Usage: python src/main.py <path_to_mc_file> <path_to_rename_map_json>")
        return 1

    input_file = sys.argv[1]
    rename_map_file = sys.argv[2]
    print(f"--- Processing file: {input_file} ---")
    print(f"--- Using rename map: {rename_map_file} ---\n")

    try:
        with open(rename_map_file, 'r') as f:
            rename_map = json.load(f)
            
        input_stream = FileStream(input_file, encoding='utf-8')
        lexer = MiniCLexer(input_stream)
        stream = CommonTokenStream(lexer)
        parser = MiniCParser(stream)
        tree = parser.program()

        print("--- Pass 1: Analyzing variable usage... ---")
        analysis_visitor = AnalysisVisitor()
        analysis_visitor.visit(tree)
        print("--- Analysis Complete ---\n")
        
        print("--- Pass 2: Applying transformations... ---")
        # Renamer is the final pass. It inherits from the other visitors.
        final_transformer = Renamer(analysis_visitor.scopes, rename_map)
        cleaned_code = final_transformer.visit(tree)
        print("--- Transformation Complete ---\n")

        print("--- Final Cleaned Code ---")
        print(cleaned_code)
        
        return 0
    except FileNotFoundError:
        print(f"Error: Input file or rename map not found.")
        return 1
    except Exception as e:
        print(f"An unexpected error occurred: {e}")
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())