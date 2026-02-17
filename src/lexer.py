from tokens import TokenType, Token

class Lexer:
    def __init__(self, src) -> None:
        self.src = src
        self.i = 0
    
    def peek(self) -> str:
        if self.i >= len(self.src):
            return '\0'
        return self.src[self.i]
    
    def advance(self) -> str:
        c = self.peek()
        self.i += 1
        return c
    
    def skipWS(self) -> None:
        while self.peek().isspace():
            self.advance()
    
    def next(self) -> Token:
        self.skipWS()
        c = self.peek()

        if c == '\0': return Token(TokenType.EOF)

        if c.isalpha() or c == '_': return self.ident()
        if c.isdigit(): return self.number()
        if c == '"': return self.string()

        if c == '=':
            self.advance()
            if self.peek() == '=':
                self.advance()
                return Token(TokenType.EE)
            return Token(TokenType.EQ)
        
        if c == '/':
            self.advance()
            if self.peek() == '/':
                while self.peek() != '\n' and self.peek() != '\0':
                    self.advance()
                return self.next()
            return Token(TokenType.SLASH)
        
        if c == '+':
            self.advance()
            if self.peek() == '=':
                return Token(TokenType.PLUSEQ)
            return Token(TokenType.PLUS)
        if c == '-':
            self.advance()
            if self.peek() == '=':
                return Token(TokenType.MINUSEQ)
            return Token(TokenType.MINUS)
        if c == '*':
            self.advance()
            if self.peek() == '=':
                return Token(TokenType.ASTERISKEQ)
            elif self.peek() == '*':
                return Token(TokenType.DASTERISK)
            return Token(TokenType.ASTERISK)
        if c == '%':
            self.advance()
            if self.peek() == '=':
                return Token(TokenType.MODEQ)
            return Token(TokenType.MOD)
        
        if c == '!':
            self.advance()
            if self.peek() == '=':
                self.advance()
                return Token(TokenType.NE)
            return Token(TokenType.EXCLAMATION)
        
        if c == ',': self.advance(); return Token(TokenType.COMMA)
        if c == ';': self.advance(); return Token(TokenType.SEMI)

        if c == '<':
            self.advance()
            if self.peek() == '=': self.advance(); return Token(TokenType.SE)
            return Token(TokenType.S)
        
        if c == '>':
            self.advance()
            if self.peek() == '=': self.advance(); return Token(TokenType.GE)
            return Token(TokenType.G)
        
        if c == '(': self.advance(); return Token(TokenType.LPARA)
        if c == ')': self.advance(); return Token(TokenType.RPARA)

        if c == '{': self.advance(); return Token(TokenType.LBRACE)
        if c == '}': self.advance(); return Token(TokenType.RBRACE)

        raise Exception(f"Unknown character: {c}")
    
    def ident(self) -> Token:
        s = ''
        while self.peek().isalnum() or self.peek() == '_':
            s += self.advance()
        
        keywords = {
            'package'  : TokenType.PACKAGE,
            'import'   : TokenType.IMPORT,
            'cpackage' : TokenType.CPACKAGE,
            'cimport'  : TokenType.CIMPORT,
            'void'     : TokenType.VOID,
            'int'      : TokenType.INT,
            'float'    : TokenType.FLOAT,
            'bool'     : TokenType.BOOL,
            'str'      : TokenType.STR,
            
            'void*'    : TokenType.VOIDA,
            'int*'     : TokenType.INTA,
            'float*'   : TokenType.FLOATA,
            'bool*'    : TokenType.BOOLA,
            'str*'     : TokenType.STRA,
            'const'    : TokenType.CONST,
            'print'    : TokenType.PRINT,
            'fn'       : TokenType.FN,
            'return'   : TokenType.RETURN,
            'if'       : TokenType.IF,
            'else'     : TokenType.ELSE,
            'true'     : TokenType.TRUE,
            'false'    : TokenType.FALSE,
            'and'      : TokenType.AND,
            'or'       : TokenType.OR,
            'while'    : TokenType.WHILE,
            # 'for'      : TokenType.FOR,
            'id'      : TokenType.ID,
        }

        if s == 'true': return Token(TokenType.BOOL, '1')
        if s == 'false': return Token(TokenType.BOOL, '0')
        if s in keywords: return Token(keywords[s])

        return Token(TokenType.IDENT, s)

    def number(self) -> Token:
        s = ''
        dot = False

        while self.peek().isdigit() or self.peek() == '.':
            if self.peek() == '.' and not dot: dot = True
            elif self.peek() == '.' and dot: raise Exception(f'2 dots (\'.\') found in a float.')
            s += self.advance()
        
        return Token(TokenType.FLOAT if dot else TokenType.INT, s)

    def string(self):
        self.advance()
        s = ''

        while self.peek() != '"':
            if self.peek() == '\0': raise Exception(f"Expected '\"', found none.")
            s += self.advance()
        
        self.advance()
        return Token(TokenType.STR, s)