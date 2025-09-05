from antlr_generated.MiniCParser import MiniCParser
from .simplifier import Simplifier

class DeadCodeEliminator(Simplifier):
    def __init__(self, analysis_scopes):
        super().__init__()
        self.analysis_scopes = analysis_scopes
        self.current_scope = None

    def visitFunctionDeclaration(self, ctx:MiniCParser.FunctionDeclarationContext):
        self.current_scope = ctx.IDENTIFIER().getText()
        result = super().visitFunctionDeclaration(ctx)
        self.current_scope = None
        return result

    def visitVariableDeclaration(self, ctx:MiniCParser.VariableDeclarationContext):
        var_name = ctx.IDENTIFIER().getText()
        
        # Check the analysis data for the variable in the current function scope
        if self.current_scope and var_name in self.analysis_scopes[self.current_scope]:
            symbol = self.analysis_scopes[self.current_scope][var_name]

            # THE CORE LOGIC: If the variable is never read, eliminate it by returning an empty string.
            if not symbol.is_read:
                print(f"INFO: Removing unused variable '{var_name}' in function '{self.current_scope}'.")
                return "" # Return empty string to delete the line
        
        # If the variable is used, let the parent class (Simplifier -> Reconstructor) handle it normally.
        return super().visitVariableDeclaration(ctx)