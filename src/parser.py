import os, sys, re
from tokens import *
from lexer import Lexer
from mathFuncs import functions

def root():
    if getattr(sys, "frozen", False):
        return sys._MEIPASS
    else:
        return os.path.dirname(__file__)

class Parser:
    def __init__(self, lexer: Lexer):
        self.lex = lexer
        self.cur = lexer.next()
        self.scopes = []
        self.funcs = {}
        self.cpackages = []
        self.cimports = []
        functions(self.funcs)
    
    def pushScope(self):
        self.scopes.append({})

    def popScope(self):
        self.scopes.pop()

    def declare(self, name, typ):
        if name in self.scopes[-1]:
            raise Exception(f"Redeclaration of '{name}'")
        self.scopes[-1][name] = typ

    def lookup(self, name):
        for scope in reversed(self.scopes):
            if name in scope:
                return scope[name]
        raise Exception(f"Undefined variable: {name}")
    
    def eat(self, t):
        if self.cur.type != t: raise Exception(f"Expected {t}, got {self.cur.type}.")
        self.cur = self.lex.next()
    
    def promote(self, a, b):
        if TokenType.FLOAT in (a, b):
            return TokenType.FLOAT
        return TokenType.INT

    def parse(self) -> Program:
        self.pushScope()
        cpackages = []
        packages = []
        imports = []
        cimports = []
        funcs = []

        while self.cur.type != TokenType.EOF:
            if self.cur.type == TokenType.PACKAGE:
                packages.append(self.parsePackage())
            elif self.cur.type == TokenType.CPACKAGE:
                cpackages.append(self.parseCPackage())
            elif self.cur.type == TokenType.IMPORT:
                imports.append(self.parseImport())
            elif self.cur.type == TokenType.CIMPORT:
                cimports.append(self.parseCImport())
            else:
                funcs.append(self.parseFunction())

        self.popScope()
        
        cpackages.extend(self.cpackages)
        cimports.extend(self.cimports)

        seen = set()
        pmerged = []
        for p in cpackages:
            if p.name not in seen:
                seen.add(p.name)
                pmerged.append(p)

        seen = set()
        imerged = []
        for p in cimports:
            if p.name not in seen:
                seen.add(p.name)
                imerged.append(p)

        return Program(packages, imports, pmerged, imerged, funcs)
    
    def parseFunction(self) -> Function:
        self.eat(TokenType.FN)
        
        if self.cur.value == 'main':
            rettype = TokenType.INT
        else:
            rettype = self.cur.type
            self.eat(rettype)

        name = self.cur.value
        self.eat(TokenType.IDENT)

        self.funcs[name] = rettype

        self.eat(TokenType.LPARA)

        params = []
        self.pushScope()
        if self.cur.type != TokenType.RPARA:
            while True:
                typ = self.cur.type
                self.eat(typ)

                pname = self.cur.value
                self.eat(TokenType.IDENT)

                params.append(Parameter(typ, pname))
                self.declare(pname, typ)

                if self.cur.type != TokenType.COMMA:
                    break
                self.eat(TokenType.COMMA)
        
        self.eat(TokenType.RPARA)
        self.eat(TokenType.LBRACE)

        body = []
        self.pushScope()
        while self.cur.type != TokenType.RBRACE: body.append(self.parseStatement())

        self.popScope()
        self.eat(TokenType.RBRACE)
        self.popScope()

        return Function(name, rettype, params, body)
    
    def parseStatement(self):
        if self.cur.type in (TokenType.INT,
                             TokenType.FLOAT,
                             TokenType.STR,
                             TokenType.BOOL,
                             TokenType.VOID):
            return self.parseVar()

        if self.cur.type == TokenType.IDENT:
            name = self.cur.value
            self.eat(TokenType.IDENT)

            if self.cur.type == TokenType.LPARA:
                call = self.finishCall(name)
                self.eat(TokenType.SEMI)
                return call
            
            elif self.cur.type == TokenType.EQ:
                self.eat(TokenType.EQ)
                value = self.parseExpr()
                self.eat(TokenType.SEMI)
                return Assign(name, value)

        if self.cur.type == TokenType.RETURN:
            return self.parseReturn()

        if self.cur.type == TokenType.IF:
            return self.parseIf()

        if self.cur.type == TokenType.PRINT:
            return self.parsePrint()
        
        if self.cur.type == TokenType.WHILE:
            return self.parseWhile()
        
        # if self.cur.type == TokenType.FOR:
        #     return self.parseFor()
        
        raise Exception(f"Unknown statement: {self.cur.value}")
    
    def parsePackage(self) -> Package:
        self.eat(TokenType.PACKAGE)
        name = self.cur.value
        self.eat(TokenType.IDENT)

        path = os.path.join(root(), "packages", name + ".pd")

        if not os.path.exists(path):
            raise FileNotFoundError(f"Package '{name}' not found.")
        
        with open(path) as f:
            src = f.read()
        
        lexer = Lexer(src)
        parser = Parser(lexer)
        parser.funcs = self.funcs.copy()
        ast = parser.parse()

        self.funcs.update(parser.funcs)
        self.cpackages.extend(parser.cpackages)

        for fn in parser.funcs:
            if fn == "main":
                raise SyntaxError("main() is not allowed in packages.")
            self.funcs[fn] = parser.funcs[fn]

        return Package(ast)
    
    def parseCPackage(self) -> cPackage:
        self.eat(TokenType.CPACKAGE)
        name = self.cur.value

        if not name.endswith('.h'):
            raise SyntaxError("cPackage must point to a .h file.")
        
        self.eat(TokenType.STR)

        pathHeader = os.path.join(root(), "cpackages", name)
        pathLib = os.path.join(root(), "cpackages", 'lib' + name[:-1] + 'a')
        
        if not os.path.exists(pathHeader):
            raise FileNotFoundError(f"cPackage '{name}' not found.")
        if not os.path.exists(pathLib):
            raise FileNotFoundError(f"cPackage '{'lib' + name[:-1] + 'a'}' not found.")

        with open(pathHeader) as f:
            src = f.read()
        
        prototypes = re.findall(
            r'([A-Za-z_][A-Za-z0-9_\s\*]+?)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)\s*;',
            src
        )

        funcs = {}

        for ret, fname, args in prototypes:
            if fname == "main":
                raise SyntaxError("main() not allowed in cPackages")

            argc = 0
            if args.strip() and args.strip() != "void":
                argc = len([a for a in args.split(",") if a.strip()])

            ret = ret.strip()

            if ret.startswith("void"):
                rettype = TokenType.VOID
            elif ret.startswith("int"):
                rettype = TokenType.INT
            elif ret.startswith("float"):
                rettype = TokenType.FLOAT
            elif ret.startswith("char"):
                rettype = TokenType.STR
            elif ret.startswith("char*"):
                rettype = TokenType.STR
            elif ret.startswith("bool"):
                rettype = TokenType.BOOL
            else:
                raise Exception(f"Unsupported return type: {ret}")

            funcs[fname] = (rettype, argc)
            self.funcs[fname] = rettype
        
        pkg = cPackage(name, funcs)
        self.cpackages.append(pkg)
        return pkg
    
    def parseImport(self) -> Import:
        self.eat(TokenType.IMPORT)
        path = self.cur.value
        self.eat(TokenType.STR)
        self.eat(TokenType.SEMI)

        if not os.path.exists(path):
            raise FileNotFoundError(f"Module '{path}' not found.")
        
        with open(path) as f:
            src = f.read()
        
        lexer = Lexer(src)
        parser = Parser(lexer)
        parser.funcs = self.funcs.copy()
        ast = parser.parse()

        self.cpackages.extend(parser.cpackages)

        for fn in parser.funcs:
            if fn == "main":
                raise SyntaxError("main() is not allowed in imported modules.")
            self.funcs[fn] = parser.funcs[fn]

        return Import(path, ast)

    def parseCImport(self) -> cImport:
        self.eat(TokenType.CIMPORT)

        path = self.cur.value
        self.eat(TokenType.STR)

        if not path.endswith(".h"):
            raise SyntaxError("cImport must point to a .h file.")

        if not os.path.exists(path):
            raise FileNotFoundError(f"cImport '{path}' not found.")

        with open(path) as f:
            src = f.read()

        prototypes = re.findall(
            r'([A-Za-z_][A-Za-z0-9_\s\*]+?)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)\s*;',
            src
        )

        funcs = {}

        for ret, fname, args in prototypes:
            if fname == "main":
                raise SyntaxError("main() not allowed in cImport.")

            argc = 0
            if args.strip() and args.strip() != "void":
                argc = len([a for a in args.split(",") if a.strip()])

            if ret.strip().startswith("void"):
                rettype = TokenType.VOID
            else:
                rettype = TokenType.FLOAT

            funcs[fname] = (rettype, argc)
            self.funcs[fname] = rettype

        cimpt = cImport(path, funcs)
        self.cimports.append(cimpt)
        return cimpt

    def parseVar(self) -> Var:
        typ = self.cur.type
        self.eat(typ)
        if self.cur.type == TokenType.IDENT:
            name = self.cur.value
            self.eat(TokenType.IDENT)
        elif self.cur.type == TokenType.ASTERISK:
            typ = TokenType.INTA
            self.eat(TokenType.ASTERISK)
            name = self.cur.value
            self.eat(TokenType.IDENT)

        self.declare(name, typ)

        if self.cur.type == TokenType.EQ:
            self.eat(TokenType.EQ)
            value = self.parseExpr()
            self.eat(TokenType.SEMI)
            return Var(typ, name, value)

        self.eat(TokenType.SEMI)
        return Var(typ, name, None)
    
    def parseAssign(self) -> Assign:
        name = self.cur.value
        self.eat(TokenType.IDENT)

        value = None

        if self.cur.type == TokenType.EQ:
            self.eat(TokenType.EQ)

            value = self.parseExpr()

        self.eat(TokenType.SEMI)
        return Assign(name, value)
    
    def parseReturn(self):
        self.eat(TokenType.RETURN)

        value = None

        if self.cur.type != TokenType.SEMI:
            value = self.parseExpr()

        self.eat(TokenType.SEMI)

        return Return(value)
    
    def parseIf(self):
        self.eat(TokenType.IF)
        self.eat(TokenType.LPARA)

        cond = self.parseExpr()

        self.eat(TokenType.RPARA)
        self.eat(TokenType.LBRACE)

        body = []
        while self.cur.type != TokenType.RBRACE:
            body.append(self.parseStatement())
        
        self.eat(TokenType.RBRACE)

        elsebody = None
        if self.cur.type == TokenType.ELSE:
            self.eat(TokenType.ELSE)
            self.eat(TokenType.LBRACE)
            elsebody = []
            while self.cur.type != TokenType.RBRACE:
                elsebody.append(self.parseStatement())
            self.eat(TokenType.RBRACE)

        return If(cond, body, elsebody)
    
    def parsePrint(self):
        self.eat(TokenType.PRINT)
        self.eat(TokenType.LPARA)
        e = self.parseExpr()
        self.eat(TokenType.RPARA)
        self.eat(TokenType.SEMI)
        return Print(e)
    
    def parseWhile(self):
        self.eat(TokenType.WHILE)
        self.eat(TokenType.LPARA)
        
        cond = self.parseExpr()

        self.eat(TokenType.RPARA)
        self.eat(TokenType.LBRACE)

        body = []
        while self.cur.type != TokenType.RBRACE:
            body.append(self.parseStatement())

        self.eat(TokenType.RBRACE)
        return While(cond, body)
    
    # def parseFor(self):
    #     self.eat(TokenType.FOR)
    #     self.eat(TokenType.LPARA)
        
    #     var = self.cur.value
        
    #     self.eat(TokenType.SEMI)

    #     start = self.cur.value

    #     self.eat(TokenType.SEMI)

    #     stop = self.cur.value

    #     self.eat(TokenType.SEMI)

    #     step = self.cur.value

    #     self.eat(TokenType.RPARA)
    #     self.eat(TokenType.LBRACE)

    #     body = []
    #     while self.cur.type != TokenType.RBRACE:
    #         body.append(self.parseStatement())

    #     self.eat(TokenType.RBRACE)
    #     return For(var, start, stop, step, body)
    
    def parseExpr(self) -> Binary:
        return self.parseComparison()
    
    def parseComparison(self) -> Binary:
        node = self.parseTerm()

        while self.cur.type in (TokenType.G, TokenType.S,
                                TokenType.GE, TokenType.SE,
                                TokenType.EE, TokenType.NE):
            op = self.cur.type
            self.eat(op)
            right = self.parseTerm()
            node = Binary(node, op, right, self.promote(node.typ, right.typ))
        
        return node
    
    def parseTerm(self) -> Binary:
        node = self.parseFactor()

        while self.cur.type in (TokenType.PLUS, TokenType.MINUS):
            op = self.cur.type
            self.eat(op)
            right = self.parseFactor()
            node = Binary(node, op, right, self.promote(node.typ, right.typ))
        
        return node
    
    def parseFactor(self) -> Binary:
        node = self.parsePrimary()

        while self.cur.type in (TokenType.ASTERISK, TokenType.SLASH, TokenType.DASTERISK, TokenType.MOD):
            op = self.cur.type
            self.eat(op)
            right = self.parsePrimary()
            node = Binary(node, op, right, self.promote(node.typ, right.typ))
        
        return node
    
    def parsePrimary(self):
        if self.cur.type in (TokenType.INT, TokenType.FLOAT, TokenType.STR, TokenType.BOOL, TokenType.INTA, TokenType.FLOATA, TokenType.STRA, TokenType.BOOLA):
            v = self.cur.value
            t = self.cur.type
            self.eat(self.cur.type)
            return Literal(v, t)

        if self.cur.type == TokenType.IDENT:
            name = self.cur.value
            self.eat(TokenType.IDENT)

            if self.cur.type == TokenType.LPARA:
                return self.finishCall(name)

            return Identifier(name, self.lookup(name))
        
        if self.cur.type == TokenType.LPARA:
            self.eat(TokenType.LPARA)
            e = self.parseExpr()
            self.eat(TokenType.RPARA)
            return e
        
        raise Exception(f"Invalid expression: {self.cur.value}")
    
    def finishCall(self, name):
        if name == 'id':
            return self.id()

        if name not in self.funcs:
            raise Exception(f"Undefined function: {name}")
        self.eat(TokenType.LPARA)
        args = []

        if self.cur.type != TokenType.RPARA:
            while True:
                args.append(self.parseExpr())
                if self.cur.type != TokenType.COMMA:
                    break
                self.eat(TokenType.COMMA)
        
        self.eat(TokenType.RPARA)
        return Call(name, args, self.funcs[name])