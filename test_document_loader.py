from rag.document_loader import load_text_file


def test_load_text_file(tmp_path):
    sample = tmp_path / "sample.txt"
    sample.write_text("Hello Ravi AI!", encoding="utf-8")

    content = load_text_file(sample)

    assert content == "Hello Ravi AI!"


def test_missing_file():
    import pytest

    with pytest.raises(FileNotFoundError):
        load_text_file("missing_sample.txt")


def test_unsupported_file(tmp_path):
    import pytest

    sample = tmp_path / "sample.pdf"
    sample.write_text("Test", encoding="utf-8")

    with pytest.raises(ValueError):
        load_text_file(sample)