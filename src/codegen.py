from tokens import *
from lexer import Lexer
from parser import Parser

class CodeGen:
    def __init__(self, ast: Program, includeLibs=True):
        self.ast = ast
        self.lines = []
        self.indent = 0
        self.includeLibs = includeLibs
    
    def emit(self, s=''):
        self.lines.append("\t" * self.indent + s)
    
    def gen(self, libs=[]):
        self.ast.cpackages = list(dict.fromkeys(self.ast.cpackages))
        self.ast.cimports = list(dict.fromkeys(self.ast.cimports))
        if self.includeLibs:
            libsDefault = ['stdio', 'stdlib', 'stdbool']
            libsDefault.extend(libs)

            for lib in libsDefault:
                self.emit(f"#include <{lib}.h>")
            
            for cp in self.ast.cpackages:
                self.emit(f'#include "{cp.name}"')
            
            for ci in self.ast.cimports:
                self.emit(f'#include "{ci.name}"')
        
        for p in self.ast.packages:
            self.genPackage(p)
        
        for i in self.ast.imports:
            self.genImport(i)

        self.emit("\n")
        for fn in self.ast.funcs:
            self.genFunction(fn)
        
        return "\n".join(self.lines)
    
    def genPackage(self, p: Package):
        cg = CodeGen(p.ast, includeLibs=False)
        code = cg.gen()
        self.lines.append(code)
    
    def genImport(self, i: Import):
        cg = CodeGen(i.ast, includeLibs=False)
        code = cg.gen()
        self.lines.append(code)

    def genFunction(self, fn: Function):
        rettype = self.mapType(fn.rettype)
        params = ", ".join(f"{self.mapType(p.typ)} {p.name}" for p in fn.params)
        self.emit(f"{rettype} {fn.name}({params}) {{")
        self.indent += 1

        for stmt in fn.body:
            self.genStmt(stmt)
        
        if fn.name == "main":
            self.emit()
            self.emit('return 0;')

        self.indent -= 1
        self.emit('}')
        self.emit()
    
    def mapType(self, t):
        return {
            TokenType.VOID   : "void",
            TokenType.INT    : "int",
            TokenType.FLOAT  : "float",
            TokenType.BOOL   : "bool",
            TokenType.STR    : "char*",
            
            TokenType.VOIDA  : "void*",
            TokenType.INTA   : "int*",
            TokenType.FLOATA : "float*",
            TokenType.BOOLA  : "bool*",
            TokenType.STRA   : "char**",
        }[t]
    
    def genStmt(self, stmt):
        if isinstance(stmt, Var):
            typ = self.mapType(stmt.typ)
            name = stmt.name
            if stmt.value:
                value = self.genExpr(stmt.value)
                self.emit(f'{typ} {name} = {value};')
            else:
                self.emit(f'{typ} {name};')

        elif isinstance(stmt, Assign):
            self.emit(f"{stmt.name} = {self.genExpr(stmt.value)};")
        
        elif isinstance(stmt, Return):
            if stmt.value:
                self.emit(f"return {self.genExpr(stmt.value)};")
            else:
                self.emit("return;")
        
        elif isinstance(stmt, Print):
            if isinstance(stmt.expr, Literal) and stmt.expr.typ == TokenType.STR:
                safe = stmt.expr.value.replace("%", "%%")
                self.emit(f'printf("{safe}");')
            if isinstance(stmt.expr, Id):
                self.emit(f'printf("%d", &{stmt.expr.var});')
            else:
                self.emit(f'printf("{self.printPH(stmt.expr.typ)}", {self.genExpr(stmt.expr)});')
        
        elif isinstance(stmt, Call):
            self.emit(f"{self.genExpr(stmt)};")

        elif isinstance(stmt, If):
            self.emit(f'if {self.genExpr(stmt.cond)} {{')
            self.indent += 1
            for s in stmt.body:
                self.genStmt(s)
            self.indent -= 1
            if stmt.elsebody:
                self.emit('} else {')
                self.indent += 1
                for s in stmt.elsebody:
                    self.genStmt(s)
                self.indent -= 1
            self.emit('}')
        
        elif isinstance(stmt, While):
            self.emit(f'while {self.genExpr(stmt.cond)} {{')
            self.indent += 1
            for s in stmt.body:
                self.genStmt(s)
            self.indent -= 1
            self.emit('}')
        
        # elif isinstance(stmt, For):
        #     self.emit(f'for (int {stmt.var} = {stmt.start}; {stmt.var} < {stmt.stop}; i += {stmt.step}) {{')
        #     self.indent += 1
        #     for s in stmt.body:
        #         self.genStmt(s)
        #     self.indent -= 1
        #     self.emit('}')
        
        else:
            raise Exception(f"Unknown statement: {stmt}")
        
    def genExpr(self, expr):
        if isinstance(expr, Literal):
            if expr.typ == TokenType.STR:
                return f'"{expr.value}"'
            return expr.value
        
        elif isinstance(expr, Identifier):
            return expr.name
        
        elif isinstance(expr, Binary):
            return f"({self.genExpr(expr.left)} {self.op(expr.op)} {self.genExpr(expr.right)})"
        
        elif isinstance(expr, Call):
            args = ", ".join(self.genExpr(a) for a in expr.args)
            return f"{expr.name}({args})"
        
        elif isinstance(expr, Id):
            return f"&{expr.var}"

        raise Exception(f"Unknown expression: {expr}")
    
    def op(self, t):
        return {
            TokenType.PLUS      : "+",
            TokenType.MINUS     : "-",
            TokenType.ASTERISK  : "*",
            TokenType.DASTERISK : "**",
            TokenType.SLASH     : "/",
            TokenType.MOD       : "%",
            TokenType.G         : ">",
            TokenType.S         : "<",
            TokenType.GE        : ">=",
            TokenType.SE        : "<=",
            TokenType.EE        : "==",
            TokenType.NE        : "!=",
        }[t]
    
    def printPH(self, t):
        return {
            TokenType.INT    : "%d",
            TokenType.FLOAT  : "%f",
            TokenType.STR    : "%s",
            TokenType.BOOL   : "%d",

            TokenType.INTA   : "%d",
            TokenType.FLOATA : "%d",
            TokenType.STRA   : "%d",
            TokenType.BOOLA  : "%d",
        }[t]