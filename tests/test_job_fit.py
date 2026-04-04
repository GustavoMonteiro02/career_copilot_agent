import unittest

from app.agents.orchestrator import CareerCopilotOrchestrator
from app.models.job_fit import JobFitRequest
from app.repositories.profile_repository import get_profile_repository


class JobFitTests(unittest.TestCase):
    def setUp(self) -> None:
        self.orchestrator = CareerCopilotOrchestrator(get_profile_repository())

    def test_uipath_role_scores_well(self) -> None:
        request = JobFitRequest(
            job_title='Senior UiPath Automation Engineer',
            description='We are looking for a senior UiPath automation engineer with stakeholder management, documentation, and Python or AI exposure. Great culture, transparent leadership, and growth opportunities.',
            company='ExampleCo',
        )
        response = self.orchestrator.analyze_job_fit(request)
        self.assertGreaterEqual(response.numeric_score, 65)
        self.assertIn(response.rating, {'green', 'yellow'})
        self.assertTrue(any('automation' in item.lower() or 'uipath' in item.lower() for item in response.matched_strengths))
        self.assertTrue(response.score_breakdown)
        self.assertIn(response.confidence, {'low', 'medium', 'high'})


if __name__ == '__main__':
    unittest.main()
