import sys
import json
import traceback
from antlr4 import FileStream, CommonTokenStream
from antlr_generated.MiniCLexer import MiniCLexer
from antlr_generated.MiniCParser import MiniCParser
from visitors.analysis import AnalysisVisitor
from visitors.block_merger import BlockMerger # Import the new final visitor

# Headers needed to make the Mini-C code runnable in a standard C compiler
C_HEADERS = """#include <stdio.h>
#include <stdbool.h> // For bool, true, false

"""

def main():
    """
    Main entry point for the Mini-C De-obfuscator.
    Orchestrates the parsing and transformation passes.
    """
    if len(sys.argv) < 3:
        print("Usage: python src/main.py <path_to_mc_file> <path_to_rename_map_json>")
        return 1

    input_file = sys.argv[1]
    rename_map_file = sys.argv[2]
    
    # Define output filenames
    cleaned_mc_file = "cleaned.mc"
    original_c_file = "obfuscated.c"
    cleaned_c_file = "cleaned.c"

    print(f"--- Processing file: {input_file} ---")
    print(f"--- Using rename map: {rename_map_file} ---\n")

    try:
        # Read the original obfuscated code into a string for later use
        with open(input_file, 'r', encoding='utf-8') as f:
            original_code = f.read()

        # Load the renaming map from the JSON file
        with open(rename_map_file, 'r') as f:
            rename_map = json.load(f)
            
        # Set up the ANTLR stream from the input file
        input_stream = FileStream(input_file, encoding='utf-8')
        lexer = MiniCLexer(input_stream)
        stream = CommonTokenStream(lexer)
        parser = MiniCParser(stream)
        tree = parser.program()

        # --- PASS 1: ANALYSIS ---
        # This pass walks the tree to collect data about variable usage.
        print("--- Pass 1: Analyzing variable usage... ---")
        analysis_visitor = AnalysisVisitor()
        analysis_visitor.visit(tree)
        print("--- Analysis Complete ---\n")
        
        # --- PASS 2: TRANSFORMATION ---
        # This pass applies all transformations. BlockMerger is the final visitor
        # in our inheritance chain (BlockMerger -> Renamer -> ...), so it runs everything.
        print("--- Pass 2: Applying transformations... ---")
        final_transformer = BlockMerger(analysis_visitor.scopes, rename_map)
        cleaned_code = final_transformer.visit(tree)
        print("--- Transformation Complete ---\n")

        # --- FINAL FILE OUTPUT ---

        # 1. Save the raw cleaned code to cleaned.mc
        with open(cleaned_mc_file, 'w', encoding='utf-8') as f:
            f.write(cleaned_code)
        print(f"✅ Successfully saved de-obfuscated code to '{cleaned_mc_file}'")

        # 2. Create the runnable obfuscated.c file
        with open(original_c_file, 'w', encoding='utf-8') as f:
            f.write(C_HEADERS)
            f.write(original_code)
        print(f"✅ Successfully created runnable C file '{original_c_file}'")

        # 3. Create the runnable cleaned.c file
        with open(cleaned_c_file, 'w', encoding='utf-8') as f:
            f.write(C_HEADERS)
            f.write(cleaned_code)
        print(f"✅ Successfully created runnable C file '{cleaned_c_file}'")

        print("\n--- Project Complete ---")
        print("You can now compile and run both .c files to verify their output is identical.")
        print(f"Example using gcc: \n  gcc {original_c_file} -o obfuscated_run\n  gcc {cleaned_c_file} -o cleaned_run")
        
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