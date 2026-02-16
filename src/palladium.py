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


if getattr(sys, "frozen", False):
    root = sys._MEIPASS
else:
    root = os.path.dirname(__file__)

cpackages_dir = os.path.join(root, "cpackages")

cmd = [
    "gcc",
    c_file,
]

cmd.append(f"-I{cpackages_dir}")

for ci in parser.cimports:
    hdr_dir = os.path.dirname(os.path.abspath(ci.name))
    if hdr_dir:
        cmd.append(f"-I{hdr_dir}")

if len(parser.cpackages) > 0:
    cmd.append(f"-L{cpackages_dir}")

for cp in parser.cpackages:
    lib = f"lib{cp.name[:-2]}.a"
    if not os.path.exists(os.path.join(cpackages_dir, lib)):
        raise Exception(f"{lib} not found.")
    cmd.append(f"-l{cp.name[:-2]}")

cmd.extend([
    "-lm",
    "-o",
    exe_file,
])

result = subprocess.run(cmd)


if result.returncode != 0:
    print("[ERROR] GCC failed")
    sys.exit(1)

if not dumpCode and not debug:
    os.remove(c_file)


if run:
    if debug:
        print("[COMP] Running")
    subprocess.run([exe_file], shell=True)