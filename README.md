# Mini-C De-obfuscator

This project is an implementation of a de-obfuscator for a subset of the C language, called Mini-C, as part of a compiler design course. The tool takes an obfuscated Mini-C source file and applies a series of transformations to produce a functionally equivalent, but cleaner and more readable version of the code.

The de-obfuscator is built using Python and the ANTLR4 parser generator to create an Abstract Syntax Tree (AST) of the source code. Transformations are then applied by a series of custom "Visitor" classes that traverse and rewrite the AST.

## Implemented De-obfuscation Techniques

This tool implements the following de-obfuscation techniques:

1.  **Identifier Renaming:** Replaces cryptic variable and function names (e.g., `fxz`, `obf_result`) with meaningful names (e.g., `sum`, `total`). The renaming rules are provided via an external JSON file, making the tool flexible.

2.  **Dead Code Elimination:** Performs a two-pass analysis to identify and remove local variable declarations that are never read. This cleans up clutter and removes useless code injected by obfuscators.

3.  **Expression Simplification:** Simplifies complex arithmetic expressions. It can handle multi-operator statements and correctly simplifies patterns like `a - (-b)` into `a + b`, improving code clarity.

4.  **Block Merging:** Flattens unnecessarily nested code blocks. Obfuscators often add extra `{}` to confuse visual parsing, and this technique removes them to create a cleaner, more standard code structure.

## How to Run

### Prerequisites

*   Python 3.8+
*   Java Development Kit (JDK) 8+ (for running the ANTLR tool)

### Setup

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd mini-c-deobfuscator
    ```

2.  **Install Python dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Generate the ANTLR Parser:**
    The ANTLR v4.13.2 JAR file is included in the `tools/` directory. Run the following command from the project root to generate the necessary parser files:
    ```powershell
    # For Windows (PowerShell/CMD)
    java -jar ./tools/antlr-4.13.2-complete.jar -Dlanguage=Python3 -o src/antlr_generated -visitor grammar/MiniC.g4

    # For Linux/macOS/WSL
    antlr4 -Dlanguage=Python3 -o src/antlr_generated -visitor grammar/MiniC.g4
    ```

### Execution

To run the de-obfuscator, provide the path to the obfuscated source file and the JSON renaming map.

```bash
python src/main.py samples/obfuscated.mc rename_map.json