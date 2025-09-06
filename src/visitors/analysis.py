from collections import defaultdict
from antlr_generated.MiniCParser import MiniCParser
from antlr_generated.MiniCVisitor import MiniCVisitor

class Symbol:
    def __init__(self, name):
        self.name = name
        # True if the variable ever appears on the RHS or otherwise read
        self.is_read = False
        # True if assigned after its declaration (e.g., "x = ...;" later in code)
        self.is_assigned = False
        # True if it has an initializer in the declaration (e.g., "int x = 0;")
        self.is_initialized = False
        # (legacy/compat) kept for completeness; not used by the new elimination rule
        self.is_written = False

class AnalysisVisitor(MiniCVisitor):
    def __init__(self):
        self.scopes = defaultdict(dict)
        self.current_scope = None

    def _ensure_symbol(self, name):
        if name not in self.scopes[self.current_scope]:
            self.scopes[self.current_scope][name] = Symbol(name)
        return self.scopes[self.current_scope][name]

    def visitFunctionDeclaration(self, ctx: MiniCParser.FunctionDeclarationContext):
        self.current_scope = ctx.IDENTIFIER().getText()

        # Parameters: considered "available" but not counted as assigned post-decl.
        if ctx.parameters():
            for param in ctx.parameters().parameter():
                param_name = param.IDENTIFIER().getText()
                sym = self._ensure_symbol(param_name)
                # Parameters are effectively "written" at call-time, but not a post-decl assignment.
                sym.is_written = True

        self.visit(ctx.block())
        self.current_scope = None

    def visitVariableDeclaration(self, ctx: MiniCParser.VariableDeclarationContext):
        var_name = ctx.IDENTIFIER().getText()
        sym = self._ensure_symbol(var_name)

        # Initializer is NOT considered a "post-declaration assignment"
        if ctx.expression():
            sym.is_initialized = True
            sym.is_written = True
            self.visit(ctx.expression())
        return None

    def visitAssignmentExpression(self, ctx: MiniCParser.AssignmentExpressionContext):
        # assignmentExpression
        #   : logicalOrExpression (ASSIGN assignmentExpression)?
        # If ASSIGN exists, LHS target is logicalOrExpression
        if ctx.ASSIGN():
            # NOTE: this assumes LHS is an identifier; if your grammar allows more,
            # consider extracting the IDENTIFIER more robustly from logicalOrExpression.
            lhs_text = ctx.logicalOrExpression().getText()
            if self.current_scope and lhs_text in self.scopes[self.current_scope]:
                sym = self.scopes[self.current_scope][lhs_text]
                sym.is_assigned = True
                sym.is_written = True

            # Visit RHS to collect reads/writes
            self.visit(ctx.assignmentExpression())
        else:
            self.visitChildren(ctx)
        return None

    def visitPrimaryExpression(self, ctx: MiniCParser.PrimaryExpressionContext):
        if ctx.IDENTIFIER():
            name = ctx.IDENTIFIER().getText()
            if self.current_scope and name in self.scopes[self.current_scope]:
                self.scopes[self.current_scope][name].is_read = True
        # Continue traversal for nested expressions / calls / parens
        self.visitChildren(ctx)
        return None

    def visitArguments(self, ctx: MiniCParser.ArgumentsContext):
        return self.visitChildren(ctx)
