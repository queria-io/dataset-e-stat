"""週次監視の更新日照合。"""

import io
import json
import unittest
from datetime import date
from unittest.mock import patch
from urllib.parse import parse_qs, urlparse

import yaml

from scripts import check_local_updates as local
from scripts import check_new_tables as new


def page(rows, next_key=None):
    listing = {"TABLE_INF": rows, "RESULT_INF": {"NEXT_KEY": next_key}}
    data = {"GET_STATS_LIST": {"RESULT": {"STATUS": 0}, "DATALIST_INF": listing}}
    return io.BytesIO(json.dumps(data).encode())


class UpdatesTest(unittest.TestCase):
    def test_migration_checks_all_years(self):
        group = yaml.safe_load((local.ROOT / "local_tables.yml").read_text())["groups"]["migration_od"]
        rows = [{"@id": t["stats_data_id"], "UPDATED_DATE": str(t["updated_date"])} for t in group["tables"]]
        rows[-1]["UPDATED_DATE"] = {"$": "2026-12-01"}
        with patch("urllib.request.urlopen", side_effect=[page(rows[:-1], len(rows)), page(rows[-1])]) as get:
            lines = local.changed_tables("unused", group)
        self.assertEqual(len(lines), 1)
        self.assertIn(rows[-1]["@id"], lines[0])
        self.assertIn("2026-12-01", lines[0])
        self.assertEqual(get.call_count, 2)
        query = parse_qs(urlparse(get.call_args.args[0]).query)
        self.assertNotIn("updatedDate", query)
        self.assertEqual(query["startPosition"], [str(len(rows))])
        self.assertEqual(query["statsCode"], ["00200523"])

    def test_missing_date_and_missing_table_use_individual_lookup(self):
        group = {"list_stats_code": "x", "tables": [
            {"stats_data_id": "a", "updated_date": "old"},
            {"stats_data_id": "b", "updated_date": "old"},
            {"stats_data_id": "c", "watch": False},
        ]}
        with patch("urllib.request.urlopen", return_value=page({"@id": "a"})), \
                patch.object(local, "updated_date", return_value="old") as individual:
            self.assertEqual(local.changed_tables("unused", group), [])
        self.assertEqual([c.args[1] for c in individual.call_args_list], ["a", "b"])

    def test_repeated_page_fails(self):
        with patch("urllib.request.urlopen", return_value=page({"@id":"x"}, 1)):
            with self.assertRaisesRegex(RuntimeError, "NEXT_KEY"):
                new.tables("unused", "x", 1)

    def test_new_tables_keeps_date_filter(self):
        with patch("urllib.request.urlopen", return_value=page({"@id":"x"})) as get:
            new.tables("unused", "x", 1, date(2026, 11, 3), date(2026, 11, 9))
        self.assertIn("updatedDate=20261103-20261109", get.call_args.args[0])
