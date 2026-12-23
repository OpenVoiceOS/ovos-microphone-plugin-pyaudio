#!/usr/bin/env python3
"""Compare README.md and docs/ with the source. Exit 1 on a difference."""
import ast
import json
import re
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = (ROOT / "ovos_microphone_plugin_pyaudio/__init__.py").read_text()
# defaults and properties of ovos_plugin_manager/templates/microphone.py
BASE = {"sample_rate": 16000, "sample_width": 2, "sample_channels": 1, "chunk_size": 4096}
BASE_MEMBERS = {"frames_per_chunk", "seconds_per_chunk"}

errors = []


def check(ok, what):
    if not ok:
        errors.append(what)


def rows(text, header):
    """Cells of the table rows under the header line."""
    out = []
    for line in text.split(header, 1)[1].splitlines()[2:]:
        if not line.startswith("|"):
            break
        out.append([c.strip() for c in line.strip("|").split("|")])
    return out


tree = ast.parse(SOURCE)
cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "PyAudioMicrophone")
fields, members = dict(BASE), set(BASE_MEMBERS)
for node in cls.body:
    if isinstance(node, ast.FunctionDef):
        members.add(node.name)
    elif isinstance(node, ast.AnnAssign) and not node.target.id.startswith("_"):
        fields[node.target.id] = None if node.target.id == "device" else ast.literal_eval(node.value)
mapping = next(n.value for n in ast.walk(cls)
               if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "mapping")
formats = {k.value: v.attr for k, v in zip(mapping.keys, mapping.values)}
entry = tomllib.loads((ROOT / "pyproject.toml").read_text())["project"]["entry-points"]["opm.microphone"]
name = next(iter(entry))

readme = (ROOT / "README.md").read_text()
table = {r[0].strip("`"): r[1] for r in rows(readme, "| Key | Default | Effect |")}
check(set(table) == set(fields), f"README keys differ from fields: {set(table) ^ set(fields)}")
for key, cell in table.items():
    if key == "device":
        check(cell == '`listener.device`, else `"default"`', f"device default cell: {cell}")
    elif key in fields:
        check(repr(json.loads(cell.strip("`"))) == repr(fields[key]),
              f"default of {key}: docs {cell}, source {fields[key]!r}")
for literal in (f'"{name}"', 'listener.get("device")', 'return "default"'):
    check(literal in SOURCE, f"source has no {literal}")

capture = (ROOT / "docs/capture.md").read_text()
documented = {int(r[0].strip("`")): r[1].strip("`") for r in rows(capture, "| `sample_width` | PyAudio format |")}
check(documented == formats, f"sample formats: docs {documented}, source {formats}")
for message in ("PyAudio microphone error", "Not running"):
    check(message in capture and f'"{message}"' in SOURCE, f"message {message!r}")

python_page = (ROOT / "docs/python.md").read_text()
for row in rows(python_page, "| Member | Result |"):
    member = row[0].strip("`").split("(")[0]
    check(member in members, f"no member {member}")

blocks = 0
pages = [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]
for page in pages:
    for lang, code in re.findall(r"^```(json|python)\n(.*?)^```", page.read_text(), re.S | re.M):
        blocks += 1
        if lang == "json":
            mic = json.loads(code)["listener"]["microphone"]
            check(mic.get("module", name) == name, f"{page.name}: module {mic.get('module')}")
            check(set(mic) <= {"module", name}, f"{page.name}: blocks {set(mic)}")
            check(set(mic.get(name, {})) <= set(fields), f"{page.name}: keys {set(mic.get(name, {}))}")
            continue
        for node in ast.walk(ast.parse(code)):
            if isinstance(node, ast.Attribute) and getattr(node.value, "id", "") in ("mic", "PyAudioMicrophone"):
                check(node.attr in members | set(fields), f"{page.name}: no attribute {node.attr}")
            if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "PyAudioMicrophone":
                bad = {k.arg for k in node.keywords} - set(fields)
                check(not bad, f"{page.name}: unknown arguments {bad}")

for error in errors:
    print("FAIL", error)
print(f"compared {len(table)} keys, {len(formats)} formats, {blocks} code blocks, "
      f"{len(pages)} pages: {len(errors)} differences")
raise SystemExit(1 if errors else 0)
