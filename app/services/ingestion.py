from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import BinaryIO
from uuid import uuid4

from app.repositories.profile_repository import ProfileRepository
from app.services.retrieval import infer_audience, infer_chunk_type, infer_role_family

CHUNK_TARGET = 900
CHUNK_OVERLAP = 120


@dataclass
class IngestionResult:
    document_id: str
    label: str
    source: str
    chunks_created: int


class IngestionService:
    def __init__(self, repository: ProfileRepository) -> None:
        self.repository = repository

    def _normalize_text(self, text: str) -> str:
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        text = re.sub(r'\n{3,}', '\n\n', text)
        return text.strip()

    def _chunk_text(self, text: str) -> list[str]:
        text = self._normalize_text(text)
        if not text:
            return []
        paragraphs = [part.strip() for part in re.split(r'\n\s*\n', text) if part.strip()]
        chunks: list[str] = []
        current = ''
        for paragraph in paragraphs:
            candidate = f'{current}\n\n{paragraph}'.strip() if current else paragraph
            if len(candidate) <= CHUNK_TARGET:
                current = candidate
                continue
            if current:
                chunks.append(current)
            if len(paragraph) <= CHUNK_TARGET:
                current = paragraph
                continue
            start = 0
            while start < len(paragraph):
                end = min(start + CHUNK_TARGET, len(paragraph))
                piece = paragraph[start:end].strip()
                if piece:
                    chunks.append(piece)
                if end >= len(paragraph):
                    break
                start = max(end - CHUNK_OVERLAP, start + 1)
            current = ''
        if current:
            chunks.append(current)
        return chunks

    def _extract_pdf_text(self, handle: BinaryIO) -> str:
        try:
            from pypdf import PdfReader
        except Exception as exc:  # pragma: no cover
            raise RuntimeError('pypdf is required to ingest PDF files.') from exc
        reader = PdfReader(handle)
        parts = []
        for page in reader.pages:
            parts.append(page.extract_text() or '')
        return '\n\n'.join(parts)

    def _extract_text(self, filename: str, raw_bytes: bytes) -> str:
        suffix = Path(filename).suffix.lower()
        if suffix in {'.txt', '.md', '.py', '.json', '.yaml', '.yml', '.csv'}:
            return raw_bytes.decode('utf-8', errors='ignore')
        if suffix == '.pdf':
            from io import BytesIO
            return self._extract_pdf_text(BytesIO(raw_bytes))
        raise ValueError(f'Unsupported file type: {suffix or "unknown"}')

    def _infer_document_type(self, filename_or_label: str, source_type: str) -> str:
        lowered = f'{filename_or_label} {source_type}'.lower()
        if 'recruiter' in lowered or 'talent' in lowered:
            return 'recruiter_thread'
        if 'job' in lowered or 'vacancy' in lowered or 'jd' in lowered:
            return 'job_description'
        if 'cv' in lowered or 'resume' in lowered:
            return 'cv'
        if 'project' in lowered:
            return 'project_notes'
        if 'study' in lowered or 'notes' in lowered or 'exam' in lowered:
            return 'study_note'
        return 'general_note'

    def ingest_text(
        self,
        *,
        label: str,
        text: str,
        source_type: str,
        document_type: str = 'general_note',
        language: str = 'en',
        tags: list[str] | None = None,
    ) -> IngestionResult:
        document_id = f'doc_{uuid4().hex[:12]}'
        chunks = self._chunk_text(text)
        runtime_chunks = []
        now = datetime.now(UTC).isoformat()
        if document_type == 'auto':
            document_type = self._infer_document_type(label, source_type)
        normalized_tags = sorted({tag.strip() for tag in (tags or []) if tag.strip()} | {document_type, source_type})
        role_family = infer_role_family(text, normalized_tags, document_type)
        chunk_ids: list[str] = []
        for index, chunk in enumerate(chunks, start=1):
            chunk_id = f'{document_id}_chunk_{index}'
            chunk_ids.append(chunk_id)
            runtime_chunks.append(
                {
                    'id': chunk_id,
                    'document_id': document_id,
                    'document_label': label,
                    'label': f'{label} — chunk {index}',
                    'source': f'uploaded:{source_type}',
                    'source_type': source_type,
                    'document_type': document_type,
                    'chunk_type': infer_chunk_type(label, chunk, document_type, normalized_tags),
                    'role_family': role_family,
                    'verified': True,
                    'audience': infer_audience(document_type),
                    'language': language,
                    'text': chunk,
                    'tags': normalized_tags,
                    'created_at': now,
                    'embedding_status': 'local_only',
                }
            )
        self.repository.add_runtime_chunks(runtime_chunks)
        self.repository.add_document_ingestion(
            {
                'document_id': document_id,
                'label': label,
                'source_type': source_type,
                'document_type': document_type,
                'language': language,
                'tags': normalized_tags,
                'chunk_count': len(runtime_chunks),
                'chunk_ids': chunk_ids,
                'extracted_text_length': len(text),
                'embedding_status': 'local_only',
                'status': 'active',
            }
        )
        return IngestionResult(document_id=document_id, label=label, source=f'uploaded:{source_type}', chunks_created=len(runtime_chunks))

    def ingest_upload(
        self,
        *,
        filename: str,
        raw_bytes: bytes,
        source_type: str,
        document_type: str = 'auto',
        language: str = 'en',
        tags: list[str] | None = None,
    ) -> IngestionResult:
        text = self._extract_text(filename, raw_bytes)
        if not text.strip():
            raise ValueError('No extractable text was found in the uploaded file.')
        if document_type == 'auto':
            document_type = self._infer_document_type(filename, source_type)
        return self.ingest_text(label=filename, text=text, source_type=source_type, document_type=document_type, language=language, tags=tags)
