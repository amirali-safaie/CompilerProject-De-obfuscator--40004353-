from antlr_generated.MiniCParser import MiniCParser
from .dead_code_eliminator import DeadCodeEliminator

class ConstantFolder(DeadCodeEliminator):
    def __init__(self, analysis_scopes):
        super().__init__(analysis_scopes)
    
    # --- Constant Propagation ---
    def visitPrimaryExpression(self, ctx: MiniCParser.PrimaryExpressionContext):
        if ctx.IDENTIFIER():
            var_name = ctx.IDENTIFIER().getText()
            if self.current_scope and var_name in self.analysis_scopes.get(self.current_scope, {}):
                symbol = self.analysis_scopes[self.current_scope][var_name]
                if symbol.constant_value is not None:
                    print(f"INFO: Propagating constant value for '{var_name}' = {symbol.constant_value}")
                    return str(symbol.constant_value)
        
        return super().visitPrimaryExpression(ctx)

    # --- Constant Folding ---
    def visitAdditiveExpression(self, ctx: MiniCParser.AdditiveExpressionContext):
        simplified_text = super().visitAdditiveExpression(ctx)
        try:
            # Using eval is simple for this project, but unsafe for production code.
            result = eval(simplified_text)
            # Only fold if the result is an integer (to avoid float results etc.)
            if isinstance(result, int):
                print(f"INFO: Folding constant expression '{simplified_text}' to '{result}'")
                return str(result)
        except Exception:
            pass # Not a foldable constant expression
        return simplified_text
    
    def visitMultiplicativeExpression(self, ctx:MiniCParser.MultiplicativeExpressionContext):
        reconstructed_text = super().visitMultiplicativeExpression(ctx)
        try:
            result = eval(reconstructed_text)
            if isinstance(result, int):
                print(f"INFO: Folding constant expression '{reconstructed_text}' to '{result}'")
                return str(result)
        except Exception:
            pass
        return reconstructed_text