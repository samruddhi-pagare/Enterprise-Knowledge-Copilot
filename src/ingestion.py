"""Turn PDF, DOCX, Markdown and text files into chunks that keep page and section."""
import re
from dataclasses import dataclass
from pathlib import Path

from . import config

SUPPORTED = {".pdf", ".docx", ".md", ".txt"}
# "3. Approval limits", "3.1 Meals" or "APPROVAL LIMITS"
HEADING = re.compile(r"^(\d+(\.\d+)*[.)]?\s+[A-Z].{0,70}|[A-Z][A-Z &/\-]{3,60})$")


@dataclass
class Block:
    page: int
    section: str
    text: str


@dataclass
class Chunk:
    source: str
    page: int
    section: str
    text: str


def extract(path: Path) -> list[Block]:
    suffix = path.suffix.lower()
    if suffix == ".pdf":
        return _from_lines(_pdf_lines(path), _plain_heading)
    if suffix == ".docx":
        return _docx(path)
    if suffix in {".md", ".txt"}:
        pages = path.read_text(encoding="utf-8", errors="replace").split("\f")
        lines = [(n, line) for n, page in enumerate(pages, 1) for line in page.splitlines()]
        return _from_lines(lines, _markdown_heading if suffix == ".md" else _plain_heading)
    raise ValueError(f"Unsupported file type: {path.name}")


def _markdown_heading(line: str) -> str | None:
    match = re.match(r"^#{1,6}\s+(.*)", line)
    return match.group(1).strip() if match else None


def _plain_heading(line: str) -> str | None:
    return line if HEADING.match(line) and not line.endswith((".", ":", ",", ";")) else None


def _pdf_lines(path: Path) -> list[tuple[int, str]]:
    from pypdf import PdfReader

    return [
        (number, line)
        for number, page in enumerate(PdfReader(path).pages, 1)
        for line in (page.extract_text() or "").splitlines()
    ]


def _from_lines(lines, heading_of) -> list[Block]:
    """Group consecutive lines that share a page and a section."""
    blocks: list[Block] = []
    section, page, buffer = "", 1, []

    def flush():
        text = " ".join(buffer).strip()
        if text:
            blocks.append(Block(page, section, text))
        buffer.clear()

    for number, raw in lines:
        line = raw.strip()
        if number != page:
            flush()
            page = number
        heading = heading_of(line)
        if heading:
            flush()
            section = heading
        elif line:
            buffer.append(line)
    flush()
    return blocks


def _docx(path: Path) -> list[Block]:
    """Word files have no fixed pages; only explicit page breaks are counted."""
    import docx
    from docx.table import Table

    lines: list[tuple[int, str]] = []
    headings: set[str] = set()
    page = 1
    for item in docx.Document(str(path)).iter_inner_content():
        if isinstance(item, Table):
            lines += [(page, " | ".join(c.text for c in row.cells)) for row in item.rows]
            continue
        if item.paragraph_format.page_break_before or item._p.xpath('.//w:br[@w:type="page"]'):
            page += 1
        if item.style.name.startswith(("Heading", "Title")):
            headings.add(item.text.strip())
        lines.append((page, item.text))
    return _from_lines(lines, lambda line: line if line in headings else None)


def chunk(source: str, blocks: list[Block], size: int = config.CHUNK_WORDS,
          overlap: int = config.CHUNK_OVERLAP) -> list[Chunk]:
    """Split each block into overlapping word windows. Never crosses a page or section."""
    chunks = []
    for block in blocks:
        words = block.text.split()
        for start in range(0, len(words), size - overlap):
            chunks.append(Chunk(source, block.page, block.section, " ".join(words[start:start + size])))
            if start + size >= len(words):
                break
    return chunks


def load_chunks(path: Path) -> list[Chunk]:
    return chunk(path.name, extract(path))
