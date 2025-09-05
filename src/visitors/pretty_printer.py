from antlr_generated.MiniCParser import MiniCParser
from antlr_generated.MiniCVisitor import MiniCVisitor

# This new PrettyPrinter is designed to work with the grammar from your obfuscator project.
class PrettyPrinter(MiniCVisitor):
    def __init__(self):
        self.indent_level = 0

    def indent(self):
        return "    " * self.indent_level

    # Helper to visit children and join the results
    def visit_join(self, children, separator=""):
        return separator.join(self.visit(child) for child in children)

    def visitProgram(self, ctx:MiniCParser.ProgramContext):
        return self.visit_join(ctx.declaration(), "\n")

    def visitDeclaration(self, ctx:MiniCParser.DeclarationContext):
        return self.visitChildren(ctx)

    def visitVariableDeclaration(self, ctx:MiniCParser.VariableDeclarationContext):
        text = self.visit(ctx.typeSpecifier()) + " " + ctx.IDENTIFIER().getText()
        if ctx.expression():
            text += " = " + self.visit(ctx.expression())
        return text + ";"

    def visitFunctionDeclaration(self, ctx:MiniCParser.FunctionDeclarationContext):
        func_type = self.visit(ctx.typeSpecifier())
        func_name = ctx.IDENTIFIER().getText()
        params = self.visit(ctx.parameters()) if ctx.parameters() else ""
        body = self.visit(ctx.block())
        return f"{func_type} {func_name}({params}) {body}"

    def visitParameters(self, ctx:MiniCParser.ParametersContext):
        return self.visit_join(ctx.parameter(), ", ")

    def visitParameter(self, ctx:MiniCParser.ParameterContext):
        return self.visit(ctx.typeSpecifier()) + " " + ctx.IDENTIFIER().getText()

    def visitBlock(self, ctx:MiniCParser.BlockContext):
        body = "{\n"
        self.indent_level += 1
        for stmt in ctx.statement():
            body += self.indent() + self.visit(stmt) + "\n"
        self.indent_level -= 1
        body += self.indent() + "}"
        return body

    def visitIfStatement(self, ctx:MiniCParser.IfStatementContext):
        condition = self.visit(ctx.expression())
        then_stmt = self.visit(ctx.statement(0))
        if_str = f"if ({condition}) {then_stmt}"
        if ctx.ELSE():
            else_stmt = self.visit(ctx.statement(1))
            if_str += f" else {else_stmt}"
        return if_str
    
    # Generic catch-all for simple rules to just return their text content
    def defaultVisit(self, ctx):
        return ctx.getText()

    # Override for specific rules where getText() is too simple
    def visitExpressionStatement(self, ctx:MiniCParser.ExpressionStatementContext):
        return self.visit(ctx.expression()) + ";"
    
    def visitWhileStatement(self, ctx:MiniCParser.WhileStatementContext):
        return f"while ({self.visit(ctx.expression())}) {self.visit(ctx.statement())}"

    def visitReturnStatement(self, ctx:MiniCParser.ReturnStatementContext):
        return "return " + (self.visit(ctx.expression()) if ctx.expression() else "") + ";"
    
    # All expression rules can fall back to getText() for a simple pretty print
    def visitExpression(self, ctx:MiniCParser.ExpressionContext):
        return self.defaultVisit(ctx)
    
    def visitTypeSpecifier(self, ctx:MiniCParser.TypeSpecifierContext):
        return self.defaultVisit(ctx)