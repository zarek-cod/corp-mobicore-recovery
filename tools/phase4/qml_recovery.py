"""Export Qt 6.8.3 compiled QML as inspectable data and measured source candidates."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path, PurePosixPath
import re
import subprocess
import sys

from qml_expressions import contains_activation, lift_method_prologue, lift_value, literal, return_lines, SIGNIFICANT_MEMBERS

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "phase3"))
from qv4_semantics import (
    analyzed_bindings, constants_for, control_flow, decode_function, extract_catalog,
    formals_for, lookups_for, opcode_table, Qv4Unit, write_json,
)
from inspect_qv4 import location


COMMON_TYPES = (
    "void", "var", "int", "bool", "real", "string", "url", "date", "regexp",
    "time", "date", "rect", "point", "size",
)
OBJECT_BINDINGS = {"object", "group", "attached"}
RESTRICTED_UNITS = {"ProAccessGateView.qml"}
NAMED_TARGET = re.compile(r"[A-Za-z_$][A-Za-z0-9_$.]*\Z")


def parameter_type(unit, encoded):
    if not encoded:
        return None
    index = encoded >> 2
    name = COMMON_TYPES[index] if encoded & 1 else unit.string(index)
    return f"list<{name}>" if encoded & 2 else name


def enrich_objects(unit, objects):
    qml, = unit.unpack("<I", 244)
    if not qml:
        return
    count, offset = unit.unpack("<II", qml + 8)
    for obj, relative in zip(objects, unit.indices(count, qml + offset)):
        start = qml + relative
        flags, default = unit.unpack("<Ii", start + 8)
        prop_offset, alias_offset, alias_count, enum_count, enum_offset, signal_offset = unit.unpack("<IIHHII", start + 24)
        inline_offset, inline_count, required_offset, required_count = unit.unpack("<IH2xIH", start + 68)
        obj["id_position"] = location(unit.unpack("<I", start + 64)[0])
        obj["default_property"] = None
        detailed_aliases = []
        for index in range(alias_count):
            name, target, prop, loc, ref_loc = unit.unpack("<5I", start + alias_offset + index * 20)
            alias_flags = name >> 29
            alias = {
                "name": unit.string(name & 0x1fffffff), "readonly": bool(alias_flags & 1),
                "flags": alias_flags, **location(loc), "target_position": location(ref_loc),
            }
            if alias_flags & 2:
                alias["resolved_indices"] = [target, prop]
            else:
                alias["target"] = ".".join(filter(None, (unit.string(target), unit.string(prop))))
            detailed_aliases.append(alias)
        obj["aliases"] = detailed_aliases
        for index, prop in enumerate(obj["properties"]):
            raw, = unit.unpack("<I", start + prop_offset + index * 12 + 4)
            type_index = raw & 0xfffffff
            prop["type"] = COMMON_TYPES[type_index] if raw & (1 << 29) else unit.string(type_index)
        if default >= 0:
            choices = obj["aliases"] if flags & (1 << 15) else obj["properties"]
            obj["default_property"] = choices[default]["name"]
        for signal, relative_signal in zip(obj["signals"], unit.indices(len(obj["signals"]), start + signal_offset)):
            anchor = start + relative_signal + 12
            signal["formals"] = []
            for index in range(signal["parameters"]):
                name, encoded = unit.unpack("<II", anchor + index * 8)
                signal["formals"].append({"name": unit.string(name), "type": parameter_type(unit, encoded)})
        obj["enums"] = []
        for relative_enum in unit.indices(enum_count, start + enum_offset):
            anchor = start + relative_enum
            name, size, loc = unit.unpack("<III", anchor)
            values = []
            for index in range(size):
                member, value, pos = unit.unpack("<IiI", anchor + 12 + index * 12)
                values.append({"name": unit.string(member), "value": value, **location(pos)})
            obj["enums"].append({"name": unit.string(name), "values": values, **location(loc)})
        obj["inline_components"] = []
        for index in range(inline_count):
            target, name, loc = unit.unpack("<III", start + inline_offset + index * 12)
            obj["inline_components"].append({"object_index": target, "name": unit.string(name), **location(loc)})
        obj["required_inherited"] = []
        for name in unit.indices(required_count, start + required_offset):
            obj["required_inherited"].append(unit.string(name))


def read_unit(data, definitions):
    unit = Qv4Unit(data)
    result = unit.report()
    enrich_objects(unit, result["objects"])
    constants, lookups = constants_for(unit), lookups_for(unit)
    functions = []
    records = unit.indices(*unit.unpack("<II", 120))
    for function, record in zip(unit.functions, records):
        code = decode_function(unit, function, definitions, lookups)
        flow = control_flow(code)
        formals = formals_for(unit, record)
        for item in formals:
            item["type"] = parameter_type(unit, item["type_encoding"])
        function = {
            **function, "formals": formals, "return_type": parameter_type(unit, unit.unpack("<I", record + 20)[0]),
            "instructions": code, **flow,
        }
        expression = lift_value(function, constants)
        function["expression"] = expression.source if expression else None
        if expression and sum(row["opcode"] == "Ret" for row in code) > 1:
            function["method_body"] = return_lines(expression)
        elif expression is None and (statements := lift_method_prologue(function, constants)):
            function["method_body"] = statements
        functions.append(function)
    result["functions"] = functions
    result["flags"], = unit.unpack("<I", 108)
    result["constants"] = constants
    for binding in analyzed_bindings(result["objects"], constants, functions):
        obj = result["objects"][binding.pop("object_index")]
        obj.setdefault("decoded_bindings", []).append(binding)
    for obj in result["objects"]:
        obj["bindings"] = obj.pop("decoded_bindings", [])
    if result["flags"] & 8 and any(f["name"] == "%entry" for f in functions):
        result["javascript_library"] = True
    return unit, result


def source_position(item):
    return item["line"], item["column"]


def source_import(item):
    if item["kind"] == 1:
        uri = item["uri"]
    elif item["kind"] in {2, 3}:
        uri = literal(item["uri"])
    else:
        raise ValueError(f"Unknown QML import kind {item['kind']}")
    version = item["revision"]
    if version != 65535:
        major, minor = version >> 8, version & 255
        uri += f" {major}" if minor == 255 else f" {major}.{minor}"
    namespace = f" as {item['namespace']}" if item["namespace"] else ""
    return f"import {uri}{namespace}"


def name_or_empty(binding):
    return binding["property"] or ""


class QmlSource:
    def __init__(self, unit):
        self.unit = unit
        self.output = []
        self.visited = set()
        self.unresolved = []

    def line(self, depth, text):
        self.output.append(f"{'    ' * depth}{text}")

    def note(self, depth, index, kind, name, function=None):
        self.unresolved.append({"object": index, "kind": kind, "name": name, "function": function})
        self.line(depth, f"// QV4 {kind} ausente en el candidato ({index}, {name}).")

    def value(self, binding):
        kind = binding["kind"]
        if kind == "number":
            value = binding["literal"].get("value")
            return literal(value) if isinstance(value, (int, float)) else None
        if kind in {"string", "boolean"}:
            return literal(binding["literal"])
        if kind == "null":
            return "null"
        if kind == "script" and not binding["flags"] & 0x200:
            return self.unit["functions"][binding["value_index"]]["expression"]
        return None

    def declaration(self, obj, prop):
        flags = (
            ("default " if obj["default_property"] == prop["name"] else "")
            + ("required " if prop["required"] else "")
            + ("readonly " if prop["readonly"] else "")
        )
        kind = f"list<{prop['type']}>" if prop["list"] else prop["type"]
        return f"{flags}property {kind} {prop['name']}"

    def object(self, index, depth=0, opening="", trailing=""):
        if index in self.visited:
            raise ValueError(f"QML object {index} appears more than once")
        self.visited.add(index)
        obj = self.unit["objects"][index]
        self.line(depth, f"{opening} {{")
        depth += 1
        if obj["id"]:
            self.line(depth, f"id: {obj['id']}")
        for name in obj["required_inherited"]:
            self.line(depth, f"required {name}")
        scheduled = []
        bound_properties = defaultdict(list)
        for binding in obj["bindings"]:
            bound_properties[name_or_empty(binding)].append(binding)
        for prop in obj["properties"]:
            candidates = bound_properties.get(prop["name"], [])
            if len(candidates) == 1:
                scheduled.append((source_position(prop), "binding", (candidates[0], prop)))
                del bound_properties[prop["name"]]
            else:
                scheduled.append((source_position(prop), "property", prop))
        for entries in bound_properties.values():
            if any(binding["flags"] & 0x20 for binding in entries):
                scheduled.append((min(map(source_position, entries)), "list", entries))
                continue
            scheduled.extend((source_position(binding), "binding", (binding, None)) for binding in entries)
        for category in ("aliases", "signals", "enums", "inline_components"):
            scheduled.extend((source_position(item), category, item) for item in obj[category])
        for function_index in obj["methods"]:
            scheduled.append((source_position(self.unit["functions"][function_index]), "method", function_index))
        for _, kind, item in sorted(scheduled, key=lambda item: item[0]):
            if kind == "binding":
                self.binding(index, obj, depth, *item)
            elif kind == "property":
                if item["readonly"]:
                    self.note(depth, index, kind, item["name"])
                else:
                    self.line(depth, self.declaration(obj, item))
            elif kind == "aliases" and item.get("target"):
                flags = "default " if obj["default_property"] == item["name"] else ""
                flags += "readonly " if item["readonly"] else ""
                self.line(depth, f"{flags}property alias {item['name']}: {item['target']}")
            elif kind == "signals":
                arguments = ", ".join(f"{p['type']} {p['name']}" for p in item["formals"])
                if any(not p["type"] for p in item["formals"]):
                    self.note(depth, index, kind, item["name"])
                else:
                    self.line(depth, f"signal {item['name']}({arguments})")
            elif kind == "enums":
                values = ", ".join(f"{value['name']} = {value['value']}" for value in item["values"])
                self.line(depth, f"enum {item['name']} {{ {values} }}")
            elif kind == "inline_components":
                base = self.unit["objects"][item["object_index"]]["type"]
                self.object(item["object_index"], depth, f"component {item['name']}: {base}")
            elif kind == "method":
                fn = self.unit["functions"][item]
                if fn["expression"] is None and "method_body" not in fn:
                    self.note(depth, index, "method", fn["name"], item)
                    continue
                arguments = ", ".join(p["name"] + (f": {p['type']}" if p["type"] else "") for p in fn["formals"])
                return_type = f": {fn['return_type']}" if fn["return_type"] else ""
                self.line(depth, f"function {fn['name']}({arguments}){return_type} {{")
                for statement in fn.get("method_body", [f"return {fn['expression']}"]):
                    self.line(depth + 1, statement)
                self.line(depth, "}")
            elif kind == "list":
                self.object_list(index, depth, item)
            else:
                self.note(depth, index, kind, item["name"])
        self.line(depth - 1, "}" + trailing)

    def object_list(self, index, depth, entries):
        name = name_or_empty(entries[0])
        if not name or any(binding["kind"] != "object" or not binding["flags"] & 0x20 for binding in entries):
            self.note(depth, index, "list", name)
            return
        self.line(depth, f"{name}: [")
        ordered = sorted(entries, key=source_position)
        for order, binding in enumerate(ordered):
            target = binding["value_index"]
            self.object(target, depth + 1, self.unit["objects"][target]["type"], "," if order + 1 < len(ordered) else "")
        self.line(depth, "]")

    def attached(self, index, depth, prefix):
        if index in self.visited:
            raise ValueError(f"Attached QML object {index} appears more than once")
        self.visited.add(index)
        obj = self.unit["objects"][index]
        if any(obj[kind] for kind in ("properties", "aliases", "signals", "methods", "enums", "inline_components", "id")):
            self.note(depth, index, "attached", prefix)
            return
        for entry in sorted(obj["bindings"], key=source_position):
            self.binding(index, obj, depth, entry, None, prefix + ".")

    def binding(self, index, obj, depth, binding, prop, prefix=""):
        name, kind = prefix + name_or_empty(binding), binding["kind"]
        declaration = self.declaration(obj, prop) if prop else name
        if name_or_empty(binding) in SIGNIFICANT_MEMBERS:
            self.note(depth, index, kind, name)
            return
        if kind in OBJECT_BINDINGS:
            target = binding["value_index"]
            target_type = self.unit["objects"][target]["type"]
            if kind == "attached":
                self.attached(target, depth, name)
                return
            if kind == "group":
                head = name
            elif binding["flags"] & 4:
                head = f"{target_type} on {name}"
            elif declaration:
                head = f"{declaration}: {target_type}"
            else:
                head = target_type
            self.object(target, depth, head)
            return
        value = self.value(binding)
        if value is None:
            if prop and not prop["readonly"]:
                self.line(depth, declaration)
            function = binding["value_index"] if kind == "script" else None
            self.note(depth, index, kind, name, function)
            return
        if declaration and NAMED_TARGET.fullmatch(name):
            if kind == "script" and re.fullmatch(r"on[A-Z].*", name_or_empty(binding)) and not prop:
                value = f"{{ {value} }}"
            self.line(depth, f"{declaration}: {value}")
        else:
            self.note(depth, index, kind, name)

    def render(self):
        self.output.append("// Candidato editable de la unidad QV4 original. Consulte el manifiesto de verificación.")
        if self.unit["flags"] & 4:
            self.output.append("pragma Singleton")
        self.output.extend(source_import(item) for item in self.unit["imports"])
        self.output.append("")
        self.object(0, opening=self.unit["objects"][0]["type"])
        for index, obj in enumerate(self.unit["objects"]):
            if index not in self.visited:
                self.note(0, index, "object", obj["type"])
        return "\n".join(self.output) + "\n", self.unresolved


def normalized_code(function, constants, functions=None, parents=()):
    instructions = function["instructions"]
    positions = {row["offset"]: index for index, row in enumerate(instructions)}
    output = []
    for row in instructions:
        op, args = row["opcode"], dict(row["arguments"])
        if "target" in row:
            args["offset"] = positions[row["target"]]
        if op == "LoadConst":
            args["index"] = constants[args["index"]]
        elif op == "MoveConst":
            args["constIndex"] = constants[args["constIndex"]]
        elif op == "LoadClosure" and functions is not None:
            index = args.pop("value")
            if index in parents:
                raise ValueError("Cyclic QV4 closure reference")
            closure = functions[index]
            args["closure"] = (
                closure["name"], closure["formals"], closure["return_type"],
                normalized_code(closure, constants, functions, (*parents, index)),
            )
        if "lookup" in row:
            name = "lookupIndex" if "lookupIndex" in args else "index"
            args[name] = row["lookup"]
        elif "reference" in row:
            name = next((key for key in ("stringId", "name", "varName") if key in args), None)
            if name:
                args[name] = row["reference"]
        output.append((op, args))
    return output


def compare_qml(original, candidate):
    """Use the structural position of each child to anchor comparisons across recompilation."""
    def records(data):
        declarations, bindings, methods = {}, {}, {}
        def walk(index, path):
            obj = data["objects"][index]
            declarations[path] = {
                "object": (obj["type"], obj["id"], obj["flags"], obj["default_property"]),
                "properties": sorted((p["name"], p["type"], p["list"], p["readonly"], p["required"]) for p in obj["properties"]),
                "aliases": sorted((a["name"], a["flags"], a.get("target"), a.get("resolved_indices")) for a in obj["aliases"]),
                "signals": sorted((s["name"], [(p["type"], p["name"]) for p in s["formals"]]) for s in obj["signals"]),
                "enums": sorted((e["name"], [(v["name"], v["value"]) for v in e["values"]]) for e in obj["enums"]),
                "required": sorted(obj["required_inherited"]),
            }
            occurrences = Counter()
            for binding in sorted(obj["bindings"], key=source_position):
                key = binding["kind"], name_or_empty(binding)
                occurrence = occurrences[key]
                occurrences[key] += 1
                address = (*path, (*key, occurrence))
                kind = binding["kind"]
                record = {"flags": binding["flags"]}
                if kind in OBJECT_BINDINGS:
                    target = binding["value_index"]
                    record["object"] = data["objects"][target]["type"]
                    walk(target, address)
                elif kind == "script":
                    fn = data["functions"][binding["value_index"]]
                    record["code"] = normalized_code(fn, data["constants"], data["functions"])
                elif "literal" in binding:
                    record["value"] = binding["literal"]
                bindings[address] = record
            for inline in obj["inline_components"]:
                walk(inline["object_index"], (*path, ("inline", inline["name"], 0)))
            for method_index in obj["methods"]:
                fn = data["functions"][method_index]
                name = fn["name"]
                occurrence = occurrences["method", name]
                occurrences["method", name] += 1
                methods[(*path, ("method", name, occurrence))] = (
                    [(p["name"], p["type"]) for p in fn["formals"]], fn["return_type"],
                    normalized_code(fn, data["constants"], data["functions"]),
                )
        walk(0, ())
        return declarations, bindings, methods

    def compare_records(before, after):
        count = sum(key in after and value == after[key] for key, value in before.items())
        missing = [key for key in before if key not in after]
        changed = [key for key in before if key in after and before[key] != after[key]]
        added = [key for key in after if key not in before]
        return {"original": len(before), "matched": count, "missing": missing, "changed": changed, "added": added}

    def imports(data):
        return [(i["kind"], i["uri"], i["namespace"], i["revision"]) for i in data["imports"]]

    before = records(original)
    after = records(candidate)
    categories = ("objects", "bindings", "methods")
    results = {category: compare_records(lhs, rhs) for category, lhs, rhs in zip(categories, before, after)}
    original_counts = {
        "objects": len(original["objects"]),
        "bindings": sum(len(obj["bindings"]) for obj in original["objects"]),
        "methods": sum(len(obj["methods"]) for obj in original["objects"]),
    }
    return {
        "imports_match": imports(original) == imports(candidate),
        "flags_match": original["flags"] == candidate["flags"],
        "function_count_match": len(original["functions"]) == len(candidate["functions"]),
        "coverage_complete": all(results[k]["original"] == n for k, n in original_counts.items()),
        **results,
    }


def exact(roundtrip):
    return (
        roundtrip["imports_match"] and roundtrip["flags_match"] and roundtrip["function_count_match"] and roundtrip["coverage_complete"]
        and all(not (record["missing"] or record["changed"] or record["added"])
                for record in (roundtrip["objects"], roundtrip["bindings"], roundtrip["methods"]))
    )


def local_path(resource):
    path = PurePosixPath(resource)
    if not path.is_absolute() or ".." in path.parts or path.parts[1] != "MobiCore":
        raise ValueError(f"Unexpected QRC resource name {resource}")
    return Path(*path.parts[1:])


def compile_source(executable, source, compiled):
    compiled.parent.mkdir(parents=True, exist_ok=True)
    arguments = [
        str(executable.resolve()), "--only-bytecode", "--validate-basic-blocks",
        "-o", str(compiled.resolve()), str(source.resolve()),
    ]
    return subprocess.run(arguments, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=45)


def i18n_maps(qv4, original):
    entry, = [f for f in original["functions"] if f["name"] == "%entry"]
    return extract_catalog(qv4, entry["instructions"], original["functions"])


def catalog_source(data, catalog):
    if not data.get("javascript_library"):
        raise ValueError("I18nCatalog has an unexpected library shape")
    helpers = {function["name"]: function for function in data["functions"] if function["name"] != "%entry"}
    lines = [".pragma library", ""]
    for table, values in catalog.items():
        lines.append(f"var {table} = {{")
        for index, (key, value) in enumerate(values.items()):
            delimiter = "," if index + 1 < len(values) else ""
            lines.append(f"    {literal(key)}: {literal(value)}{delimiter}")
        lines.extend(("}", ""))
    targets = {"es": "ES", "pt": "PT"}
    if set(catalog) == {"ES", "PT"} and set(helpers) == set(targets):
        if any([p["name"] for p in f["formals"]] != ["en", "vi"] for f in helpers.values()):
            raise ValueError("I18nCatalog has unexpected helper signatures")
        for name, table in targets.items():
            lines.extend((
                f"function {name}(en, vi) {{",
                f"    if (Object.prototype.hasOwnProperty.call({table}, en)) return {table}[en]",
                f"    if (vi && Object.prototype.hasOwnProperty.call({table}, vi)) return {table}[vi]",
                "    return en",
                "}",
                "",
            ))
    elif set(catalog) == {"english", "spanish", "portuguese"} and set(helpers) == {"translate"}:
        if [p["name"] for p in helpers["translate"]["formals"]] != ["value", "language"]:
            raise ValueError("EditorStrings has an unexpected helper signature")
        lines.append("function translate(value, language) {")
        for index, table in enumerate(("english", "spanish", "portuguese"), start=1):
            lines.append(f"    if (language === {index} && Object.prototype.hasOwnProperty.call({table}, value)) return {table}[value]")
        lines.extend(("    return value", "}", ""))
    else:
        raise ValueError("Unexpected original catalog layout")
    return "\n".join(lines)


def javascript_source(data):
    lines = [".pragma library", ""]
    omissions = []
    for fn in data["functions"]:
        if fn["name"] == "%entry":
            continue
        statements = fn.get("method_body")
        if statements is None and fn["expression"] is not None:
            statements = [f"return {fn['expression']}"]
        if statements is None:
            omissions.append(fn["name"])
            lines.append(f"// QV4 método ausente en el candidato ({fn['name']}).")
            continue
        names = ", ".join(f["name"] for f in fn["formals"])
        lines.extend((f"function {fn['name']}({names}) {{", *(f"    {s}" for s in statements), "}", ""))
    return "\n".join(lines), omissions


def compare_catalog(before, after, original_maps, candidate_maps):
    methods = {}
    candidate = {fn["name"]: fn for fn in after["functions"]}
    for fn in before["functions"]:
        name = fn["name"]
        if name != "%entry":
            methods[name] = (
                name in candidate
                and fn["formals"] == candidate[name]["formals"]
                and normalized_code(fn, before["constants"]) == normalized_code(candidate[name], after["constants"])
            )
    return {
        "maps_equal": original_maps == candidate_maps,
        "key_order_equal": all(list(entries) == list(candidate_maps.get(name, ())) for name, entries in original_maps.items()),
        "helper_bytecode_equal": methods,
        "flags_equal": before["flags"] == after["flags"],
        "function_count_equal": len(before["functions"]) == len(after["functions"]),
    }


def run(args, source_renderer=QmlSource, candidate_reader=read_unit):
    definitions = opcode_table(args.header.read_text(encoding="utf-8"))
    metadata = json.loads(args.metadata.read_text(encoding="utf-8"))["units"]
    manifest = []
    for item in metadata:
        path = item["registry"]["path"]
        relative = local_path(path)
        if Path(item["unit"]).name != item["unit"]:
            raise ValueError("Unexpected cache filename in the resource index")
        data = (args.units / item["unit"]).read_bytes()
        digest = sha256(data).hexdigest()
        if digest != item["sha256"]:
            raise ValueError(f"Original SHA-256 differs for {path}")
        qv4, original = candidate_reader(data, definitions)
        record = {
            "resource": path, "input_sha256": digest, "functions": len(original["functions"]),
            "objects": len(original["objects"]), "bindings": sum(len(o["bindings"]) for o in original["objects"]),
            "lifted_expressions": sum(f["expression"] is not None for f in original["functions"]),
            "status": "semantic-only",
        }
        output = args.output / "semantic" / relative.with_suffix(f"{relative.suffix}.json")
        output.parent.mkdir(parents=True, exist_ok=True)
        record["semantic"] = output.relative_to(args.output).as_posix()
        source_path, compiled = None, None
        exported = {"resource": path, "original_sha256": digest, **original}
        recovered_program_fields = {
            "instructions", "expression", "method_body", "binding_body", "statement_binding", "blocks", "unwind_sites",
        }
        exported["functions"] = [
            {key: value for key, value in f.items() if key not in recovered_program_fields}
            if relative.name in RESTRICTED_UNITS or contains_activation(f) else f
            for f in original["functions"]
        ]
        if relative.name in RESTRICTED_UNITS:
            record["status"] = "structural-only"
        elif relative.suffix == ".qml":
            source, issues = source_renderer(original).render()
            source_path = args.output / "source" / relative
            source_path.parent.mkdir(parents=True, exist_ok=True)
            source_path.write_text(source, encoding="utf-8")
            record["status"] = "editable-partial"
            record["omissions"] = len(issues)
            exported["omissions"] = issues
            if args.qmlcachegen:
                compiled = args.output / "compiled" / relative.with_suffix(".qmlc")
                result = compile_source(args.qmlcachegen, source_path, compiled)
                if result.returncode:
                    exported["compiler_errors"] = result.stderr.strip() or result.stdout.strip()
                    record["status"] = "candidate-uncompiled"
                else:
                    _, candidate = read_unit(compiled.read_bytes(), definitions)
                    roundtrip = compare_qml(original, candidate)
                    exported["roundtrip"] = roundtrip
                    record["roundtrip"] = {
                        category: roundtrip[category]["matched"] for category in ("objects", "bindings", "methods")
                    }
                    record["status"] = "editable-exact" if not issues and exact(roundtrip) else "editable-partial"
        elif relative.suffix == ".js":
            is_catalog = relative.name in {"I18nCatalog.js", "EditorStrings.js"}
            original_maps = {}
            if is_catalog:
                catalog = i18n_maps(qv4, original)
                exported["catalog"] = catalog
                original_maps = catalog["maps"]
                source, omissions = catalog_source(original, original_maps), []
            else:
                source, omissions = javascript_source(original)
            exported["omissions"] = omissions
            source_path = args.output / "source" / relative
            source_path.parent.mkdir(parents=True, exist_ok=True)
            source_path.write_text(source, encoding="utf-8")
            record["status"] = "editable-partial"
            record["omissions"] = len(omissions)
            if args.qmlcachegen:
                compiled = args.output / "compiled" / relative.with_suffix(".jsc")
                result = compile_source(args.qmlcachegen, source_path, compiled)
                if result.returncode:
                    exported["compiler_errors"] = result.stderr.strip() or result.stdout.strip()
                    record["status"] = "candidate-uncompiled"
                else:
                    new_qv4, candidate = read_unit(compiled.read_bytes(), definitions)
                    candidate_maps = i18n_maps(new_qv4, candidate)["maps"] if is_catalog else {}
                    roundtrip = compare_catalog(original, candidate, original_maps, candidate_maps)
                    exported["catalog_roundtrip"] = roundtrip
                    record["catalog_roundtrip"] = roundtrip
                    evidence = (*roundtrip["helper_bytecode_equal"].values(), *(v for k, v in roundtrip.items() if k != "helper_bytecode_equal"))
                    if not omissions and all(evidence):
                        record["status"] = "editable-exact"
        write_json(output, exported, compact=True)
        if source_path is not None:
            record["source"] = source_path.relative_to(args.output).as_posix()
            record["source_sha256"] = sha256(source_path.read_bytes()).hexdigest()
        if compiled is not None and record["status"] != "candidate-uncompiled":
            record["compiled_candidate"] = compiled.relative_to(args.output).as_posix()
            record["compiled_candidate_sha256"] = sha256(compiled.read_bytes()).hexdigest()
        manifest.append(record)
    matched = Counter()
    for record in manifest:
        matched.update(record.get("roundtrip", {}))
    summary = {
        "units": len(manifest), "status": Counter(record["status"] for record in manifest),
        "qml_roundtrip_matches": matched, "resources": manifest,
    }
    write_json(args.output / "manifest.json", summary)
    print(json.dumps({"units": len(manifest), **summary["status"]}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metadata", type=Path)
    parser.add_argument("units", type=Path)
    parser.add_argument("header", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--qmlcachegen", type=Path)
    run(parser.parse_args())


if __name__ == "__main__":
    main()
