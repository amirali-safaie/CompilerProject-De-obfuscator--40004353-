from collections import defaultdict
from antlr_generated.MiniCParser import MiniCParser
from antlr_generated.MiniCVisitor import MiniCVisitor

class Symbol:
    def __init__(self, name):
        self.name = name
        self.is_written = False
        self.is_read = False

class AnalysisVisitor(MiniCVisitor):
    def __init__(self):
        self.scopes = defaultdict(dict)
        self.current_scope = None

    def visitFunctionDeclaration(self, ctx:MiniCParser.FunctionDeclarationContext):
        self.current_scope = ctx.IDENTIFIER().getText()
        if ctx.parameters():
            for param in ctx.parameters().parameter():
                param_name = param.IDENTIFIER().getText()
                symbol = Symbol(param_name)
                symbol.is_written = True
                self.scopes[self.current_scope][param_name] = symbol
        
        self.visit(ctx.block())
        self.current_scope = None

    def visitVariableDeclaration(self, ctx:MiniCParser.VariableDeclarationContext):
        var_name = ctx.IDENTIFIER().getText()
        if var_name not in self.scopes[self.current_scope]:
            self.scopes[self.current_scope][var_name] = Symbol(var_name)
        
        if ctx.expression():
            self.scopes[self.current_scope][var_name].is_written = True
            self.visit(ctx.expression())

    def visitAssignmentExpression(self, ctx:MiniCParser.AssignmentExpressionContext):
        if ctx.ASSIGN():
            var_name = ctx.logicalOrExpression().getText()
            if self.current_scope and var_name in self.scopes[self.current_scope]:
                self.scopes[self.current_scope][var_name].is_written = True
            
            self.visit(ctx.assignmentExpression())
        else:
             self.visitChildren(ctx)

    def visitArguments(self, ctx: MiniCParser.ArgumentsContext):
        return self.visitChildren(ctx)

    def visitPrimaryExpression(self, ctx:MiniCParser.PrimaryExpressionContext):
        if ctx.IDENTIFIER():
            var_name = ctx.IDENTIFIER().getText()
            if self.current_scope and var_name in self.scopes[self.current_scope]:
                self.scopes[self.current_scope][var_name].is_read = True
        
        self.visitChildren(ctx)