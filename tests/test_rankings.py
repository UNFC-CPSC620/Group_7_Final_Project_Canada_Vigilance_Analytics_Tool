import unittest

import pandas as pd

from canada_vigilance.analytics.rankings import rank_products, rank_reactions


class RankingTests(unittest.TestCase):
    def test_multiple_children_and_duplicates(self):
        drugs = pd.DataFrame({
            "REPORT_ID": [101, 101, 101],
            "DRUGNAME": ["Aspirin", "Aspirin", "Ibuprofen"],
        })
        reactions = pd.DataFrame({
            "REPORT_ID": [101, 101, 101, 101],
            "PT_NAME_ENG": ["Headache", "Headache", "Nausea", "Dizziness"],
        })
        self.assertEqual(
            rank_products(drugs).to_dict("records"),
            [{"DRUGNAME": term, "report_count": 1} for term in ["Aspirin", "Ibuprofen"]],
        )
        self.assertEqual(
            rank_reactions(reactions).to_dict("records"),
            [{"PT_NAME_ENG": term, "report_count": 1}
             for term in ["Dizziness", "Headache", "Nausea"]],
        )

    def test_product_counts_descend_then_ties_sort_by_label(self):
        drugs = pd.DataFrame({
            "REPORT_ID": [1, 2, 2, 3, 3, 4],
            "DRUGNAME": ["Z", "Z", "Z", "B", "A", "Z"],
        })
        ranked = rank_products(drugs)
        self.assertEqual(ranked["DRUGNAME"].tolist(), ["Z", "A", "B"])
        self.assertEqual(ranked["report_count"].tolist(), [3, 1, 1])

    def test_reactions_use_only_eligible_reports(self):
        reactions = pd.DataFrame({
            "REPORT_ID": [1, 1, 2, 3],
            "PT_NAME_ENG": ["Nausea", "Nausea", "Nausea", "Headache"],
        })
        selected = reactions.loc[reactions["REPORT_ID"].isin([1, 3])]
        self.assertEqual(rank_reactions(selected).set_index("PT_NAME_ENG")["report_count"].to_dict(),
                         {"Headache": 1, "Nausea": 1})

    def test_empty_and_missing_labels(self):
        drugs = pd.DataFrame({
            "REPORT_ID": [1, 2, 3, None],
            "DRUGNAME": [None, "", "   ", "Unknown ID"],
        })
        self.assertTrue(rank_products(drugs).empty)
        reactions = pd.DataFrame(columns=["REPORT_ID", "PT_NAME_ENG"])
        self.assertEqual(rank_reactions(reactions).columns.tolist(), ["PT_NAME_ENG", "report_count"])
        self.assertTrue(rank_reactions(reactions).empty)

    def test_label_whitespace_is_stripped_without_merging_case_variants(self):
        drugs = pd.DataFrame({
            "REPORT_ID": [1, 1, 2],
            "DRUGNAME": [" Aspirin ", "Aspirin", "ASPIRIN"],
        })
        self.assertEqual(rank_products(drugs).set_index("DRUGNAME")["report_count"].to_dict(),
                         {"ASPIRIN": 1, "Aspirin": 1})
