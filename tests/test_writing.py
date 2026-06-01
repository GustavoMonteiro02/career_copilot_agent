import unittest

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.models.writing import RecruiterReplyRequest
from app.repositories.profile_repository import get_profile_repository


class WritingTests(unittest.TestCase):
    def setUp(self) -> None:
        self.orchestrator = CareerCopilotOrchestrator(get_profile_repository())

    def test_salary_strategy_is_used(self) -> None:
        request = RecruiterReplyRequest(
            recruiter_message='Hi Gustavo, what are your salary expectations for this senior automation role?',
            company='ExampleCo',
            job_title='Senior Automation Engineer',
        )
        response = self.orchestrator.generate_recruiter_reply(request)
        self.assertIn('gross salary range', response.draft.lower())
        self.assertGreater(len(response.sources_used), 0)
        self.assertEqual(response.approval.status, 'pending_approval')


if __name__ == '__main__':
    unittest.main()


class WritingTemplateTests(unittest.TestCase):
    def setUp(self) -> None:
        self.orchestrator = CareerCopilotOrchestrator(get_profile_repository())

    def test_saved_template_guides_fallback_output(self) -> None:
        request = RecruiterReplyRequest(
            recruiter_message='Hi Gustavo, are you available to discuss a Senior Automation Engineer role?',
            company='ExampleCo',
            job_title='Senior Automation Engineer',
            template_draft='Hello there,\n\nThanks for sharing the opportunity.\n\nBest regards,\nGustavo Monteiro',
        )
        response = self.orchestrator.generate_recruiter_reply(request)
        self.assertTrue(response.draft.startswith('Hello there,'))
        self.assertIn('Best regards,', response.draft)

