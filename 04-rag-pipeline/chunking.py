"""Semantic chunking theo cấu trúc Markdown heading."""

import re
from dataclasses import dataclass


@dataclass
class Chunk:
    content: str
    doc_id: str
    title: str
    section: str
    subsection: str
    source: str
    language: str = "vi"
    line_start: int = 0
    line_end: int = 0


# Cấu hình chunking tối ưu
CHUNK_CONFIG = {
    "chunk_size": 800,       # tokens (optimal 600–1000)
    "overlap": 120,          # tokens overlap
    "min_chunk_size": 100,
    "max_chunk_size": 1500,
}


def parse_sections(text: str) -> list[dict]:
    """Parse Markdown theo heading levels → danh sách sections."""
    sections = []
    current = {"level": 0, "title": "Introduction", "content": "", "line_start": 1}
    lines = text.split("\n")

    for i, line in enumerate(lines, start=1):
        heading_match = re.match(r"^(#{1,6})\s+(.+)$", line)
        if heading_match:
            # Lưu section trước
            if current["content"].strip():
                current["line_end"] = i - 1
                sections.append(current.copy())

            level = len(heading_match.group(1))
            title = heading_match.group(2).strip()
            current = {
                "level": level,
                "title": title,
                "content": "",
                "line_start": i,
            }
        else:
            current["content"] += line + "\n"

    # Section cuối
    if current["content"].strip():
        current["line_end"] = len(lines)
        sections.append(current)

    return sections


def chunk_section(section: dict, doc_id: str, source: str) -> list[Chunk]:
    """Chunk một section, giữ overlap giữa các chunk."""
    content = section["content"].strip()
    if not content:
        return []

    words = content.split()
    if len(words) <= CHUNK_CONFIG["max_chunk_size"]:
        return [
            Chunk(
                content=content,
                doc_id=doc_id,
                title=section["title"],
                section=section["title"],
                subsection="",
                source=source,
                line_start=section["line_start"],
                line_end=section.get("line_end", 0),
            )
        ]

    # Split thành nhiều chunk có overlap
    chunks = []
    step = CHUNK_CONFIG["chunk_size"] - CHUNK_CONFIG["overlap"]
    for start in range(0, len(words), step):
        end = min(start + CHUNK_CONFIG["chunk_size"], len(words))
        chunk_text = " ".join(words[start:end])

        if len(chunk_text.split()) < CHUNK_CONFIG["min_chunk_size"]:
            # Chunk quá nhỏ → merge vào chunk trước
            if chunks:
                chunks[-1].content += " " + chunk_text
            continue

        chunks.append(
            Chunk(
                content=chunk_text,
                doc_id=doc_id,
                title=section["title"],
                section=section["title"],
                subsection=f"part_{len(chunks) + 1}",
                source=source,
                line_start=section["line_start"],
                line_end=section.get("line_end", 0),
            )
        )

        if end >= len(words):
            break

    return chunks


def chunk_document(text: str, doc_id: str, source: str) -> list[Chunk]:
    """Chunk toàn bộ document: parse sections → chunk từng section."""
    sections = parse_sections(text)
    all_chunks = []
    for section in sections:
        all_chunks.extend(chunk_section(section, doc_id, source))
    return all_chunks
