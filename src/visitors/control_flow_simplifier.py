from antlr_generated.MiniCParser import MiniCParser
from .dead_code_eliminator import DeadCodeEliminator

class ControlFlowSimplifier(DeadCodeEliminator):
    def __init__(self, analysis_scopes):
        super().__init__(analysis_scopes)

    def visitWhileStatement(self, ctx:MiniCParser.WhileStatementContext):
        control_var_name = None
        
        # --- 1. Robust AST-based Pattern Identification ---
        try:
            # We expect the structure: while(expression) where expression is relationalExpression
            rel_expr = ctx.expression().assignmentExpression().logicalOrExpression().logicalAndExpression().equalityExpression().relationalExpression()
            
            # We expect: left_operand OPERATOR right_operand
            if len(rel_expr.children) == 3:
                left_operand_node = rel_expr.getChild(0)
                right_operand_node = rel_expr.getChild(2)

                # Check if one side is an identifier and the other is the number 0
                if left_operand_node.getText().isidentifier() and right_operand_node.getText() == "0":
                    control_var_name = left_operand_node.getText()
                elif right_operand_node.getText().isidentifier() and left_operand_node.getText() == "0":
                    control_var_name = right_operand_node.getText()
        except AttributeError:
            # The tree structure didn't match our expectation, so it's not the pattern.
            return super().visitWhileStatement(ctx)

        body_is_block = isinstance(ctx.statement(), MiniCParser.BlockContext)

        if not (control_var_name and body_is_block):
            return super().visitWhileStatement(ctx)

        print(f"INFO: Detected state machine with control variable '{control_var_name}'. Simulating...")

        try:
            current_state = 1 
            final_statements = []
            
            for _ in range(10): # Safety break
                if_stmt = self.find_if_for_state(ctx.statement(), control_var_name, current_state)
                if not if_stmt: break

                body_block = if_stmt.statement(0)
                next_state = -1

                for stmt in body_block.statement():
                    update = self.get_state_update(stmt, control_var_name)
                    if update is not None:
                        next_state = update
                    else:
                        final_statements.append(stmt)
                
                if next_state is None or next_state <= 0: break
                
                if next_state != -1:
                    current_state = next_state
                else: break
            
            if not final_statements:
                 print(f"WARN: State machine simulation produced no statements. Reverting.")
                 return super().visitWhileStatement(ctx)

            print(f"INFO: Successfully linearized state machine. Replacing loop.")
            
            # Add an extra newline for better spacing.
            return "\n".join(self.visit(stmt) for stmt in final_statements) + "\n"

        except Exception as e:
            import traceback
            traceback.print_exc()
            print(f"WARN: State machine analysis failed: {e}. Reverting.")
            return super().visitWhileStatement(ctx)

    def find_if_for_state(self, block_ctx, var_name, state_value):
        if not hasattr(block_ctx, 'statement'): return None

        for stmt in block_ctx.statement():
            if isinstance(stmt.getChild(0), MiniCParser.IfStatementContext):
                if_stmt = stmt.getChild(0)
                
                cond_text = if_stmt.expression().getText()
                if cond_text == f"{var_name}=={state_value}":
                    return if_stmt
                
                if if_stmt.ELSE() and if_stmt.statement(1):
                    found = self.find_if_for_state(if_stmt.statement(1), var_name, state_value)
                    if found: return found
        return None

    def get_state_update(self, stmt_ctx, var_name):
        try:
            assign_expr = stmt_ctx.expressionStatement().expression().assignmentExpression()
            if assign_expr.ASSIGN() and assign_expr.logicalOrExpression().getText() == var_name:
                return int(assign_expr.assignmentExpression().getText())
        except (AttributeError, ValueError):
            return None
        return None