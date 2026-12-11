import unittest

from opencreator.analytics import campaign_summary, engagement_rate


class AnalyticsTests(unittest.TestCase):
    def test_engagement_rate(self):
        self.assertEqual(engagement_rate(10, 5, 5, 100), 20.0)

    def test_zero_impressions(self):
        self.assertEqual(engagement_rate(10, 5, 5, 0), 0.0)

    def test_negative_metrics_are_ignored(self):
        self.assertEqual(engagement_rate(-10, 5, 0, 100), 5.0)

    def test_campaign_summary_uses_weighted_total(self):
        result = campaign_summary([
            {"impressions": 100, "likes": 10, "comments": 5, "shares": 5, "clicks": 8},
            {"impressions": 100, "likes": 5, "comments": 5, "shares": 0, "clicks": 2},
        ])
        self.assertEqual(result["impressions"], 200)
        self.assertEqual(result["clicks"], 10)
        self.assertEqual(result["engagement_rate"], 15.0)

    def test_empty_campaign_summary(self):
        result = campaign_summary([])
        self.assertEqual(result["impressions"], 0)
        self.assertEqual(result["engagement_rate"], 0.0)


if __name__ == "__main__":
    unittest.main()
