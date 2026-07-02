import os
from PyPDF2 import PdfReader


class PDFParseError(Exception):
    pass


def parse_pdf(pdf_path: str) -> str:
    if not os.path.exists(pdf_path):
        raise PDFParseError(f"文件不存在: {pdf_path}")
    
    if not pdf_path.lower().endswith('.pdf'):
        raise PDFParseError(f"文件不是 PDF 格式: {pdf_path}")
    
    try:
        reader = PdfReader(pdf_path)
    except Exception as e:
        raise PDFParseError(f"无法读取 PDF 文件: {str(e)}")
    
    if len(reader.pages) == 0:
        raise PDFParseError("PDF 文件为空")
    
    text = ""
    for page in reader.pages:
        page_text = page.extract_text()
        if page_text:
            text += page_text + "\n"
    
    if not text.strip():
        raise PDFParseError("PDF 文本内容为空")
    
    return text.strip()