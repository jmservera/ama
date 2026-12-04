"""Focused tests for presentation collaboration-history removal."""

import tempfile
import unittest
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

from sanitize_metadata import sanitize


class SanitizeMetadataTest(unittest.TestCase):
    def test_removes_history_and_references_preserving_content(self):
        parts = {
            "[Content_Types].xml": (
                b'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                b'<Override PartName="/ppt/changesInfos/changesInfo1.xml" ContentType="history"/>'
                b'<Override PartName="/ppt/slides/slide1.xml" ContentType="slide"/></Types>'
            ),
            "ppt/_rels/presentation.xml.rels": (
                b'<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                b'<Relationship Id="history" Target="changesInfos/changesInfo1.xml"/>'
                b'<Relationship Id="slide" Target="slides/slide1.xml"/>'
                b"</Relationships>"
            ),
            "ppt/changesInfos/changesInfo1.xml": b'<history userId="author@example.invalid"/>',
            "ppt/slides/slide1.xml": b"<slide>Keep this exact content.</slide>",
            "ppt/notesSlides/notesSlide1.xml": b"<notes>Keep the evidence.</notes>",
            "ppt/media/image1.png": b"\x89PNG\r\n\x1a\n",
        }
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "original.pptx"
            cleaned = Path(directory) / "cleaned.pptx"
            repeated = Path(directory) / "repeated.pptx"
            with zipfile.ZipFile(source, "x") as archive:
                for name, content in parts.items():
                    archive.writestr(name, content)
            self.assertEqual(["ppt/changesInfos/changesInfo1.xml"], sanitize(source, cleaned))
            with zipfile.ZipFile(cleaned) as archive:
                self.assertNotIn("ppt/changesInfos/changesInfo1.xml", archive.namelist())
                for name in (
                    "ppt/slides/slide1.xml",
                    "ppt/notesSlides/notesSlide1.xml",
                    "ppt/media/image1.png",
                ):
                    self.assertEqual(parts[name], archive.read(name))
                types = ET.fromstring(archive.read("[Content_Types].xml"))
                self.assertEqual(["/ppt/slides/slide1.xml"], [e.get("PartName") for e in types])
                relationships = ET.fromstring(archive.read("ppt/_rels/presentation.xml.rels"))
                self.assertEqual(["slide"], [e.get("Id") for e in relationships])
            self.assertEqual([], sanitize(cleaned, repeated))
            self.assertEqual(cleaned.read_bytes(), repeated.read_bytes())

    def test_refuses_in_place_or_existing_destination(self):
        with tempfile.TemporaryDirectory() as directory:
            source = Path(directory) / "original.pptx"
            with zipfile.ZipFile(source, "x") as archive:
                archive.writestr("ppt/slides/slide1.xml", "<slide/>")
            original = source.read_bytes()
            with self.assertRaises(ValueError):
                sanitize(source, source)
            destination = Path(directory) / "existing.pptx"
            destination.write_bytes(b"keep")
            with self.assertRaises(FileExistsError):
                sanitize(source, destination)
            self.assertEqual(original, source.read_bytes())
            self.assertEqual(b"keep", destination.read_bytes())


if __name__ == "__main__":
    unittest.main()
