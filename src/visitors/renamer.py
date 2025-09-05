from antlr_generated.MiniCParser import MiniCParser
# Inherit from DeadCodeEliminator instead of ConstantFolder
from .dead_code_eliminator import DeadCodeEliminator

class Renamer(DeadCodeEliminator):
    def __init__(self, analysis_scopes, rename_map):
        super().__init__(analysis_scopes)
        self.rename_map = rename_map

    def get_new_name(self, original_name):
        return self.rename_map.get(original_name, original_name)

    # We override all methods where an IDENTIFIER appears to apply the renaming.

    def visitFunctionDeclaration(self, ctx: MiniCParser.FunctionDeclarationContext):
        func_type = self.visit(ctx.typeSpecifier())
        original_name = ctx.IDENTIFIER().getText()
        new_func_name = self.get_new_name(original_name)
        
        # Set the scope using the ORIGINAL name for analysis lookup
        self.current_scope = original_name 
        
        params = self.visit(ctx.parameters()) if ctx.parameters() else ""
        body = self.visit(ctx.block())
        
        self.current_scope = None
        return f"{func_type} {new_func_name}({params}) {body}"

    def visitParameter(self, ctx: MiniCParser.ParameterContext):
        param_type = self.visit(ctx.typeSpecifier())
        new_param_name = self.get_new_name(ctx.IDENTIFIER().getText())
        return f"{param_type} {new_param_name}"

    def visitVariableDeclaration(self, ctx: MiniCParser.VariableDeclarationContext):
        # Let the parent class (DeadCodeEliminator) check if the variable is unused.
        # It will return "" if the code should be deleted.
        reconstructed_by_parent = super().visitVariableDeclaration(ctx)
        if not reconstructed_by_parent:
            return "" # It was dead code, so we're done.

        # If it's NOT dead code, we must reconstruct it with the new name.
        var_type = self.visit(ctx.typeSpecifier())
        new_var_name = self.get_new_name(ctx.IDENTIFIER().getText())
        
        text = f"{var_type} {new_var_name}"
        if ctx.expression():
            text += f" = {self.visit(ctx.expression())}"
        return text + ";"

    def visitPrimaryExpression(self, ctx: MiniCParser.PrimaryExpressionContext):
        # This handles variable USAGE (e.g., in 'y = x + 1', this visits 'x')
        if ctx.IDENTIFIER():
            original_name = ctx.IDENTIFIER().getText()
            return self.get_new_name(original_name)
            
        return super().visitPrimaryExpression(ctx) # Handle literals, (expr), etc.

    def visitFunctionCall(self, ctx: MiniCParser.FunctionCallContext):
        original_name = ctx.IDENTIFIER().getText()
        new_func_name = self.get_new_name(original_name)
        args = self.visit(ctx.arguments()) if ctx.arguments() else ""
        return f"{new_func_name}({args})"