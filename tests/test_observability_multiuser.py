import unittest
from uuid import uuid4

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.models.documents import DocumentIngestTextRequest
from app.models.job_fit import JobFitRequest
from app.repositories.profile_repository import get_profile_repository


class MultiUserIsolationTests(unittest.TestCase):
    def test_runtime_documents_are_isolated_per_user(self) -> None:
        user_a = f'test-a-{uuid4().hex[:8]}'
        user_b = f'test-b-{uuid4().hex[:8]}'
        orch_a = CareerCopilotOrchestrator(get_profile_repository(user_a))
        orch_b = CareerCopilotOrchestrator(get_profile_repository(user_b))

        result = orch_a.ingest_text(DocumentIngestTextRequest(label='User A only', text='This is isolated runtime content for user A about recruiter workflows and AI engineering.', source_type='test'))
        docs_a = orch_a.list_documents(include_archived=True).documents
        docs_b = orch_b.list_documents(include_archived=True).documents
        self.assertTrue(any(doc.document_id == result.document_id for doc in docs_a))
        self.assertFalse(any(doc.document_id == result.document_id for doc in docs_b))


class GeneratedOutputPersistenceTests(unittest.TestCase):
    def test_job_fit_creates_generated_output_and_job_description(self) -> None:
        user_id = f'test-output-{uuid4().hex[:8]}'
        orch = CareerCopilotOrchestrator(get_profile_repository(user_id))
        response = orch.analyze_job_fit(JobFitRequest(job_title='AI Automation Engineer', company='ExampleCo', description='Looking for Python, AI agents, retrieval, automation, and documentation skills in a transparent team.'))
        outputs = orch.list_generated_outputs(request_type='job_fit')
        jobs = orch.list_job_descriptions()
        self.assertTrue(outputs)
        self.assertEqual(outputs[0].request_type, 'job_fit')
        self.assertTrue(jobs)
        self.assertEqual(jobs[0].title, 'AI Automation Engineer')
        self.assertGreaterEqual(response.numeric_score, 0)


if __name__ == '__main__':
    unittest.main()
