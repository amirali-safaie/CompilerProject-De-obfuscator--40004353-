from collections import defaultdict
from antlr_generated.MiniCParser import MiniCParser
from antlr_generated.MiniCVisitor import MiniCVisitor

class FinalTransformer(MiniCVisitor):
    def __init__(self, analysis_scopes):
        # --- State for All Passes ---
        self.analysis_scopes = analysis_scopes
        self.current_scope = None

        # Whitelist for known functions that should NOT be renamed
        self.KNOWN_FUNCTIONS = {'printf'}

        # Dictionaries to store the name changes
        self.function_map = {}
        self.variable_maps = defaultdict(dict)

        # Counters for generating new names
        self.func_counter = 0
        self.variable_counters = defaultdict(lambda: defaultdict(int))

    # --- Renamer Map Building ---
    def build_rename_maps(self, tree):
        map_builder = MapBuilderVisitor(self)
        map_builder.visit(tree)

    def get_new_var_name(self, scope, type_str):
        self.variable_counters[scope][type_str] += 1
        return f"{type_str}_var_{self.variable_counters[scope][type_str]}"

    def get_new_func_name(self):
        self.func_counter += 1
        return f"func_{self.func_counter}"

    # --- Visitor Methods ---

    # Safety: always return a string from visitChildren
    def visitChildren(self, node):
        results = [self.visit(child) for child in node.getChildren()]
        return " ".join(res for res in results if res is not None)

    def visitProgram(self, ctx: MiniCParser.ProgramContext):
        return "\n\n".join(self.visit(decl) for decl in ctx.declaration())

    def visitFunctionDeclaration(self, ctx: MiniCParser.FunctionDeclarationContext):
        original_name = ctx.IDENTIFIER().getText()
        self.current_scope = original_name
        new_func_name = self.function_map.get(original_name, original_name)
        func_type = self.visit(ctx.typeSpecifier())
        params = self.visit(ctx.parameters()) if ctx.parameters() else ""
        body = self.visit(ctx.block())
        self.current_scope = None
        return f"{func_type} {new_func_name}({params}) {body}"

    def visitBlock(self, ctx: MiniCParser.BlockContext):
        # Block Merging Logic
        final_statements = []
        for stmt in ctx.statement():
            if stmt.block():
                print(f"INFO: Merging a nested block in scope '{self.current_scope}'.")
                final_statements.extend(stmt.block().statement())
            else:
                final_statements.append(stmt)

        indent = "    "
        reconstructed_stmts = [indent + self.visit(s) for s in final_statements]
        # remove accidental empties
        reconstructed_stmts = [s for s in reconstructed_stmts if s and s.strip()]
        return "{{\n{0}\n}}".format("\n".join(reconstructed_stmts))

    def _should_remove_var(self, var_name):
        """
        New rule:
          Remove a variable only if it is NEVER read AND NEVER assigned after declaration.
          (Initializer alone does not count as a post-declaration assignment.)
        """
        if not self.current_scope:
            return False
        symtab = self.analysis_scopes.get(self.current_scope, {})
        sym = symtab.get(var_name)
        if not sym:
            return False
        return (not sym.is_read) and (not sym.is_assigned)

    def visitVariableDeclaration(self, ctx: MiniCParser.VariableDeclarationContext):
        var_name = ctx.IDENTIFIER().getText()

        # Dead Code Elimination (conservative): remove only if never read and never assigned later
        if self._should_remove_var(var_name):
            print(f"INFO: Removing unused variable '{var_name}' in function '{self.current_scope}'.")
            return ""  # skip declaration entirely

        var_type = self.visit(ctx.typeSpecifier())
        new_name = self.variable_maps[self.current_scope].get(var_name, var_name)
        expr_text = f" = {self.visit(ctx.expression())}" if ctx.expression() else ""
        return f"{var_type} {new_name}{expr_text};"

    def visitParameter(self, ctx: MiniCParser.ParameterContext):
        original_name = ctx.IDENTIFIER().getText()
        new_name = self.variable_maps[self.current_scope].get(original_name, original_name)
        return f"{self.visit(ctx.typeSpecifier())} {new_name}"

    def visitPrimaryExpression(self, ctx: MiniCParser.PrimaryExpressionContext):
        if ctx.IDENTIFIER():
            original_name = ctx.IDENTIFIER().getText()
            # variable rename (by scope)
            if self.current_scope and original_name in self.variable_maps.get(self.current_scope, {}):
                return self.variable_maps[self.current_scope][original_name]
            # function rename
            if original_name in self.function_map:
                return self.function_map[original_name]
            return original_name
        elif ctx.LPAREN():
            return f"({self.visit(ctx.expression())})"
        elif ctx.functionCall():
            return self.visit(ctx.functionCall())
        elif ctx.constant():
            return ctx.constant().getText()
        return ""

    def visitFunctionCall(self, ctx: MiniCParser.FunctionCallContext):
        func_name = ctx.getChild(0).getText()
        if func_name in self.function_map:
            func_name = self.function_map[func_name]
        args = self.visit(ctx.arguments()) if ctx.arguments() else ""
        return f"{func_name}({args})"

    def visitArguments(self, ctx: MiniCParser.ArgumentsContext):
        results = [self.visit(expr) for expr in ctx.expression()]
        return ", ".join(res for res in results if res is not None)

    def visitAdditiveExpression(self, ctx: MiniCParser.AdditiveExpressionContext):
        # Expression Simplification: x - (-y) => x + y
        if len(ctx.multiplicativeExpression()) == 1:
            return self.visit(ctx.multiplicativeExpression(0))
        result = [self.visit(ctx.multiplicativeExpression(0))]
        for i in range(1, len(ctx.multiplicativeExpression())):
            op_node = ctx.getChild(2 * i - 1)
            right_expr_ctx = ctx.multiplicativeExpression(i)
            if op_node.getSymbol().type == MiniCParser.MINUS:
                negated_expr = self.get_negated_expression_from(right_expr_ctx)
                if negated_expr is not None:
                    result.append("+")
                    result.append(self.visit(negated_expr))
                    continue
            result.append(op_node.getText())
            result.append(self.visit(right_expr_ctx))
        return " ".join(result)

    def get_negated_expression_from(self, ctx):
        try:
            unary_child = ctx.unaryExpression(0)
            if unary_child and unary_child.MINUS():
                return unary_child.unaryExpression()
        except (AttributeError, IndexError):
            pass
        return None

    def reconstruct_binary_expression(self, ctx):
        if len(ctx.children) > 1:
            left = self.visit(ctx.getChild(0))
            op = ctx.getChild(1).getText()
            right = self.visit(ctx.getChild(2))
            return f"{left} {op} {right}"
        return self.visit(ctx.getChild(0))

    # --- Explicit visit methods ---
    def visitExpression(self, ctx: MiniCParser.ExpressionContext): return self.visit(ctx.assignmentExpression())
    def visitExpressionStatement(self, ctx: MiniCParser.ExpressionStatementContext): return self.visit(ctx.expression()) + ";" if ctx.expression() else ";"
    def visitIfStatement(self, ctx: MiniCParser.IfStatementContext):
        cond = self.visit(ctx.expression())
        then_stmt = self.visit(ctx.statement(0))
        else_str = f" else {self.visit(ctx.statement(1))}" if ctx.ELSE() else ""
        return f"if ({cond}) {then_stmt}{else_str}"
    def visitWhileStatement(self, ctx: MiniCParser.WhileStatementContext): return f"while ({self.visit(ctx.expression())}) {self.visit(ctx.statement())}"
    def visitReturnStatement(self, ctx: MiniCParser.ReturnStatementContext): return f"return {self.visit(ctx.expression()) if ctx.expression() else ''};"
    def visitAssignmentExpression(self, ctx: MiniCParser.AssignmentExpressionContext): return self.reconstruct_binary_expression(ctx)
    def visitEqualityExpression(self, ctx: MiniCParser.EqualityExpressionContext): return self.reconstruct_binary_expression(ctx)
    def visitRelationalExpression(self, ctx: MiniCParser.RelationalExpressionContext): return self.reconstruct_binary_expression(ctx)
    def visitMultiplicativeExpression(self, ctx: MiniCParser.MultiplicativeExpressionContext): return self.reconstruct_binary_expression(ctx)
    def visitTypeSpecifier(self, ctx: MiniCParser.TypeSpecifierContext): return ctx.getText()
    def visitParameters(self, ctx: MiniCParser.ParametersContext): return ", ".join(self.visit(p) for p in ctx.parameter())

