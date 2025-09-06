from antlr_generated.MiniCParser import MiniCParser
from .simplifier import Simplifier

class DeadCodeEliminator(Simplifier):
    def __init__(self, analysis_scopes):
        super().__init__()
        self.analysis_scopes = analysis_scopes
        self.current_scope = None

    # We intercept the function visit just to set the scope for our children.
    def visitFunctionDeclaration(self, ctx: MiniCParser.FunctionDeclarationContext):
        self.current_scope = ctx.IDENTIFIER().getText()
        # The 'super()' call is crucial. It continues the traversal down the chain.
        result = super().visitFunctionDeclaration(ctx)
        self.current_scope = None
        return result

    def visitVariableDeclaration(self, ctx: MiniCParser.VariableDeclarationContext):
        var_name = ctx.IDENTIFIER().getText()
        
        # Now we reliably know the scope.
        if self.current_scope and var_name in self.analysis_scopes.get(self.current_scope, {}):
            symbol = self.analysis_scopes[self.current_scope][var_name]

            if not symbol.is_read:
                print(f"INFO: Removing unused variable '{var_name}' in function '{self.current_scope}'.")
                return "" # Delete the line
        
        # If not dead, let the parent (Simplifier/Reconstructor) handle it.
        return super().visitVariableDeclaration(ctx)