from antlr_generated.MiniCParser import MiniCParser
from .dead_code_eliminator import DeadCodeEliminator # Changed back from constant_folder

class Renamer(DeadCodeEliminator):
    def __init__(self, analysis_scopes, rename_map):
        super().__init__(analysis_scopes)
        self.rename_map = rename_map

    def get_new_name(self, original_name):
        return self.rename_map.get(original_name, original_name)

    # --- FIX FOR BUG 1: Correctly reconstruct declarations ---
    def visitVariableDeclaration(self, ctx: MiniCParser.VariableDeclarationContext):
        # First, let the parent DeadCodeEliminator decide if this var is unused.
        # It will return "" if the variable is never read.
        is_dead_check = super().visitVariableDeclaration(ctx)
        if not is_dead_check:
            # It's dead code, so return empty string to delete it.
            return ""

        # If it's NOT dead, we must reconstruct it ourselves with the new name.
        var_type = self.visit(ctx.typeSpecifier())
        original_name = ctx.IDENTIFIER().getText()
        new_name = self.get_new_name(original_name)
        
        reconstructed_decl = f"{var_type} {new_name}"
        if ctx.expression():
            # IMPORTANT: We must visit the expression to ensure any variables
            # on the right-hand side are also renamed.
            reconstructed_decl += f" = {self.visit(ctx.expression())}"
        
        return reconstructed_decl + ";"

    # --- FIX FOR BUG 2: Add visitArguments to rename function call arguments ---
    def visitArguments(self, ctx: MiniCParser.ArgumentsContext):
        # We must explicitly visit each expression within the arguments to
        # ensure that variables passed as arguments are renamed.
        arg_texts = [self.visit(expr) for expr in ctx.expression()]
        return ", ".join(arg_texts)
        
    def visitPrimaryExpression(self, ctx: MiniCParser.PrimaryExpressionContext):
        if ctx.IDENTIFIER():
            original_name = ctx.IDENTIFIER().getText()
            return self.get_new_name(original_name)
        # Fall back to the parent (Reconstructor) for literals, parens, etc.
        return super().visitPrimaryExpression(ctx)

    # --- Other Renaming Methods (Unchanged but necessary) ---
    def visitFunctionDeclaration(self, ctx: MiniCParser.FunctionDeclarationContext):
        func_type = self.visit(ctx.typeSpecifier())
        original_name = ctx.IDENTIFIER().getText()
        new_func_name = self.get_new_name(original_name)
        
        self.current_scope = original_name 
        
        params = self.visit(ctx.parameters()) if ctx.parameters() else ""
        body = self.visit(ctx.block())
        
        self.current_scope = None
        return f"{func_type} {new_func_name}({params}) {body}"

    def visitParameter(self, ctx: MiniCParser.ParameterContext):
        param_type = self.visit(ctx.typeSpecifier())
        new_param_name = self.get_new_name(ctx.IDENTIFIER().getText())
        return f"{param_type} {new_param_name}"

    def visitFunctionCall(self, ctx: MiniCParser.FunctionCallContext):
        original_name = ctx.IDENTIFIER().getText()
        new_func_name = self.get_new_name(original_name)
        # This call will now correctly trigger our new visitArguments method
        args = self.visit(ctx.arguments()) if ctx.arguments() else ""
        return f"{new_func_name}({args})"