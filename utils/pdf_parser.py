import PyPDF2
import re


def extract_text_from_pdf(file_path):
    """Extract raw text content from a PDF resume."""
    text = ""
    try:
        with open(file_path, "rb") as f:
            reader = PyPDF2.PdfReader(f)
            for page in reader.pages:
                page_text = page.extract_text()
                if page_text:
                    text += page_text + "\n"
    except Exception as e:
        raise ValueError(f"Could not read PDF: {e}")
    return clean_text(text)


def clean_text(text):
    """Normalize whitespace and remove noisy characters."""
    text = re.sub(r"\s+", " ", text)
    text = re.sub(r"[^\w\s.,;:@/+#-]", " ", text)
    return text.strip()


def extract_email(text):
    match = re.search(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)
    return match.group(0) if match else None


def extract_phone(text):
    match = re.search(r"(\+?\d{1,3}[-.\s]?)?\d{10}", text)
    return match.group(0) if match else None