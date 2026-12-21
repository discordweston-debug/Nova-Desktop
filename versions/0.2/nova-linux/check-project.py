import ast
import operator
import re
import xml.etree.ElementTree as ET
from pathlib import Path

root = Path(__file__).resolve().parent
apps = root / "overlay/usr/local/bin"
for name in ("nova-setup", "nova-assist"):
    ast.parse((apps / name).read_text(encoding="utf-8"))
for svg in (root / "overlay").rglob("*.svg"):
    ET.parse(svg)
source = ast.parse((apps / "nova-assist").read_text(encoding="utf-8"))
function = next(node for node in source.body
                if isinstance(node, ast.FunctionDef) and node.name == "calculate")
scope = {"ast": ast, "re": re, "operator": operator,
         "OPS": {ast.Add: operator.add, ast.Sub: operator.sub,
                 ast.Mult: operator.mul, ast.Div: operator.truediv}}
exec(compile(ast.Module(body=[function], type_ignores=[]), "test", "exec"), scope)
assert scope["calculate"]("12 + 34") == "46"
assert scope["calculate"]("6 * 7") == "42"
assert scope["calculate"]("1 / 0") == "I couldn't calculate that expression."
print("Python syntax, SVG and calculation checks passed.")
