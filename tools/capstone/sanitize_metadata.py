"""Remove PowerPoint collaboration history without changing presentation content."""

from __future__ import annotations

import argparse
import posixpath
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path


def sanitize(source: Path, destination: Path) -> list[str]:
    if source.resolve() == destination.resolve():
        raise ValueError("Use a separate output file; preserve the original before replacement")
    with zipfile.ZipFile(source) as original:
        names = original.namelist()
        if len(set(names)) != len(names):
            raise ValueError("Duplicate package members")
        removed = {name for name in names if name.startswith("ppt/changesInfos/")}
        with zipfile.ZipFile(destination, "x") as output:
            output.comment = original.comment
            for entry in original.infolist():
                if entry.filename in removed:
                    continue
                data = original.read(entry)
                if entry.filename == "[Content_Types].xml" or entry.filename.endswith(".rels"):
                    document = ET.fromstring(data)
                    changed = False
                    for child in list(document):
                        if entry.filename == "[Content_Types].xml":
                            target = child.get("PartName", "").lstrip("/")
                        elif child.get("TargetMode") != "External":
                            parent = posixpath.dirname(posixpath.dirname(entry.filename))
                            target = posixpath.normpath(
                                posixpath.join(parent, child.get("Target", ""))
                            ).lstrip("/")
                        else:
                            continue
                        if target in removed:
                            document.remove(child)
                            changed = True
                    if changed:
                        data = ET.tostring(document, encoding="utf-8", xml_declaration=True)
                output.writestr(entry, data)
    return sorted(removed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    removed = sanitize(args.source, args.destination)
    print(f"Removed {len(removed)} collaboration-history part(s); slides and notes unchanged.")
