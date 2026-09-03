from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile


MOD_ID = "plaincraft-towns-towers-c2me-compat"
VERSION = "0.1.0-local"
SOURCE_POOL = "data/kaisyn/worldgen/template_pool/village/common/decor/decor_grass_patches.json"


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest().upper()


def verify_towns_and_towers(path: Path) -> None:
    with zipfile.ZipFile(path) as archive:
        metadata = json.loads(archive.read("fabric.mod.json"))
        if metadata.get("id") != "t_and_t":
            raise RuntimeError("Unexpected Towns and Towers mod id")
        source = json.loads(archive.read(SOURCE_POOL))
    placements = [
        placement
        for weighted in source["elements"]
        for placement in weighted["element"]["feature"]["placement"]
    ]
    if not any(placement.get("type") == "minecraft:in_square" for placement in placements):
        raise RuntimeError("Installed Towns and Towers jar no longer has the targeted in_square pool")


def compile_source(project: Path, fabric_loader: Path, classes: Path, javac: Path) -> None:
    source = project / "src/main/java/local/plaincrafttownstowerscompat/PlainCraftTownsTowersCompat.java"
    classes.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            str(javac),
            "--release",
            "21",
            "-encoding",
            "UTF-8",
            "-classpath",
            str(fabric_loader),
            "-d",
            str(classes),
            str(source),
        ],
        check=True,
    )


def build_jar(project: Path, classes: Path, output: Path) -> None:
    resources = project / "src/main/resources"
    metadata = json.loads((resources / "fabric.mod.json").read_text(encoding="utf-8"))
    if metadata.get("id") != MOD_ID or metadata.get("version") != VERSION:
        raise RuntimeError("Unexpected compatibility patch metadata")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(delete=False, dir=output.parent, suffix=".jar") as temporary:
        temporary_path = Path(temporary.name)
    try:
        with zipfile.ZipFile(
                temporary_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
            for root in (resources, classes):
                for path in sorted(root.rglob("*")):
                    if path.is_file():
                        archive.write(path, path.relative_to(root).as_posix())
        os.replace(temporary_path, output)
    finally:
        temporary_path.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--towns-towers", required=True, type=Path)
    parser.add_argument("--fabric-loader", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    parser.add_argument(
        "--javac",
        type=Path,
        default=Path(r"C:\Program Files\Java\jdk-25.0.3\bin\javac.exe"),
    )
    arguments = parser.parse_args()
    project = Path(__file__).resolve().parent
    verify_towns_and_towers(arguments.towns_towers.resolve())
    classes = project / "build/classes"
    if classes.parent.exists():
        shutil.rmtree(classes.parent)
    compile_source(project, arguments.fabric_loader.resolve(), classes, arguments.javac.resolve())
    output = arguments.output.resolve()
    build_jar(project, classes, output)
    print(output)
    print("SHA-256=" + sha256(output))


if __name__ == "__main__":
    main()
