"""Unit test offline untuk AI Sawit Mandiri (tidak memerlukan Ollama aktif)."""
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parent.parent
CODE_DIR = ROOT / "code"
if str(CODE_DIR) not in sys.path:
    sys.path.insert(0, str(CODE_DIR))

import indexer  # noqa: E402
import rag  # noqa: E402
import retriever  # noqa: E402


def fake_embed(texts: list[str]) -> list[list[float]]:
    """Embedding deterministik sederhana berbasis kata kunci untuk pengujian offline."""
    vocab = ["ganoderma", "batang", "kuning", "pemupukan", "hujan", "fraksi", "panen", "cpo"]
    vectors = []
    for t in texts:
        low = t.lower()
        vec = [float(low.count(w)) for w in vocab]
        if sum(vec) == 0:
            vec[0] = 0.01
        vectors.append(vec)
    return vectors


class TestAISawitMandiri(unittest.TestCase):
    def test_split_text_creates_chunks(self):
        sample = ("Paragraf satu tentang sawit.\n\n" * 20).strip()
        chunks = indexer.split_text(sample, size=150, overlap=30)
        self.assertGreater(len(chunks), 1)
        for c in chunks:
            self.assertTrue(len(c) > 0)

    def test_incremental_index_and_search(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            kb = tmp_path / "knowledge"
            kb.mkdir()
            (kb / "01_ganoderma.md").write_text(
                "Penyakit busuk pangkal batang disebabkan Ganoderma dengan tajuk menguning.",
                encoding="utf-8",
            )
            (kb / "02_pupuk.md").write_text(
                "Pemupukan dilakukan saat awal musim hujan.",
                encoding="utf-8",
            )
            idx_file = tmp_path / "index" / "kb_index.json"

            with patch.object(indexer, "KB_DIR", kb), patch.object(indexer, "INDEX_FILE", idx_file):
                first = indexer.build_index(embed_fn=fake_embed, verbose=False)
                self.assertEqual(len(first["files"]), 2)
                self.assertEqual(len(first["chunks"]), 2)

                # Jalankan ulang tanpa perubahan -> tidak boleh re-embed
                calls = []

                def counting_embed(texts):
                    calls.append(texts)
                    return fake_embed(texts)

                second = indexer.build_index(embed_fn=counting_embed, verbose=False)
                self.assertEqual(calls, [])
                self.assertEqual(len(second["chunks"]), 2)

                # Pencarian semantik
                results = retriever.search("Apa gejala Ganoderma pada batang?", embed_fn=fake_embed, index=second)
                self.assertTrue(len(results) >= 1)
                self.assertEqual(results[0]["source"], "01_ganoderma.md")

    def test_rag_build_messages(self):
        contexts = [{"source": "03_hama_penyakit.md", "text": "Ganoderma menyerang pangkal batang."}]
        msgs = rag.build_messages("Apa ciri Ganoderma?", contexts, history=[{"role": "user", "content": "Halo"}])
        self.assertEqual(msgs[0]["role"], "system")
        self.assertIn("Asisten AI Sawit Mandiri", msgs[0]["content"])
        self.assertEqual(msgs[-1]["role"], "user")
        self.assertIn("03_hama_penyakit.md", msgs[-1]["content"])

    def test_knowledge_files_present(self):
        kb_files = sorted((ROOT / "knowledge").glob("*.md"))
        self.assertGreaterEqual(len(kb_files), 5)


if __name__ == "__main__":
    unittest.main()
