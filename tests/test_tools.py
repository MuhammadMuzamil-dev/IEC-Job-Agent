import unittest
from unittest.mock import Mock, patch

import tools


def make_job(**overrides):
    job = {
        "title": "Junior React Developer",
        "companyName": "Example Labs",
        "seniority": ["Entry-level", "Junior"],
        "employmentType": "Full Time",
        "locationRestrictions": ["Pakistan"],
        "timezoneRestrictions": [5],
        "categories": ["React-Developer", "JavaScript"],
        "description": (
            "<h2>Requirements</h2><ul>"
            "<li>JavaScript and React</li>"
            "<li>Node.js is preferred</li>"
            "<li>MySQL experience is required</li>"
            "</ul>"
        ),
        "excerpt": "Short summary only.",
        "applicationLink": "https://example.com/apply",
        "guid": "https://himalayas.app/jobs/example",
        "pubDate": 1795366709,
        "expiryDate": 1800550709,
        "minSalary": 1000,
        "maxSalary": 2000,
        "currency": "USD",
        "salaryPeriod": "monthly",
    }
    job.update(overrides)
    return job


class SearchJobsTests(unittest.TestCase):
    def mocked_response(self, jobs, total_count=None):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {
            "jobs": jobs,
            "totalCount": total_count if total_count is not None else len(jobs),
            "offset": 0,
            "limit": 20,
        }
        return response

    @patch("tools.requests.get")
    def test_includes_full_requirements_and_job_metadata(self, get):
        get.return_value = self.mocked_response([make_job()])

        result = tools.search_jobs("React")

        self.assertIn("MySQL experience is required", result)
        self.assertIn("Employment type: Full Time", result)
        self.assertIn("Seniority: Entry-level, Junior", result)
        self.assertIn("Location restrictions: Pakistan", result)
        self.assertIn("Categories: React-Developer, JavaScript", result)
        self.assertIn("Application link: https://example.com/apply", result)
        self.assertIn("Salary: USD 1000-2000 monthly", result)
        self.assertIn("Published:", result)
        self.assertIn("Expires:", result)
        self.assertIn("Job URL: https://himalayas.app/jobs/example", result)

    @patch("tools.requests.get")
    def test_description_is_cleaned_and_not_limited_to_old_300_character_excerpt(self, get):
        long_requirement = "Mandatory requirement: PostgreSQL and REST APIs. " * 20
        get.return_value = self.mocked_response([
            make_job(description=f"<h2>Requirements</h2><p>{long_requirement}</p>")
        ])

        result = tools.search_jobs("React")

        self.assertIn("Mandatory requirement: PostgreSQL and REST APIs.", result)
        self.assertNotIn("<h2>", result)
        self.assertNotIn("<p>", result)
        self.assertGreater(len(result), 300)

    @patch("tools.requests.get")
    def test_truncates_very_long_descriptions_with_a_warning(self, get):
        description = "<p>" + ("Detailed requirement. " * 500) + "</p>"
        get.return_value = self.mocked_response([make_job(description=description)])

        result = tools.search_jobs("React")

        self.assertIn("[Description truncated.", result)
        self.assertLess(len(result), 4500)

    @patch("tools.requests.get")
    def test_summarizes_large_country_and_timezone_restriction_lists(self, get):
        countries = ["Country " + str(index) for index in range(40)] + ["Pakistan"]
        offsets = list(range(-12, 15)) + [5.5, 5.75]
        get.return_value = self.mocked_response([
            make_job(locationRestrictions=countries, timezoneRestrictions=offsets)
        ])

        result = tools.search_jobs("React")

        self.assertIn("41 countries; Pakistan included", result)
        self.assertIn("UTC+5 included", result)
        self.assertNotIn("Country 0, Country 1", result)

    @patch("tools.requests.get")
    def test_reports_api_total_and_limits_displayed_results(self, get):
        jobs = [
            make_job(title=f"Junior React Developer {index}", guid=f"https://example.com/{index}")
            for index in range(8)
        ]
        get.return_value = self.mocked_response(jobs, total_count=115)

        result = tools.search_jobs("React")

        self.assertIn("115 matching jobs", result)
        self.assertIn("showing 6 of 8 jobs returned on this page", result)
        self.assertIn("Only the first 6 results", result)
        self.assertNotIn("Junior React Developer 6", result)

    @patch("tools.requests.get")
    def test_skips_titles_restricted_to_adults(self, get):
        get.return_value = self.mocked_response([
            make_job(title="Developer 18+"),
            make_job(title="Junior React Developer"),
        ])

        result = tools.search_jobs("React")

        self.assertNotIn("Developer 18+", result)
        self.assertIn("Junior React Developer", result)

    @patch("tools.requests.get")
    def test_returns_clear_message_when_no_jobs_exist(self, get):
        get.return_value = self.mocked_response([], total_count=0)

        result = tools.search_jobs("React")

        self.assertEqual(result, "No jobs found. Try a shorter or more general keyword.")

    @patch("tools.requests.get")
    def test_handles_missing_optional_metadata_without_crashing(self, get):
        minimal_job = {
            "title": "Junior JavaScript Developer",
            "companyName": "Example",
            "guid": "https://example.com/job",
        }
        get.return_value = self.mocked_response([minimal_job])

        result = tools.search_jobs("JavaScript")

        self.assertIn("Junior JavaScript Developer", result)
        self.assertIn("Seniority: Not specified", result)
        self.assertIn("Full description: Not provided", result)


if __name__ == "__main__":
    unittest.main()
