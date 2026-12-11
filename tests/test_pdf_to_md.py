"""Tests for PDF-to-Markdown conversion helpers."""

import importlib.util
import hashlib
import json
import sys
import tempfile
import types
import unittest
from pathlib import Path
from unittest import mock


MODULE_PATH = Path(__file__).resolve().parent.parent / "scripts" / "pdf_to_md" / "pdf_to_md.py"


def load_pdf_to_md_module():
    spec = importlib.util.spec_from_file_location("test_pdf_to_md_module", MODULE_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


class ConvertPdfTests(unittest.TestCase):
    def test_convert_pdf_normalizes_image_dir_to_string_for_fast_mode(self) -> None:
        module = load_pdf_to_md_module()
        fake_extractor = types.SimpleNamespace()

        fast_mock = mock.Mock(return_value="markdown")
        fake_extractor.extract_pdf_fast = fast_mock

        with mock.patch.dict(sys.modules, {"extractor": fake_extractor}):
            with tempfile.TemporaryDirectory() as temp_dir:
                image_dir = Path(temp_dir) / "images"
                result = module.convert_pdf(
                    "example.pdf",
                    image_dir=image_dir,
                    show_progress=False,
                    docling=False,
                )

        self.assertEqual(result, "markdown")
        self.assertEqual(fast_mock.call_args.kwargs["image_dir"], str(image_dir))

    def test_convert_pdf_normalizes_image_dir_to_string_for_docling_mode(self) -> None:
        module = load_pdf_to_md_module()
        fake_extractor = types.SimpleNamespace()

        docling_mock = mock.Mock(return_value=("markdown", []))
        fake_extractor.extract_pdf_docling = docling_mock

        with mock.patch.dict(sys.modules, {"extractor": fake_extractor}):
            with tempfile.TemporaryDirectory() as temp_dir:
                image_dir = Path(temp_dir) / "images"
                result = module.convert_pdf(
                    "example.pdf",
                    image_dir=image_dir,
                    show_progress=False,
                    docling=True,
                )

        self.assertEqual(result, "markdown")
        self.assertEqual(docling_mock.call_args.kwargs["output_dir"], str(image_dir))


class ExtractionProvenanceTests(unittest.TestCase):
    def test_provenance_hashes_the_whole_source_and_records_backend_versions(self) -> None:
        module = load_pdf_to_md_module()
        versions = {"pymupdf": "1.27.2.3", "pymupdf4llm": "0.3.4", "tabulate": "0.9.0"}
        original = b"a" * 65536 + b"original middle" + b"z" * 65536

        with tempfile.TemporaryDirectory() as temp_dir:
            pdf = Path(temp_dir) / "source.pdf"
            pdf.write_bytes(original)
            config = module.ExtractionConfig(pdf_path=str(pdf))
            with mock.patch.object(module, "version", side_effect=versions.__getitem__):
                first = module.get_extraction_provenance(config)
                pdf.write_bytes(original.replace(b"original middle", b"modified middle"))
                second = module.get_extraction_provenance(config)

        self.assertEqual(first["source_sha256"], hashlib.sha256(original).hexdigest())
        self.assertNotEqual(first["source_sha256"], second["source_sha256"])
        self.assertEqual(first["dependency_versions"], versions)
        self.assertEqual(first["python_version"], module.platform.python_version())

    def test_docling_provenance_records_the_selected_backend(self) -> None:
        module = load_pdf_to_md_module()
        versions = {"pymupdf": "test-pdf", "docling": "test-docling", "docling-core": "test-core"}

        with tempfile.TemporaryDirectory() as temp_dir:
            pdf = Path(temp_dir) / "source.pdf"
            pdf.write_bytes(b"source content")
            config = module.ExtractionConfig(pdf_path=str(pdf), docling=True)
            with mock.patch.object(module, "version", side_effect=versions.__getitem__):
                metadata = module.get_extraction_provenance(config)

        self.assertEqual(metadata["dependency_versions"], versions)

    def test_cached_output_keeps_original_provenance(self) -> None:
        module = load_pdf_to_md_module()
        fake_extractor = types.SimpleNamespace(EXTRACTOR_VERSION="test-extractor")

        with tempfile.TemporaryDirectory() as temp_dir:
            pdf = Path(temp_dir) / "source.pdf"
            pdf.write_bytes(b"source content")
            config = module.ExtractionConfig(pdf_path=str(pdf))
            cache = module.CacheManager(Path(temp_dir) / "cache")
            key = cache.get_key(config)
            result = module.ExtractionResult("extracted content", None, 1)
            with mock.patch.dict(sys.modules, {"extractor": fake_extractor}):
                with mock.patch.object(module, "version", return_value="original-version"):
                    cache.save(key, result, config)
            saved = json.loads((cache._get_dir(key) / "metadata.json").read_text())

            with mock.patch.object(module, "version", return_value="new-version") as lookup:
                loaded = cache.load(key)
                output = module.add_metadata_header(
                    loaded.markdown, str(pdf), loaded.total_pages,
                    cached=True, metadata=loaded.metadata,
                )
                lookup.assert_not_called()

        self.assertEqual(loaded.metadata, saved)
        self.assertEqual(result.metadata, saved)
        self.assertIn('extraction_mode: "fast"', output)
        self.assertIn('extractor_version: "test-extractor"', output)
        self.assertIn(f'source_sha256: "{saved["source_sha256"]}"', output)
        self.assertIn(f'extracted_at: {saved["cached_at"]}', output)
        self.assertIn("original-version", output)
        self.assertNotIn("new-version", output)

    def test_legacy_cache_provenance_is_not_invented(self) -> None:
        module = load_pdf_to_md_module()
        with tempfile.TemporaryDirectory() as temp_dir:
            cache = module.CacheManager(Path(temp_dir))
            entry = cache._get_dir("legacy")
            entry.mkdir()
            (entry / "full_output.md").write_text("legacy content")
            (entry / "metadata.json").write_text(json.dumps({
                "total_pages": 1, "mode": "fast", "extractor_version": "old-extractor",
            }))
            loaded = cache.load("legacy")
            with mock.patch.object(module, "version") as lookup:
                output = module.add_metadata_header(
                    loaded.markdown, "source.pdf", loaded.total_pages,
                    cached=True, metadata=loaded.metadata,
                )
                lookup.assert_not_called()

        self.assertIn("source_sha256: null", output)
        self.assertIn("dependency_versions: null", output)
        self.assertIn("python_version: null", output)
        self.assertIn('extractor_version: "old-extractor"', output)
        self.assertIn("from_cache: true", output)


if __name__ == "__main__":
    unittest.main()
