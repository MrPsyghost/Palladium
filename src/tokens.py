from enum import Enum, auto

class TokenType(Enum):
    VOID = auto()
    INT = auto()
    FLOAT = auto()
    BOOL = auto()
    STR = auto()
    
    VOIDA = auto()
    INTA = auto()
    FLOATA = auto()
    BOOLA = auto()
    STRA = auto()
    
    CONST = auto()

    PLUS = auto()
    PLUSEQ = auto()
    MINUS = auto()
    MINUSEQ = auto()
    ASTERISK = auto()
    ASTERISKEQ = auto()
    SLASH = auto()
    SLASHEQ = auto()
    DASTERISK = auto()
    DASTERISKEQ = auto()
    MOD = auto()
    MODEQ = auto()
    
    EQ = auto()
    EE = auto()
    NE = auto()
    S = auto()
    G = auto()
    SE = auto()
    GE = auto()
    AND = auto()
    OR = auto()

    LBRACE = auto()
    RBRACE = auto()    
    LPARA = auto()
    RPARA = auto()

    SEMI = auto()
    COMMA = auto()
    EXCLAMATION = auto()

    PRINT = auto()

    FN = auto()
    RETURN = auto()
    IF = auto()
    ELSE = auto()
    
    TRUE = auto()
    FALSE = auto()

    IDENT = auto()

    EOF = auto()

    PACKAGE = auto()
    IMPORT = auto()
    CPACKAGE = auto()
    CIMPORT = auto()

    WHILE = auto()
    FOR = auto()

    ID = auto()


class Token:
    def __init__(self, t, v=None):
        self.type = t
        self.value = v


class Function:
    def __init__(self, name, rettype, params, body):
        self.name = name
        self.rettype = rettype
        self.params = params
        self.body = body
    
    def __repr__(self):
        return f"Function({self.name}, {self.rettype}, {self.params}, {self.body})"

class Package:
    def __init__(self, ast):
        self.ast = ast
    
    def __repr__(self):
        return f"Package({self.ast})"

class cPackage:
    def __init__(self, name, funcs):
        self.name = name
        self.funcs = funcs
    
    def __repr__(self):
        return f"cPackage({self.name}, {self.funcs})"

class Import:
    def __init__(self, path, ast):
        self.path = path
        self.ast = ast
    
    def __repr__(self):
        return f"Import({self.path}, {self.ast})"

class cImport:
    def __init__(self, name, funcs):
        self.name = name
        self.funcs = funcs
    
    def __repr__(self):
        return f"cImport({self.name}, {self.funcs})"

class If:
    def __init__(self, cond, body, elsebody=None):
        self.cond = cond
        self.body = body
        self.elsebody = elsebody
    
    def __repr__(self):
        return f"If({self.cond}, {self.body}, {self.elsebody})"

class Print:
    def __init__(self, expr):
        self.expr = expr

    def __repr__(self):
        return f"Print({self.expr})"

class Return:
    def __init__(self, value):
        self.value = value
    
    def __repr__(self):
        return f"Return({self.value})"

class Var:
    def __init__(self, typ, name, value=None):
        self.typ = typ
        self.name = name
        self.value = value
    
    def __repr__(self):
        return f"Var({self.typ}, {self.name}, {self.value})"

class Literal:
    def __init__(self, value, typ):
        self.value = value
        self.typ = typ
    
    def __repr__(self):
        return f"Literal({self.value}, {self.typ})"

class Identifier:
    def __init__(self, name, typ):
        self.name = name
        self.typ = typ
    
    def __repr__(self):
        return f"Identifier({self.name}, {self.typ})"

class Binary:
    def __init__(self, left, op, right, typ):
        self.left = left
        self.op = op
        self.right = right
        self.typ = typ

    def __repr__(self):
        return f"Binary({self.left}, {self.op}, {self.right}, {self.typ})"

class Assign:
    def __init__(self, name, value):
        self.name = name
        self.value = value

    def __repr__(self):
        return f"Assign({self.name}, {self.value})"

class Call:
    def __init__(self, name, args, typ):
        self.name = name
        self.args = args
        self.typ = typ
    
    def __repr__(self):
        return f"Call({self.name}, {self.args}, {self.typ})"

class Parameter:
    def __init__(self, typ, name):
        self.typ = typ
        self.name = name
    
    def __repr__(self):
        return f"Parameter({self.typ}, {self.name})"

class While:
    def __init__(self, cond, body):
        self.cond = cond
        self.body = body
    
    def __repr__(self):
        return f"While({self.cond}, {self.body})"

class For:
    def __init__(self, var, start, stop, step, body):
        self.var = var
        self.start = start
        self.stop = stop
        self.step = step
        self.body = body
    
    def __repr__(self):
        return f"For({self.var}, {self.start}, {self.stop}, {self.step}, {self.body})"

class Id:
    def __init__(self, var):
        self.var = var
    
    def __repr__(self):
        return f"Id({self.var})"

class Program:
    def __init__(self, packages: list[Package], imports: list[Import], cpackages: list[cPackage], cimports: list[cImport], funcs: list[Function]):
        self.packages = packages
        self.imports = imports
        self.cpackages = cpackages
        self.cimports = cimports
        self.funcs = funcs
    
    def __repr__(self):
        return f"Program({self.packages}, {self.imports}, {self.cpackages}, {self.cimports}, {self.funcs})"