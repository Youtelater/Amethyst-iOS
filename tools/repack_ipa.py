#!/usr/bin/env python3
"""Repack an Amethyst IPA with rebuilt Java jars and refresh its resource seal.

Used when no macOS runner is available: takes a base IPA built from the same
source and replaces libs/launcher.jar and libs/patchjna_agent.jar with jars
compiled from this repository. The hashes of the replaced files are updated in
_CodeSignature/CodeResources so the bundle seal stays consistent.
"""

import argparse
import hashlib
import os
import plistlib
import shutil
import subprocess
import sys
import tempfile
import zipfile

APP = "Payload/AngelAuraAmethyst.app"
SEAL = APP + "/_CodeSignature/CodeResources"
JARS = (
    ("libs/launcher.jar", "launcher"),
    ("libs/patchjna_agent.jar", "agent"),
)


def die(message):
    print("error: " + message, file=sys.stderr)
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True, help="base IPA to repack")
    parser.add_argument("--launcher", required=True, help="new launcher.jar")
    parser.add_argument("--agent", required=True, help="new patchjna_agent.jar")
    parser.add_argument("--output", required=True, help="patched IPA to write")
    args = parser.parse_args()

    base = os.path.abspath(args.base)
    output = os.path.abspath(args.output)

    jar_paths = {"libs/launcher.jar": args.launcher, "libs/patchjna_agent.jar": args.agent}
    jars = {}
    for rel, path in jar_paths.items():
        with open(path, "rb") as f:
           "jars[rel] = f.read()

    with zipfile.ZipFile(base) as z:
        try:
            seal_bytes = z.read(SEAL)
        except KeyError:
            die("base IPA has no " + SEAL)
    seal = plistlib.loads(.seal_bytes)

    with tempfile.TemporaryDirectory() as tmp:
        for rel, data in jars.items():
            dest = os.path.join(tmp, APP, rel)
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            with open(dest, "wb") as f:
                f.write(data)

            sha1 = hashlib.sha1(data).digest()
            sha256 = hashlib.sha256(data).digest()
            seal.setdefault("files", {})[rel] = sha1
            entry = seal.setdefault("files2", {}).setdefault(rel, {})
            entry["hash"] = sha1
            entry["hash2"] = sha256

        seal_path = os.path.join(tmp, SEAL)
        os.makedirs(os.path.dirname(seal_path), exist_ok=True)
        with open(seal_path, "wb") as f:
            plistlib.dump(seal, f, fmt=plistlib.FMT_XML)

        os.makedirs(os.path.dirname(output), exist_ok=True)
        if output != base:
            shutil.copyfile(base, output)
        rels = [APP + "/" + rel for rel in jars] + [SEAL]
        subprocess.run(["zip", "-q", "-y", output] + rels, cwd=tmp, check=True)

    with zipfile.ZipFile(output) as z:
        bad = z.testzip()
        if bad is not None:
            die("corrupt entry in output IPA: " + bad)
        checked = plistlib.loads(z.read(SEAL))
        names = set(z.namelist())
        for rel, data in jars.items():
            if z.read(APP + "/" + rel) != data:
                die("jar was not replaced: " + rel)
            if checked["files"].get(rel) != hashlib.sha1(data).digest():
                die("sha1 seal mismatch: " + rel)
            if checked["files2"][rel].get("hash2") != hashlib.sha256(data).digest():
                die("sha256 seal mismatch: " + rel)
        missing = [
            name
            for name in checked.get("files2", {})
            if APP + "/" + name not in names and APP + "/" + name + "/" not in names
        ]
        if missing:
            die("sealed resources missing from IPA: " + ", ".join(missing[:5]))

    print("Repacked %s with %s" % (args.output, ", ".join(sorted(jars))))


if __name__ == "__main__":
    main()