# Helper visitor to build the renaming maps
class MapBuilderVisitor(MiniCVisitor):
    def __init__(self, owner):
        self.owner = owner
        self.current_scope = None

    def visitFunctionDeclaration(self, ctx):
        self.current_scope = ctx.IDENTIFIER().getText()
        if self.current_scope != 'main' and self.current_scope not in self.owner.KNOWN_FUNCTIONS:
            if self.current_scope not in self.owner.function_map:  # only once
                self.owner.function_map[self.current_scope] = self.owner.get_new_func_name()
        self.visitChildren(ctx)
        self.current_scope = None

    def visitVariableDeclaration(self, ctx):
        name = ctx.IDENTIFIER().getText()
        vtype = ctx.typeSpecifier().getText()
        if name not in self.owner.variable_maps[self.current_scope]:
            self.owner.variable_maps[self.current_scope][name] = self.owner.get_new_var_name(self.current_scope, vtype)

    def visitParameter(self, ctx):
        name = ctx.IDENTIFIER().getText()
        vtype = ctx.typeSpecifier().getText()
        if name not in self.owner.variable_maps[self.current_scope]:
            count = len(self.owner.variable_maps[self.current_scope]) + 1
            self.owner.variable_maps[self.current_scope][name] = f"{vtype}_param_{count}"
