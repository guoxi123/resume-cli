import pytest
import os
from resume_cli.pdf_parser import parse_pdf, PDFParseError


def test_parse_pdf_file_not_exists(tmp_path):
    non_existent_file = str(tmp_path / "nonexistent.pdf")
    with pytest.raises(PDFParseError, match="文件不存在"):
        parse_pdf(non_existent_file)


def test_parse_pdf_not_pdf_file(tmp_path):
    txt_file = tmp_path / "test.txt"
    txt_file.write_text("Hello", encoding='utf-8')
    with pytest.raises(PDFParseError, match="文件不是 PDF 格式"):
        parse_pdf(str(txt_file))