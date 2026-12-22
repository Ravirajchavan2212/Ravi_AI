
from pathlib import Path


def load_text_file(file_path):
    """
    Read a text file and return its content.
    """

    path = Path(file_path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    if path.suffix.lower() not in [".txt", ".md"]:
        raise ValueError("Only TXT and Markdown files are supported.")

    content = path.read_text(encoding="utf-8")

    return content
