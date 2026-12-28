from src.ingestion import Block, chunk, extract


def test_markdown_keeps_sections_and_page_breaks(tmp_path):
    path = tmp_path / "a.md"
    path.write_text("# Scope\nApplies to all.\n\f# Limits\nForty per day.\n", encoding="utf-8")
    assert [(b.page, b.section) for b in extract(path)] == [(1, "Scope"), (2, "Limits")]


def test_pdf_keeps_page_numbers(tmp_path):
    from reportlab.pdfgen import canvas

    path = tmp_path / "a.pdf"
    pdf = canvas.Canvas(str(path))
    for heading, body in [("1. Scope", "Applies to all staff."), ("2. Limits", "Forty per day.")]:
        pdf.drawString(72, 750, heading)
        pdf.drawString(72, 730, body)
        pdf.showPage()
    pdf.save()
    assert [(b.page, b.section, b.text) for b in extract(path)] == [
        (1, "1. Scope", "Applies to all staff."),
        (2, "2. Limits", "Forty per day."),
    ]


def test_docx_keeps_headings_and_explicit_page_breaks(tmp_path):
    import docx

    path = tmp_path / "a.docx"
    document = docx.Document()
    document.add_heading("Scope", level=1)
    document.add_paragraph("Applies to all.")
    document.add_page_break()
    document.add_heading("Limits", level=1)
    document.add_paragraph("Forty per day.")
    document.save(path)
    assert [(b.page, b.section) for b in extract(path)] == [(1, "Scope"), (2, "Limits")]


def test_chunks_overlap_and_stay_inside_their_block():
    words = " ".join(str(n) for n in range(25))
    chunks = chunk("a.md", [Block(2, "S", words)], size=10, overlap=3)
    assert [c.text.split()[0] for c in chunks] == ["0", "7", "14", "21"][: len(chunks)]
    assert chunks[0].text.split()[-3:] == chunks[1].text.split()[:3]
    assert chunks[-1].text.split()[-1] == "24"
    assert all(c.page == 2 and c.section == "S" for c in chunks)


def test_ingesting_a_folder_with_missing_documents_fails(tmp_path):
    import pytest

    from src import service
    from src.access import Directory
    from src.generation import Copilot

    (tmp_path / "docs").mkdir()
    (tmp_path / "manifest.json").write_text('{"gone.md": {"roles": ["employee"], "owner": "a"}}')
    (tmp_path / "users.json").write_text("{}")
    copilot = Copilot(None, Directory(tmp_path / "data"), None)
    with pytest.raises(ValueError, match="missing"):
        service.ingest_folder(copilot, tmp_path)
