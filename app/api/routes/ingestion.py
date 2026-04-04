from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.api.deps import get_orchestrator
from app.core.config import get_settings
from app.models.documents import DocumentActionResponse, DocumentIngestResponse, DocumentIngestTextRequest, DocumentListResponse

router = APIRouter(prefix='/ingestion', tags=['ingestion'])


@router.get('/documents', response_model=DocumentListResponse)
def list_documents(
    include_archived: bool = False,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> DocumentListResponse:
    return orchestrator.list_documents(include_archived=include_archived)


@router.post('/documents/{document_id}/archive', response_model=DocumentActionResponse)
def archive_document(
    document_id: str,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> DocumentActionResponse:
    try:
        return orchestrator.archive_document(document_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='Document not found.') from exc


@router.post('/documents/{document_id}/restore', response_model=DocumentActionResponse)
def restore_document(
    document_id: str,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> DocumentActionResponse:
    try:
        return orchestrator.restore_document(document_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='Document not found.') from exc


@router.delete('/documents/{document_id}', response_model=DocumentActionResponse)
def delete_document(
    document_id: str,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> DocumentActionResponse:
    try:
        return orchestrator.delete_document(document_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail='Document not found.') from exc


@router.post('/text', response_model=DocumentIngestResponse)
def ingest_text(
    request: DocumentIngestTextRequest,
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> DocumentIngestResponse:
    try:
        return orchestrator.ingest_text(request)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post('/upload', response_model=DocumentIngestResponse)
async def ingest_upload(
    file: UploadFile = File(...),
    source_type: str = Form('upload'),
    document_type: str = Form('auto'),
    language: str = Form('en'),
    tags: str = Form(''),
    auto_sync_pinecone: bool = Form(False),
    orchestrator: CareerCopilotOrchestrator = Depends(get_orchestrator),
) -> DocumentIngestResponse:
    try:
        raw = await file.read()
        max_size = get_settings().max_upload_size_mb * 1024 * 1024
        if not raw:
            raise ValueError('Uploaded file is empty.')
        if len(raw) > max_size:
            raise ValueError(f'Uploaded file exceeds the configured limit of {get_settings().max_upload_size_mb} MB.')
        return orchestrator.ingest_upload(
            filename=file.filename or 'uploaded_file',
            raw_bytes=raw,
            source_type=source_type,
            document_type=document_type,
            language=language,
            tags=[item.strip() for item in tags.split(',') if item.strip()],
            auto_sync_pinecone=auto_sync_pinecone,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
