import sys
import subprocess
import argparse
import os
from codegen import Lexer, Parser, CodeGen


argParser = argparse.ArgumentParser(description="Palladium Compiler")

argParser.add_argument("src", help="Input source file (.pd)")
argParser.add_argument("-o", "--output", default="out", help="Output executable name")
argParser.add_argument("--debug", action="store_true", help="Verbose compiler output")
argParser.add_argument("--run", action="store_true", help="Run after compile")
argParser.add_argument("--ast", action="store_true", help="Print AST")
argParser.add_argument("--code", action="store_true", help="Keep generated C file")

args = argParser.parse_args()

src = args.src
out = args.output
debug = args.debug
run = args.run
dumpAst = args.ast
dumpCode = args.code

c_file = out + ".c"
exe_file = out + (".exe" if not out.endswith('.exe') else '') if os.name == "nt" else out


try:
    with open(src) as f:
        program = f.read()
except FileNotFoundError:
    print(f"[ERROR] '{src}' not found")
    sys.exit(1)


if debug:
    print("[COMP] Lexing")

lexer = Lexer(program)

if debug:
    print("[COMP] Parsing")

parser = Parser(lexer)
ast = parser.parse()

if dumpAst or debug:
    print("[COMP] AST:")
    print(ast)

if debug:
    print("[COMP] Codegen")

cg = CodeGen(ast)
c_code = cg.gen()

with open(c_file, "w") as f:
    f.write(c_code)


if debug:
    print("[COMP] Invoking GCC")

result = subprocess.run(["gcc", c_file, "-o", exe_file, "-lm"])

if result.returncode != 0:
    print("[ERROR] GCC failed")
    sys.exit(1)

if not dumpCode and not debug:
    os.remove(c_file)


if run:
    if debug:
        print("[COMP] Running")
    subprocess.run([exe_file], shell=True)