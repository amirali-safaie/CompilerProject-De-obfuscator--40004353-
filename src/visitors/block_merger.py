from antlr_generated.MiniCParser import MiniCParser
from .renamer import Renamer

class BlockMerger(Renamer):
    def __init__(self, analysis_scopes, rename_map):
        super().__init__(analysis_scopes, rename_map)

    # The core of this technique is to override the visit method for blocks.
    def visitBlock(self, ctx: MiniCParser.BlockContext):
        
        # --- The Merging Logic ---
        # A block can contain statements. Some of these statements might themselves be blocks.
        # e.g., { { y = 1; } x = 2; }
        # We want to pull the statements out of the inner block.
        
        final_statements = []
        for stmt in ctx.statement():
            # Check if this statement is just a nested block
            child_node = stmt.getChild(0)
            if isinstance(child_node, MiniCParser.BlockContext):
                print(f"INFO: Merging a nested block.")
                # It's a nested block! Instead of adding the block itself,
                # add all the statements *inside* the nested block.
                # This effectively flattens the structure.
                final_statements.extend(child_node.statement())
            else:
                # It's a regular statement, so add it as is.
                final_statements.append(stmt)

        # --- Reconstruct the block using the new, flattened statement list ---
        indent_level = 1
        indent = "    " * indent_level
        
        # We use self.visit() to ensure that when we reconstruct the statements,
        # all other transformations (renaming, simplification) are applied.
        reconstructed_stmts = [indent + self.visit(s) for s in final_statements]
        
        body = "{{\n{0}\n{1}}}".format("\n".join(reconstructed_stmts), "    " * (indent_level - 1))
        return body