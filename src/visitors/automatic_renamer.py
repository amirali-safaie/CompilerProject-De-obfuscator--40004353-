from collections import defaultdict
from antlr_generated.MiniCParser import MiniCParser
from antlr_generated.MiniCVisitor import MiniCVisitor
from .dead_code_eliminator import DeadCodeEliminator

class AutomaticRenamer(DeadCodeEliminator):
    def __init__(self, analysis_scopes):
        super().__init__(analysis_scopes)
        self.function_map = {}
        self.variable_maps = defaultdict(dict)
        self.func_counter = 0
        self.variable_counters = defaultdict(lambda: defaultdict(int))

    # --- MISSING HELPER METHODS (NOW ADDED) ---
    def get_new_var_name(self, scope, type_str):
        """Generates a new indexed variable name like 'int_var_1'."""
        self.variable_counters[scope][type_str] += 1
        count = self.variable_counters[scope][type_str]
        return f"{type_str}_var_{count}"

    def get_new_func_name(self):
        """Generates a new indexed function name like 'func_1'."""
        self.func_counter += 1
        return f"func_{self.func_counter}"

    # --- Map Building ---
    def build_rename_maps(self, tree):
        map_builder = MapBuilderVisitor(self)
        map_builder.visit(tree)

    # --- Overridden Visitor Methods ---
    def visitFunctionDeclaration(self, ctx: MiniCParser.FunctionDeclarationContext):
        original_name = ctx.IDENTIFIER().getText()
        self.current_scope = original_name
        
        new_name = self.function_map.get(original_name, original_name)
        func_type = self.visit(ctx.typeSpecifier())
        params = self.visit(ctx.parameters()) if ctx.parameters() else ""
        body = self.visit(ctx.block())
        
        self.current_scope = None
        return f"{func_type} {new_name}({params}) {body}"

    def visitVariableDeclaration(self, ctx: MiniCParser.VariableDeclarationContext):
        var_name = ctx.IDENTIFIER().getText()
        if self.current_scope and var_name in self.analysis_scopes.get(self.current_scope, {}):
            symbol = self.analysis_scopes[self.current_scope][var_name]
            if not symbol.is_read:
                print(f"INFO: Removing unused variable '{var_name}' in function '{self.current_scope}'.")
                return ""

        new_name = self.variable_maps[self.current_scope].get(var_name, var_name)
        var_type = self.visit(ctx.typeSpecifier())
        expr_text = f" = {self.visit(ctx.expression())}" if ctx.expression() else ""
        return f"{var_type} {new_name}{expr_text};"

    def visitParameter(self, ctx: MiniCParser.ParameterContext):
        original_name = ctx.IDENTIFIER().getText()
        new_name = self.variable_maps[self.current_scope].get(original_name, original_name)
        return f"{self.visit(ctx.typeSpecifier())} {new_name}"

    def visitFunctionCall(self, ctx: MiniCParser.FunctionCallContext):
        original_name = ctx.IDENTIFIER().getText()
        new_name = self.function_map.get(original_name, original_name)
        args = self.visit(ctx.arguments()) if ctx.arguments() else ""
        return f"{new_name}({args})"

    def visitArguments(self, ctx: MiniCParser.ArgumentsContext):
        return ", ".join(self.visit(expr) for expr in ctx.expression())

    def visitPrimaryExpression(self, ctx: MiniCParser.PrimaryExpressionContext):
        if ctx.IDENTIFIER():
            original_name = ctx.IDENTIFIER().getText()
            if self.current_scope and original_name in self.variable_maps.get(self.current_scope, {}):
                return self.variable_maps[self.current_scope][original_name]
            if original_name in self.function_map:
                return self.function_map[original_name]
            return original_name
        return super().visitPrimaryExpression(ctx)

    def visitAssignmentExpression(self, ctx:MiniCParser.AssignmentExpressionContext):
         if len(ctx.children) > 1:
            left = self.visit(ctx.getChild(0))
            right = self.visit(ctx.getChild(2))
            return f"{left} = {right}"
         return self.visitChildren(ctx)

# Helper visitor to build the renaming maps
class MapBuilderVisitor(MiniCVisitor):
    def __init__(self, renamer_instance):
        self.renamer = renamer_instance
        self.current_scope = None

    def visitFunctionDeclaration(self, ctx: MiniCParser.FunctionDeclarationContext):
        original_name = ctx.IDENTIFIER().getText()
        self.current_scope = original_name
        
        if original_name != 'main':
            new_name = self.renamer.get_new_func_name()
            self.renamer.function_map[original_name] = new_name
        
        self.visitChildren(ctx)
        self.current_scope = None

    def visitVariableDeclaration(self, ctx: MiniCParser.VariableDeclarationContext):
        original_name = ctx.IDENTIFIER().getText()
        var_type = ctx.typeSpecifier().getText()
        new_name = self.renamer.get_new_var_name(self.current_scope, var_type)
        self.renamer.variable_maps[self.current_scope][original_name] = new_name

    def visitParameter(self, ctx: MiniCParser.ParameterContext):
        original_name = ctx.IDENTIFIER().getText()
        var_type = ctx.typeSpecifier().getText()
        new_name = f"{var_type}_param_{len(self.renamer.variable_maps[self.current_scope]) + 1}"
        self.renamer.variable_maps[self.current_scope][original_name] = new_name