from pathlib import Path

import fitz


def load_pdfs(directory: Path) -> list[dict]:
    documents = []
    for pdf_path in sorted(directory.glob("*.pdf")):
        text_parts = []
        with fitz.open(pdf_path) as doc:
            for page in doc:
                text_parts.append(page.get_text())

        documents.append(
            {
                "text": "\n".join(text_parts),
                "source": f"manual:{pdf_path.name}",
                "metadata": {"type": "manual", "file": pdf_path.name},
            }
        )
    return documents
