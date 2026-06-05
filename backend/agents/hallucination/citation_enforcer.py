import re


CITATION_PATTERN = re.compile(r"\[SOURCE_\d+\]")


def enforce_citations(text: str, retrieved_context: list) -> str:
    paragraphs = re.split(r"\n\s*\n", text)
    cited_paragraphs = [paragraph for paragraph in paragraphs if CITATION_PATTERN.search(paragraph)]
    return "\n\n".join(paragraph.strip() for paragraph in cited_paragraphs if paragraph.strip())
