from collections import defaultdict
from antlr_generated.MiniCParser import MiniCParser
from antlr_generated.MiniCVisitor import MiniCVisitor

class Symbol:
    def __init__(self, name):
        self.name = name
        self.is_written = False
        self.is_read = False

# This visitor walks the AST to find out how each variable is used.
class AnalysisVisitor(MiniCVisitor):
    def __init__(self):
        # We will store symbols per function scope
        # E.g., {'fxz': {'x1': Symbol, 'x2': Symbol}, 'main': {'var1': Symbol}}
        self.scopes = defaultdict(dict)
        self.current_scope = None

    def visitFunctionDeclaration(self, ctx:MiniCParser.FunctionDeclarationContext):
        self.current_scope = ctx.IDENTIFIER().getText()
        # Add parameters to the scope; they are considered "written" to by the caller
        if ctx.parameters():
            for param in ctx.parameters().parameter():
                param_name = param.IDENTIFIER().getText()
                symbol = Symbol(param_name)
                symbol.is_written = True
                self.scopes[self.current_scope][param_name] = symbol
        
        self.visitChildren(ctx)
        self.current_scope = None # Exit scope

    def visitVariableDeclaration(self, ctx:MiniCParser.VariableDeclarationContext):
        var_name = ctx.IDENTIFIER().getText()
        if var_name not in self.scopes[self.current_scope]:
            self.scopes[self.current_scope][var_name] = Symbol(var_name)
        
        # If the declaration has an assignment (e.g., int x = 5;), it's a write.
        if ctx.expression():
            self.scopes[self.current_scope][var_name].is_written = True
            # We must also visit the expression in case it reads other variables
            self.visit(ctx.expression())
    
    def visitAssignmentExpression(self, ctx:MiniCParser.AssignmentExpressionContext):
        # In 'x = y', 'x' is written to and 'y' is read from.
        if ctx.ASSIGN():
            # The left side (what's being written to) must be an identifier
            var_name = ctx.logicalOrExpression().getText() # Simplified assumption
            if var_name in self.scopes[self.current_scope]:
                self.scopes[self.current_scope][var_name].is_written = True

            # The right side is being read from
            self.visit(ctx.assignmentExpression())

        return self.visitChildren(ctx)

    def visitPrimaryExpression(self, ctx:MiniCParser.PrimaryExpressionContext):
        # A primary expression can be an identifier, which is a 'read'
        if ctx.IDENTIFIER():
            var_name = ctx.IDENTIFIER().getText()
            if self.current_scope and var_name in self.scopes[self.current_scope]:
                self.scopes[self.current_scope][var_name].is_read = True
        return self.visitChildren(ctx)