from antlr_generated.MiniCParser import MiniCParser
from .reconstructor import Reconstructor

class Simplifier(Reconstructor):
    
    # This is our single override for the simplification logic.
    def visitAdditiveExpression(self, ctx:MiniCParser.AdditiveExpressionContext):
        # We only care about expressions with an operator, e.g., 'a + b'
        if len(ctx.children) > 2:
            op_token = ctx.getChild(1) # The operator is always the second child

            # Check for the pattern: ... - ...
            if op_token.getSymbol().type == MiniCParser.MINUS:
                right_expr_ctx = ctx.getChild(2) # The expression on the right

                # Now, we need to check if this right-side expression is a negation.
                # A negation looks like: unaryExpression -> MINUS unaryExpression
                # The parentheses add a 'primaryExpression' layer.
                # The full path is: multiplicative -> unary -> primary -> expression -> ... -> unary(negation)
                
                # Let's define a helper to find the negation
                def get_negated_expression(sub_ctx):
                    # Drill down through layers that don't change the value
                    if isinstance(sub_ctx, MiniCParser.MultiplicativeExpressionContext) and len(sub_ctx.children) == 1:
                        return get_negated_expression(sub_ctx.getChild(0))
                    if isinstance(sub_ctx, MiniCParser.UnaryExpressionContext) and len(sub_ctx.children) == 1:
                        return get_negated_expression(sub_ctx.getChild(0))
                    if isinstance(sub_ctx, MiniCParser.PrimaryExpressionContext) and sub_ctx.LPAREN():
                        return get_negated_expression(sub_ctx.expression())
                    if isinstance(sub_ctx, (MiniCParser.ExpressionContext, MiniCParser.AssignmentExpressionContext, MiniCParser.LogicalOrExpressionContext, MiniCParser.LogicalAndExpressionContext, MiniCParser.EqualityExpressionContext, MiniCParser.RelationalExpressionContext, MiniCParser.AdditiveExpressionContext)):
                         if len(sub_ctx.children) == 1:
                            return get_negated_expression(sub_ctx.getChild(0))
                    
                    # This is the base case: we found the negation
                    if isinstance(sub_ctx, MiniCParser.UnaryExpressionContext) and sub_ctx.MINUS():
                        return sub_ctx.unaryExpression() # Return the part that was being negated
                    
                    return None

                negated_expr = get_negated_expression(right_expr_ctx)

                if negated_expr is not None:
                    # We found the pattern! Rebuild the string with a '+'
                    left_text = self.visit(ctx.getChild(0))
                    negated_text = self.visit(negated_expr)
                    return f"{left_text} + {negated_text}"

        # If we don't find the pattern, fall back to the parent Reconstructor's logic
        return super().visitAdditiveExpression(ctx)