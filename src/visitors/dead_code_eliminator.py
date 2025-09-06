from antlr_generated.MiniCParser import MiniCParser
from .simplifier import Simplifier

class DeadCodeEliminator(Simplifier):
    def __init__(self, analysis_scopes):
        super().__init__()
        self.analysis_scopes = analysis_scopes
        self.current_scope = None

    # This is the entry point for a function
    def visitFunctionDeclaration(self, ctx:MiniCParser.FunctionDeclarationContext):
        self.current_scope = ctx.IDENTIFIER().getText()
        # Instead of calling super(), we manually reconstruct the function,
        # which gives us full control and prevents re-visiting.
        func_type = self.visit(ctx.typeSpecifier())
        func_name = self.current_scope
        params = self.visit(ctx.parameters()) if ctx.parameters() else ""
        
        # We visit the block, which will trigger our custom visitVariableDeclaration
        body = self.visit(ctx.block()) 
        
        self.current_scope = None # Exit the scope
        return f"{func_type} {func_name}({params}) {body}"

    # This is where the elimination happens
    def visitVariableDeclaration(self, ctx:MiniCParser.VariableDeclarationContext):
        var_name = ctx.IDENTIFIER().getText()
        
        if self.current_scope and var_name in self.analysis_scopes[self.current_scope]:
            symbol = self.analysis_scopes[self.current_scope][var_name]

            if not symbol.is_read:
                print(f"INFO: Removing unused variable '{var_name}' in function '{self.current_scope}'.")
                return "" # Delete the line
        
        # If not deleted, reconstruct it normally using the parent's method.
        return super().visitVariableDeclaration(ctx)