from antlr_generated.MiniCVisitor import MiniCVisitor
from antlr_generated.MiniCParser import MiniCParser

class Reconstructor(MiniCVisitor):
    def visitChildren(self, node):
        results = [self.visit(child) for child in node.getChildren()]
        results = [res for res in results if res is not None]
        # Default join with spaces, overridden by specific methods
        return " ".join(results)

    def visitProgram(self, ctx:MiniCParser.ProgramContext):
        return "\n\n".join(self.visit(decl) for decl in ctx.declaration())

    def visitFunctionDeclaration(self, ctx:MiniCParser.FunctionDeclarationContext):
        func_type = self.visit(ctx.typeSpecifier())
        func_name = ctx.IDENTIFIER().getText()
        params = self.visit(ctx.parameters()) if ctx.parameters() else ""
        body = self.visit(ctx.block())
        return f"{func_type} {func_name}({params}) {body}"

    def visitParameters(self, ctx:MiniCParser.ParametersContext):
        return ", ".join(self.visit(p) for p in ctx.parameter())
        
    def visitParameter(self, ctx:MiniCParser.ParameterContext):
        return f"{self.visit(ctx.typeSpecifier())} {ctx.IDENTIFIER().getText()}"

    def visitBlock(self, ctx:MiniCParser.BlockContext):
        indent_level = 1
        indent = "    " * indent_level
        stmts = [indent + self.visit(stmt) for stmt in ctx.statement()]
        body = "{{\n{0}\n{1}}}".format("\n".join(stmts), "    " * (indent_level - 1))
        return body

    def visitVariableDeclaration(self, ctx:MiniCParser.VariableDeclarationContext):
        text = f"{self.visit(ctx.typeSpecifier())} {ctx.IDENTIFIER().getText()}"
        if ctx.expression():
            text += f" = {self.visit(ctx.expression())}"
        return text + ";"

    def visitExpressionStatement(self, ctx:MiniCParser.ExpressionStatementContext):
        return self.visit(ctx.expression()) + ";"
    
    def visitIfStatement(self, ctx:MiniCParser.IfStatementContext):
        condition = self.visit(ctx.expression())
        then_stmt = self.visit(ctx.statement(0))
        if_str = f"if ({condition}) {then_stmt}"
        if ctx.ELSE():
            else_stmt = self.visit(ctx.statement(1))
            if_str += f" else {else_stmt}"
        return if_str
        
    def visitWhileStatement(self, ctx:MiniCParser.WhileStatementContext):
        return f"while ({self.visit(ctx.expression())}) {self.visit(ctx.statement())}"

    def visitReturnStatement(self, ctx:MiniCParser.ReturnStatementContext):
        expr = self.visit(ctx.expression()) if ctx.expression() else ""
        return f"return {expr};"

    # --- FULL EXPRESSION RECONSTRUCTION ---
    def reconstruct_binary_expression(self, ctx, operator_func):
        if len(ctx.children) > 1:
            # Assumes structure: left op right
            left = self.visit(ctx.getChild(0))
            op = ctx.getChild(1).getText()
            right = self.visit(ctx.getChild(2))
            return f"{left} {op} {right}"
        return self.visitChildren(ctx)

    def visitAssignmentExpression(self, ctx:MiniCParser.AssignmentExpressionContext):
        return self.reconstruct_binary_expression(ctx, lambda: ctx.ASSIGN())

    def visitEqualityExpression(self, ctx:MiniCParser.EqualityExpressionContext):
        return self.reconstruct_binary_expression(ctx, lambda: ctx.EQ() or ctx.NEQ())
        
    def visitRelationalExpression(self, ctx:MiniCParser.RelationalExpressionContext):
        return self.reconstruct_binary_expression(ctx, lambda: ctx.LT() or ctx.LTE() or ctx.GT() or ctx.GTE())

    def visitAdditiveExpression(self, ctx:MiniCParser.AdditiveExpressionContext):
        return self.reconstruct_binary_expression(ctx, lambda: ctx.PLUS() or ctx.MINUS())
        
    def visitMultiplicativeExpression(self, ctx:MiniCParser.MultiplicativeExpressionContext):
        return self.reconstruct_binary_expression(ctx, lambda: ctx.MUL() or ctx.DIV() or ctx.MOD())

    def visitUnaryExpression(self, ctx:MiniCParser.UnaryExpressionContext):
        if ctx.primaryExpression() is None:
            op = ctx.getChild(0).getText()
            # Note: No space for unary operators
            return f"{op}{self.visit(ctx.unaryExpression())}"
        return self.visitChildren(ctx)
    
    def visitPrimaryExpression(self, ctx:MiniCParser.PrimaryExpressionContext):
        if ctx.LPAREN():
            return f"({self.visit(ctx.expression())})"
        # For simple identifiers or constants, getText is sufficient
        return ctx.getText()

    def visitFunctionCall(self, ctx:MiniCParser.FunctionCallContext):
        args = self.visit(ctx.arguments()) if ctx.arguments() else ""
        return f"{ctx.IDENTIFIER().getText()}({args})"

    def visitArguments(self, ctx:MiniCParser.ArgumentsContext):
        return ", ".join(self.visit(expr) for expr in ctx.expression())
        
    def visitTypeSpecifier(self, ctx:MiniCParser.TypeSpecifierContext):
        return ctx.getText()