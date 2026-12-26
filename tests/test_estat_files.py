import unittest

from pipelines.estat_files import Tree, fill_labels, value
from pipelines.forestry import mushroom_items
from pipelines.special_forest_products import column_of, paths, unit_of

TREE = Tree(
    {
        "合計": ["魚類", "貝類"],
        "魚類": ["まぐろ類", "さんま", "その他の魚類"],
        "まぐろ類": ["くろまぐろ", "その他のまぐろ類"],
        "貝類": ["あさり類", "その他の貝類"],
    },
    skip={"天然産種苗採捕"},
)


class ResolveTest(unittest.TestCase):
    def test_totals_open_groups_from_the_outside(self):
        labels = ["計", "小計", "計", "くろまぐろ", "その他", "さんま", "その他", "小計", "あさり類", "その他"]
        self.assertEqual(
            TREE.resolve(labels),
            ["合計", "魚類", "まぐろ類", "くろまぐろ", "その他のまぐろ類", "さんま", "その他の魚類",
             "貝類", "あさり類", "その他の貝類"],
        )  # fmt: skip

    def test_repeated_item_ends_the_table(self):
        self.assertEqual(
            TREE.resolve(["計", "小計", "さんま", "天然産種苗採捕", "さんま"]), ["合計", "魚類", "さんま", None, None]
        )

    def test_unknown_label_stops(self):
        with self.assertRaisesRegex(RuntimeError, "知らない品目"):
            TREE.resolve(["計", "まだい"])


class CellTest(unittest.TestCase):
    def test_value(self):
        self.assertEqual(value("1,234"), (1234.0, None))
        self.assertEqual(value("Ｘ"), (None, "x"))
        self.assertEqual(value("－"), (None, "-"))
        with self.assertRaises(RuntimeError):
            value("")

    def test_unlabelled_value_stops(self):
        with self.assertRaisesRegex(RuntimeError, "見出しが無い"):
            fill_labels(["さんま", "", "あさり類"], ["1", "2", "3"], {})
        self.assertEqual(
            fill_labels(["さんま", "", "あさり類"], ["1", "2", "3"], {"さんま": ["その他"]}),
            ["さんま", "その他", "あさり類"],
        )


class MushroomTest(unittest.TestCase):
    def test_totals_on_either_side(self):
        dried = ["乾しいたけ", "乾しいたけ(生換算値)", "生しいたけ"]
        wood_ear = ["乾きくらげ類", "乾きくらげ類(生換算値)", "生きくらげ類"]
        self.assertEqual(
            mushroom_items([*dried, "計", "なめこ", *wood_ear, "計", "合計", "その他計", "総計"]),
            [*dried, "しいたけ", "なめこ", *wood_ear, "きくらげ類", None, "その他のきのこ", "合計"],
        )
        self.assertEqual(
            mushroom_items(["きのこ類合計", "計", "小計", *dried, "なめこ", "小計", *wood_ear, "その他計"]),
            ["合計", None, "しいたけ", *dried, "なめこ", "きくらげ類", *wood_ear, "その他のきのこ"],
        )


class SpecialForestProductTest(unittest.TestCase):
    def test_merged_headers_are_filled_within_their_group(self):
        header = [
            ["都道府県", "水わさび", None, None, "畑わさび", None],
            [None, "根茎", "葉柄", "計", "根茎", "栽培面積"],
        ]
        self.assertEqual(
            [column_of("wasabi", path) for path in paths(header)],
            [
                None,
                ("水わさび", "根茎"),
                ("水わさび", "葉柄"),
                ("水わさび", None),
                ("畑わさび", "根茎"),
                None,
            ],
        )

    def test_total_and_other_columns_get_item_names(self):
        self.assertEqual(column_of("bamboo", ("合計", "生産量")), ("竹", None))
        self.assertEqual(column_of("wild_plants", ("その他", "天然")), ("その他の山菜", "天然"))
        self.assertEqual(column_of("charcoal_white", ("その他",)), ("白炭", "その他"))

    def test_unknown_header_stops(self):
        with self.assertRaises(RuntimeError):
            column_of("wild_plants", ("新しい山菜", "計"))

    def test_unit_changes_with_the_year(self):
        self.assertEqual([unit_of("lacquer", "さかき", y) for y in (2009, 2010)], ["千本", "t"])


if __name__ == "__main__":
    unittest.main()
