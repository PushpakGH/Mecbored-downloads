import unittest
from archive_metrics import merge_downloads, merge_views


class MetricsTests(unittest.TestCase):
    def test_downloads_keep_deleted_assets_and_do_not_double_count(self):
        history = {}
        release = [{'tag_name': 'v1', 'assets': [{'id': 1, 'name': 'Mecbored-Windows.zip', 'download_count': 7}]}]
        self.assertEqual(merge_downloads(history, release, '2026-12-03T01:00:00Z'), 7)
        self.assertEqual(merge_downloads(history, release, '2026-12-03T02:00:00Z'), 7)
        self.assertEqual(len(history['snapshots']), 1)
        self.assertEqual(merge_downloads(history, [], '2026-12-04T01:00:00Z'), 7)
        release[0]['assets'][0]['download_count'] = 6
        self.assertEqual(merge_downloads(history, release, '2026-12-04T02:00:00Z'), 7)

    def test_rolling_views_replace_dates(self):
        history = {}
        merge_views(history, {'views': [{'timestamp': '2026-12-03T00:00:00Z', 'count': 3, 'uniques': 2}]})
        merge_views(history, {'views': [{'timestamp': '2026-12-03T00:00:00Z', 'count': 4, 'uniques': 2}]})
        self.assertEqual(history['2026-12-03']['views'], 4)
        merge_views(history, {'views': []})
        self.assertEqual(len(history), 1)


if __name__ == '__main__':
    unittest.main()
