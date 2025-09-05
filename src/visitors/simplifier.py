from antlr_generated.MiniCParser import MiniCParser
from .reconstructor import Reconstructor

class Simplifier(Reconstructor):
    
    # Override the visit method for additive expressions with iterative logic.
    def visitAdditiveExpression(self, ctx:MiniCParser.AdditiveExpressionContext):
        # An additive expression is a list of multiplicative expressions separated by + or -
        # e.g., a - b + c - d
        
        # Start with the text of the very first element
        result = [self.visit(ctx.multiplicativeExpression(0))]
        
        # Loop through the rest of the elements and the operators
        for i in range(1, len(ctx.multiplicativeExpression())):
            op_node = ctx.getChild(2 * i - 1) # The operator is at index 1, 3, 5, ...
            right_expr_ctx = ctx.multiplicativeExpression(i)
            
            # --- Check for our simplification pattern ---
            # Is the operator a MINUS and is the right side a negation?
            if op_node.getSymbol().type == MiniCParser.MINUS:
                negated_expr = self.get_negated_expression_from(right_expr_ctx)
                if negated_expr is not None:
                    # Pattern found! Append a PLUS and the simplified expression text.
                    result.append("+")
                    result.append(self.visit(negated_expr))
                    continue # Move to the next part of the expression

            # --- If pattern not found, reconstruct normally ---
            result.append(op_node.getText())
            result.append(self.visit(right_expr_ctx))
            
        return " ".join(result)

    def get_negated_expression_from(self, ctx):
        """
        A helper function to drill down through the AST to find if an expression
        is a negation, like '-x' or '-(y+z)'. Returns the inner expression if found.
        """
        # Path: multiplicative -> unary
        if isinstance(ctx, MiniCParser.MultiplicativeExpressionContext) and len(ctx.unaryExpression()) == 1:
            return self.get_negated_expression_from(ctx.unaryExpression(0))
        
        # Path: unary -> primary -> (expression)
        if isinstance(ctx, MiniCParser.UnaryExpressionContext) and ctx.primaryExpression():
             primary_expr = ctx.primaryExpression()
             if primary_expr.LPAREN(): # It's a parenthesized expression
                 return self.get_negated_expression_from(primary_expr.expression())

        # Path: The actual negation: unary -> MINUS unary
        if isinstance(ctx, MiniCParser.UnaryExpressionContext) and ctx.MINUS():
            return ctx.unaryExpression() # This is the expression that was negated

        # Path through non-branching expression rules
        if hasattr(ctx, 'children') and len(ctx.children) == 1 and hasattr(ctx.getChild(0), 'children'):
             return self.get_negated_expression_from(ctx.getChild(0))

        return None