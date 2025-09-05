import sys
from antlr4 import FileStream, CommonTokenStream
from antlr_generated.MiniCLexer import MiniCLexer
from antlr_generated.MiniCParser import MiniCParser

# Import our new visitors
from visitors.analysis import AnalysisVisitor
from visitors.dead_code_eliminator import DeadCodeEliminator

def main():
    if len(sys.argv) < 2:
        print("Usage: python src/main.py <path_to_mc_file>")
        return 1

    input_file = sys.argv[1]
    print(f"--- Processing file: {input_file} ---\n")

    try:
        input_stream = FileStream(input_file)
        lexer = MiniCLexer(input_stream)
        stream = CommonTokenStream(lexer)
        parser = MiniCParser(stream)
        tree = parser.program()

        # --- PASS 1: ANALYSIS ---
        print("--- Pass 1: Analyzing variable usage... ---")
        analysis_visitor = AnalysisVisitor()
        analysis_visitor.visit(tree)
        # You can uncomment the below lines to see what the analyzer found
        # for func, symbols in analysis_visitor.scopes.items():
        #     print(f"Function: {func}")
        #     for name, sym in symbols.items():
        #         print(f"  Var: {name}, Written: {sym.is_written}, Read: {sym.is_read}")
        print("--- Analysis Complete ---\n")

        # --- PASS 2: TRANSFORMATION ---
        print("--- Pass 2: Simplifying and eliminating dead code... ---")
        # Pass the analysis results to the eliminator
        eliminator = DeadCodeEliminator(analysis_visitor.scopes)
        cleaned_code = eliminator.visit(tree)
        print("--- Transformation Complete ---\n")

        print("--- Final Cleaned Code ---")
        print(cleaned_code)

        return 0

    except Exception as e:
        print(f"An error occurred: {e}")
        import traceback
        traceback.print_exc()
        return 1

if __name__ == '__main__':
    sys.exit(main())