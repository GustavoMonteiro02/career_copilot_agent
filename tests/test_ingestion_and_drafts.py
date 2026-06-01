import unittest

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.models.documents import DocumentIngestTextRequest
from app.repositories.profile_repository import get_profile_repository


class IngestionAndDraftTests(unittest.TestCase):
    def setUp(self) -> None:
        self.orchestrator = CareerCopilotOrchestrator(get_profile_repository())

    def test_text_ingestion_adds_documents(self) -> None:
        result = self.orchestrator.ingest_text(DocumentIngestTextRequest(label='Test notes', text='This is a recruiter note about AI engineering, Python, LangChain, and UiPath work.', source_type='test'))
        self.assertGreaterEqual(result.chunks_created, 1)
        documents = self.orchestrator.list_documents()
        self.assertTrue(any(doc.document_id == result.document_id for doc in documents.documents))


if __name__ == '__main__':
    unittest.main()


class DocumentLifecycleTests(unittest.TestCase):
    def setUp(self) -> None:
        self.orchestrator = CareerCopilotOrchestrator(get_profile_repository())

    def test_document_can_be_archived_and_deleted(self) -> None:
        result = self.orchestrator.ingest_text(DocumentIngestTextRequest(label='Lifecycle notes', text='This note should be archived and then deleted from runtime retrieval. It includes enough text to pass validation.', source_type='test'))
        self.orchestrator.archive_document(result.document_id)
        active_docs = self.orchestrator.list_documents().documents
        self.assertFalse(any(doc.document_id == result.document_id for doc in active_docs))
        all_docs = self.orchestrator.list_documents(include_archived=True).documents
        self.assertTrue(any(doc.document_id == result.document_id and doc.status == 'archived' for doc in all_docs))
        self.orchestrator.delete_document(result.document_id)
        all_docs_after_delete = self.orchestrator.list_documents(include_archived=True).documents
        self.assertFalse(any(doc.document_id == result.document_id for doc in all_docs_after_delete))

