"""Compile selected original cursor Java and verify corresponding methods against original Smali."""

import argparse
from collections import Counter
from hashlib import sha256
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
from zipfile import ZipFile


PACKAGE = Path("com/genymobile/scrcpy")
JAVA_TOKEN = re.compile(r'//[^\n]*|/\*.*?\*/|"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'|[{}]', re.S)
VERIFIED_DERIVATIONS = (
    "audio/a.java", "audio/b.java", "audio/c.java", "audio/e.java", "control/a.java",
    "control/e.java", "device/a.java", "video/a.java", "video/e.java", "video/f.java",
)
CURSOR_TASK = """package com.genymobile.scrcpy.control;

import com.genymobile.scrcpy.video.SurfaceEncoder;

public final class c implements Runnable {
    public final int a;

    public c(int mode) {
        a = mode;
    }

    @Override public final void run() {
        if (a == 0) {
            g.m();
            return;
        }
        for (;;) {
            boolean reset;
            int first;
            int second;
            int third;
            synchronized (SurfaceEncoder.access$000()) {
                while (!SurfaceEncoder.access$100() && SurfaceEncoder.access$200() < 0
                        && SurfaceEncoder.access$300() < 0 && SurfaceEncoder.access$400() < 0) {
                    try {
                        SurfaceEncoder.access$000().wait();
                    } catch (InterruptedException retry) {
                        // The original loop checks the pending slots again.
                    }
                }
                reset = SurfaceEncoder.access$100();
                SurfaceEncoder.access$102(false);
                first = SurfaceEncoder.access$200();
                SurfaceEncoder.access$202(-1);
                second = SurfaceEncoder.access$300();
                SurfaceEncoder.access$302(-1);
                third = SurfaceEncoder.access$400();
                SurfaceEncoder.access$402(-1);
            }
            if (reset) SurfaceEncoder.access$500(4, 0);
            if (first >= 0) SurfaceEncoder.access$500(1, first);
            if (second >= 0) SurfaceEncoder.access$500(2, second);
            if (third >= 0) SurfaceEncoder.access$500(3, third);
        }
    }
}
"""


ENCODER_SIGNATURES = {
    "000": ("Object", ""), "100": ("boolean", ""), "102": ("boolean", "boolean value"),
    "200": ("int", ""), "202": ("int", "int value"),
    "300": ("int", ""), "302": ("int", "int value"),
    "400": ("int", ""), "402": ("int", "int value"),
    "500": ("void", "int kind, int value"),
}


def method_source(text, signature):
    start = text.index(signature)
    brace = text.index("{", start + len(signature))
    depth = 0
    for match in JAVA_TOKEN.finditer(text, brace):
        if match[0] == "{":
            depth += 1
        elif match[0] == "}":
            depth -= 1
            if depth == 0:
                return text[start:match.end()]
    raise ValueError(f"Could not delimit Java method {signature}")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def smali_records(path):
    methods = {}
    current = None
    for line in path.read_text(encoding="utf-8").splitlines():
        cleaned = line.strip()
        if cleaned.startswith(".method "):
            _, *modifiers, current = cleaned.split()
            kind = next((kind for kind in ("abstract", "native") if kind in modifiers), "concrete")
            methods[current] = {"kind": kind, "instructions": [], "calls": [], "branches": 0, "catch_regions": 0}
        elif cleaned == ".end method":
            current = None
        elif current and cleaned and not cleaned.startswith(("#", ".")):
            methods[current]["instructions"].append(cleaned)
            op = cleaned.split()[0]
            if op.startswith("invoke-"):
                methods[current]["calls"].append(cleaned.rsplit("}, ", 1)[-1])
            if op.startswith(("if-", "goto")) or op in {"packed-switch", "sparse-switch"}:
                methods[current]["branches"] += 1
        elif current and cleaned.startswith((".catch ", ".catchall ")):
            methods[current]["catch_regions"] += 1
    return methods


def compare_methods(original, candidate):
    evidence = {}
    for signature in original:
        if signature not in candidate:
            continue
        lhs, rhs = original[signature], candidate[signature]
        evidence[signature] = {
            "instruction_text_identical": lhs["instructions"] == rhs["instructions"],
            "ordered_invocations_match": lhs["calls"] == rhs["calls"],
            "invocation_counts_match": Counter(lhs["calls"]) == Counter(rhs["calls"]),
            "branches": [lhs["branches"], rhs["branches"]],
            "catch_regions": [lhs["catch_regions"], rhs["catch_regions"]],
        }
    return evidence


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def prepare_sources(baseline, source, fixture, include_pointers_state=False, include_control_timing=False):
    full = []
    for relative in VERIFIED_DERIVATIONS:
        original = baseline / PACKAGE / relative
        text = original.read_text(encoding="utf-8")
        if "Method not decompiled" in text or "?? " in text:
            raise ValueError(f"Incomplete decompilation in {relative}")
        generated = source / PACKAGE / relative
        write(generated, text)
        full.append(generated)

    display_relative = PACKAGE / "display/DisplayResizeDebouncer.java"
    display = (baseline / display_relative).read_text(encoding="utf-8")
    if "new Thread(new b(this, 2))" not in display:
        raise ValueError("The display callback does not match the original dispatch")
    # The original synthetic dispatch invokes this.a() for this particular mode.
    display = display.replace("import defpackage.b;\n", "").replace("new Thread(new b(this, 2))", "new Thread(this::a)")
    write(source / display_relative, display)
    full.append(source / display_relative)

    stream_relative = PACKAGE / "device/Streamer.java"
    stream = (baseline / stream_relative).read_text(encoding="utf-8")
    if "AudioCodec audioCodec = this.b;" not in stream:
        raise ValueError("The Streamer field did not match the original interface type")
    stream = stream.replace("AudioCodec audioCodec = this.b;", "Codec audioCodec = this.b;")
    for signature in ("writeAudioHeader()", "writeDisableStream(boolean z)", "writeSessionMeta(int i, int i2, boolean z)", "writeVideoHeader()"):
        stream = stream.replace(f"{signature} {{", f"{signature} throws IOException {{", 1)
    write(source / stream_relative, stream)
    full.append(source / stream_relative)
    original_view = (baseline / PACKAGE / "control/g.java").read_text(encoding="utf-8")
    renderer_methods = (
        method_source(original_view, "public static Bitmap a()"),
        method_source(original_view, "public static Path f(float[][] fArr)"),
    )
    imports = "\n".join(f"import android.graphics.{name};" for name in (
        "Bitmap", "Canvas", "Color", "LinearGradient", "Paint", "Path", "Shader",
    ))
    header = f"package com.genymobile.scrcpy.control;\n\n{imports}\n\npublic abstract class g {{\n"
    view = source / PACKAGE / "control/g.java"
    write(view, header + "\n\n".join(renderer_methods) + "\n}\n")

    original_control = (baseline / PACKAGE / "control/ControlChannel.java").read_text(encoding="utf-8")
    methods = [
        method_source(original_control, signature) for signature in (
            "public static boolean e(long j)", "public static boolean g(long j)",
            "public static double i(double d, int i, int i2, boolean z)",
        )
    ]
    if include_control_timing:
        methods.append(method_source(original_control, "public static boolean f(a aVar, long j)"))
    send = method_source(original_control, "public void send(DeviceMessage deviceMessage)")
    methods.append(send.replace("send(DeviceMessage deviceMessage)", "send(DeviceMessage deviceMessage) throws java.io.IOException", 1))
    channel = source / PACKAGE / "control/ControlChannel.java"
    write(channel, "package com.genymobile.scrcpy.control;\n\nimport android.os.Process;\n\npublic abstract class ControlChannel {\n"
          + "public DeviceMessageWriter c;\npublic boolean l;\n"
          + "\n\n".join(methods) + "\n}\n")

    mapper = source / PACKAGE / "control/PositionMapper.java"
    raw_mapper = (baseline / PACKAGE / "control/PositionMapper.java").read_text(encoding="utf-8")
    map_body = method_source(raw_mapper, "public Point map(Position position)")
    old_flow = "                }\n            }\n            return null;"
    fixed_flow = "                } else {\n                    return null;\n                }\n            } else {\n                return null;\n            }"
    if map_body.count(old_flow) != 1:
        raise ValueError("PositionMapper does not have the expected lost branch")
    map_body = map_body.replace(old_flow, fixed_flow, 1)
    map_body = map_body.replace("this.a.equals(screenSize)", "((Object) this.a).equals(screenSize)", 1)
    original_round = ("return new Point((int) Math.round((x * ((double) this.b.getWidth())) / ((double) this.a.getWidth())), "
                      "(int) Math.round((y * ((double) this.b.getHeight())) / ((double) this.a.getHeight())));")
    recovered_round = ("double scaledX = (x * ((double) this.b.getWidth())) / ((double) this.a.getWidth());\n"
                       "            double scaledY = (y * ((double) this.b.getHeight())) / ((double) this.a.getHeight());\n"
                       "            return new Point((int) Math.round(scaledX), (int) Math.round(scaledY));")
    if original_round not in map_body:
        raise ValueError("PositionMapper does not contain the expected coordinate constructor")
    map_body = map_body.replace(original_round, recovered_round, 1)
    mapper_header = """package com.genymobile.scrcpy.control;
import com.genymobile.scrcpy.model.Point;
import com.genymobile.scrcpy.model.Position;
import com.genymobile.scrcpy.model.Size;
import com.genymobile.scrcpy.util.AffineMatrix;

public abstract class PositionMapper {
    public Size a;
    public Size b;
    public boolean c;
    public AffineMatrix d;
    public static volatile Size j;
    public abstract Point a(Position position, long timestamp, double x, double y);
"""
    mapper_methods = [method_source(raw_mapper, signature) for signature in (
        "public static Size getActiveVideoSize()", "public Size getVideoSize()",
    )]
    write(mapper, mapper_header + "\n\n".join([*mapper_methods, map_body]) + "\n}\n")
    if include_pointers_state:
        pointers = source / PACKAGE / "control/PointersState.java"
        raw_pointers = (baseline / PACKAGE / "control/PointersState.java").read_text(encoding="utf-8")
        # The original allocator exits its fallback scan as soon as b(i) succeeds.
        lost_exit = "if (b(i)) {\n                            iC = i;\n                        } else"
        if raw_pointers.count(lost_exit) != 1 or "Method not decompiled" in raw_pointers:
            raise ValueError("PointersState does not match the expected decompilation")
        write(pointers, raw_pointers.replace(lost_exit, lost_exit.replace("iC = i;", "iC = i;\n                            break;")))
        full.append(pointers)
    mapper_state = fixture / PACKAGE / "control/h.java"
    write(mapper_state, """package com.genymobile.scrcpy.control;
public abstract class h {
    public static boolean a;
    public static long[] b;
    public static boolean[] c;
    public static float[] d;
    public static float[] e;
    public static boolean[] f;
    public static float[] g;
    public static float[] h;
    public static float o;
    public static float p;
    public static boolean q;
    public static long r;
    public static float t;
    public static float u;
    public static long d(long pointerId) { throw new AssertionError("compile-time fixture"); }
}
""")

    task = source / PACKAGE / "control/c.java"
    write(task, CURSOR_TASK)
    # This declaration exists only in the compiler fixture, alongside the original rasterizer slice.
    write(fixture / PACKAGE / "control/g.java", view.read_text(encoding="utf-8").removesuffix("}\n")
          + "public static void m() { throw new AssertionError(\"compile-time fixture\"); }\n}\n")
    encoder = fixture / PACKAGE / "video/SurfaceEncoder.java"
    declarations = "\n".join(
        f"public static {kind} access${name}({args}) {{ throw new AssertionError(\"compile-time fixture\"); }}"
        for name, (kind, args) in ENCODER_SIGNATURES.items()
    )
    write(encoder, f"package com.genymobile.scrcpy.video;\npublic abstract class SurfaceEncoder {{\n{declarations}\n}}\n")
    return [*full, fixture / PACKAGE / "control/g.java", channel, mapper, task, encoder, mapper_state]


def command(arguments, log):
    result = subprocess.run(arguments, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=90)
    write(log, result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f"{Path(arguments[0]).name} failed, see {log}")


def smali_inventory(root):
    return {path.relative_to(root).as_posix(): path for path in root.rglob("*.smali")}


def run(args):
    output = args.output.resolve()
    source, fixtures = output / "java", output / "compile-fixtures"
    classes = output / "classes"
    classes.mkdir(parents=True, exist_ok=True)
    selected = prepare_sources(args.java_input, source, fixtures, include_pointers_state=args.include_pointers_state,
                               include_control_timing=args.include_control_timing)
    response = output / "javac.rsp"
    write(response, "\n".join(f'"{path.as_posix()}"' for path in selected) + "\n")
    classpath = os.pathsep.join(map(str, (args.android_jar.resolve(), args.upstream_types.resolve())))
    command(["javac", "-Xlint:-options", "-encoding", "UTF-8", "-source", "8", "-target", "8",
             "-classpath", classpath, "-d", str(classes), f"@{response}"], output / "javac.log")
    # Keep only the recoverable renderer methods in the compared g class.
    command(["javac", "-Xlint:-options", "-encoding", "UTF-8", "-source", "8", "-target", "8",
             "-classpath", classpath, "-d", str(classes), str(source / PACKAGE / "control/g.java")],
            output / "javac-renderer.log")
    # The unrelated encoder fixture never enters the comparison DEX.
    excluded = {classes / PACKAGE / name for name in ("video/SurfaceEncoder.class", "control/h.class")}
    subset_classes = output / "subset-classes"
    for path in classes.rglob("*.class"):
        if path in excluded:
            continue
        destination = subset_classes / path.relative_to(classes)
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, destination)
    archive = output / "cursor-java-candidates.jar"
    command(["jar", "cf", str(archive), "-C", str(subset_classes), "."], output / "jar.log")
    dex_out = output / "comparison-dex"
    dex_out.mkdir(exist_ok=True)
    # D8 is invoked through its Java entry point so arguments survive spaces on Windows.
    command(["java", "-cp", str(args.d8_jar.resolve()), "com.android.tools.r8.D8", "--min-api", "23",
             "--lib", str(args.android_jar.resolve()), "--classpath", str(args.upstream_types.resolve()),
             "--output", str(dex_out), str(archive)], output / "d8.log")
    smali_out = output / "comparison-smali"
    command(["java", "-cp", str(args.jadx_jar.resolve()), "com.android.tools.smali.baksmali.Main",
             "disassemble", "--api", "23", "--output", str(smali_out), str(dex_out / "classes.dex")], output / "baksmali.log")

    originals = smali_inventory(args.original_smali)
    new = smali_inventory(smali_out)
    provenance = None
    if args.original_jar:
        from_original = output / "original-jar-smali"
        command(["java", "-cp", str(args.jadx_jar.resolve()), "com.android.tools.smali.baksmali.Main",
                 "disassemble", "--api", "23", "--jobs", "4", "--output", str(from_original),
                 str(args.original_jar.resolve())], output / "baksmali-original.log")
        unpacked = smali_inventory(from_original)
        if not originals or {name: digest(path) for name, path in unpacked.items()} != {name: digest(path) for name, path in originals.items()}:
            raise ValueError("The input Smali differs from the JAR's original DEX")
        with ZipFile(args.original_jar) as archive:
            original_dex_sha = sha256(archive.read("classes.dex")).hexdigest()
        provenance = {"jar_sha256": digest(args.original_jar), "original_dex_sha256": original_dex_sha, "same_smali": True}
    report = {}
    for path, original in sorted(originals.items()):
        before = smali_records(original)
        candidate = new.get(path)
        after = smali_records(candidate) if candidate else {}
        concrete = {method: record for method, record in before.items() if record["kind"] == "concrete"}
        evidence = compare_methods(concrete, {method: record for method, record in after.items() if record["instructions"]})
        report[path] = {
            "original_sha256": digest(original), "original_method_count": len(before),
            "original_method_kinds": dict(Counter(record["kind"] for record in before.values())),
            "candidate_methods": evidence, "methods_without_candidate": sorted(before.keys() - evidence.keys()),
            "concrete_methods_without_candidate": sorted(concrete.keys() - evidence.keys()),
        }
    counts = Counter()
    for row in report.values():
        counts["original_methods"] += row["original_method_count"]
        for kind, count in row["original_method_kinds"].items():
            counts[f"original_{kind}_methods"] += count
        counts["compared_methods"] += len(row["candidate_methods"])
        counts["classes_with_compared_methods"] += bool(row["candidate_methods"])
        for result in row["candidate_methods"].values():
            counts["identical_method_instructions"] += result["instruction_text_identical"]
            counts["same_ordered_invocations"] += result["ordered_invocations_match"]
    summary = {"original_classes": len(originals), **counts}
    write(output / "manifest.json", json.dumps({"summary": summary, "provenance": provenance, "classes": report}, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(summary))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("java_input", type=Path)
    parser.add_argument("original_smali", type=Path)
    parser.add_argument("android_jar", type=Path)
    parser.add_argument("upstream_types", type=Path)
    parser.add_argument("d8_jar", type=Path)
    parser.add_argument("jadx_jar", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--original-jar", type=Path)
    parser.add_argument("--include-pointers-state", action="store_true")
    parser.add_argument("--include-control-timing", action="store_true")
    run(parser.parse_args())


if __name__ == "__main__":
    main()
