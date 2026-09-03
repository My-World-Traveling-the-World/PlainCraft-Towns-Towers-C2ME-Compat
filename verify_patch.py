from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import zipfile


POOL = "resourcepacks/towns_towers_c2me_compat/data/kaisyn/worldgen/template_pool/village/common/decor/decor_grass_patches.json"


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("jar", type=Path)
    arguments = parser.parse_args()
    with zipfile.ZipFile(arguments.jar) as archive:
        metadata = json.loads(archive.read("fabric.mod.json"))
        pool = json.loads(archive.read(POOL))
        entrypoint = archive.read(
            "local/plaincrafttownstowerscompat/PlainCraftTownsTowersCompat.class"
        )
    if metadata.get("id") != "plaincraft-towns-towers-c2me-compat":
        raise RuntimeError("Unexpected mod id")
    if metadata.get("version") != "0.1.0-local":
        raise RuntimeError("Unexpected mod version")
    if pool.get("fallback") != "minecraft:empty":
        raise RuntimeError("Unsafe self fallback remains")
    placements = [
        placement
        for weighted in pool["elements"]
        for placement in weighted["element"]["feature"]["placement"]
    ]
    if any(placement.get("type") == "minecraft:in_square" for placement in placements):
        raise RuntimeError("Unsafe in_square placement remains")
    counts = [placement.get("count") for placement in placements if placement.get("type") == "minecraft:count"]
    if counts != [4, 2]:
        raise RuntimeError(f"Unexpected safe decoration counts: {counts}")
    for marker in (b"ALWAYS_ENABLED", b"registerBuiltinResourcePack", b"t_and_t"):
        if marker not in entrypoint:
            raise RuntimeError(f"Missing entrypoint marker: {marker!r}")
    print(arguments.jar.resolve())
    print("SHA-256=" + sha256(arguments.jar.resolve()))
    print("safePoolCounts=4,2; inSquare=0; fallback=minecraft:empty")


if __name__ == "__main__":
    main()
