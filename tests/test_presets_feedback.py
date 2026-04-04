import unittest

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.models.feedback import FeedbackRequest
from app.models.presets import PresetCreateRequest
from app.repositories.profile_repository import get_profile_repository


class PresetsAndFeedbackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.orchestrator = CareerCopilotOrchestrator(get_profile_repository())

    def test_can_create_preset(self) -> None:
        response = self.orchestrator.create_preset(
            PresetCreateRequest(
                kind='recruiter',
                name='Test recruiter preset',
                payload={'job_title': 'Automation Engineer', 'company': 'ExampleCo'},
            )
        )
        self.assertEqual(response.kind, 'recruiter')
        self.assertEqual(response.name, 'Test recruiter preset')
        presets = self.orchestrator.list_presets(kind='recruiter')
        self.assertTrue(any(item.id == response.id for item in presets.presets))

    def test_can_record_feedback(self) -> None:
        response = self.orchestrator.record_feedback(
            FeedbackRequest(
                workflow='recruiter',
                category='good',
                target_type='result',
                target_id='trace_test',
                profile_mode='senior-rpa-engineer',
                source_labels=['CV summary'],
            )
        )
        self.assertTrue(response.feedback_id.startswith('feedback_'))
        self.assertEqual(response.status, 'recorded')


if __name__ == '__main__':
    unittest.main()
