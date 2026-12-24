import unittest
from job_search import *
from unittest.mock import patch
PROFILE=extract_profile("""<section class="metrics">4 + Years of industry experience</section><section id="experience">React TypeScript Node.js Python Django enterprise mapping REST APIs</section><section id="stack">SQL AWS Git CURRENT FOCUS System design Cybersecurity</section>""")
def job(title="Software Engineer",location="Sydney",employment="Full-time",desc="Requirements: React, TypeScript, Node.js. Benefits: flexible work",remote=False):
    return raw_job("sample","Example Pty Ltd",title,location,employment,desc,"https://example.com/jobs/1",source="Fixture",remote=remote)
class Radar(unittest.TestCase):
    def test_profile(self):
        self.assertEqual(PROFILE["industryYears"],4)
        self.assertIn("GIS",PROFILE["experienceSkills"])
        self.assertIn("AWS",PROFILE["toolkitSkills"])
        self.assertNotIn("AWS",PROFILE["experienceSkills"])
        self.assertIn("System design",PROFILE["learningSkills"])
    def test_matching(self):
        j=match(job(),PROFILE,set())
        self.assertEqual(j["recommendation"],"Apply now")
        self.assertEqual(j["jobTypes"],["Full-time"])
        self.assertEqual(j["verification"],"lead")
    def test_gap(self):
        j=match(job(desc="Requirements: React, TypeScript, .NET, Docker"),PROFILE,set())
        self.assertEqual(j["recommendation"],"Apply with practice")
        self.assertIn("Docker",j["skillGaps"])
        self.assertTrue(j["practice"])
    def test_location(self):
        self.assertIsNone(match(job(location="New York",remote=True),PROFILE,set()))
        self.assertIsNotNone(match(job(location="Australia",remote=True),PROFILE,set()))
        self.assertIsNone(match(job(title="Sales Engineer"),PROFILE,set()))
    def test_types(self):
        self.assertEqual(employment_type("Fixed-term contract, part time",""),["Part-time","Contract"])
        self.assertEqual(employment_type("","Flexible hybrid working"),["Unspecified"])
    def test_no_evidence(self):
        self.assertEqual(match(job(desc=""),PROFILE,set())["recommendation"],"Review manually")
    def test_history(self):
        seed={"schemaVersion":1,"reports":[{"date":"2026-12-20","jobs":[]}]}
        live={"schemaVersion":1,"reports":[{"date":"2026-12-21","jobs":[]}]}
        self.assertEqual(len(merge_history(seed,live)),2)
    @patch("job_search.employer",return_value=[job()])
    @patch("job_search.jobicy",return_value=[])
    def test_full_pipeline(self,*_):
        report=run(PROFILE,[])["reports"][0]
        self.assertEqual(len(report["jobs"]),1)
        self.assertEqual(report["jobs"][0]["recommendation"],"Apply now")
        self.assertEqual(report["status"],"complete")
if __name__=="__main__": unittest.main()
