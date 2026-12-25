"""Regression tests for ConsequenceType enum.

This module tests:
- Tense-aware label properties (prompt_label, result_label)
- Color properties (prompt_color, result_color)
- Irregular verb handling (SET, EXISTS, UNCHANGED)

Reference: R05 §3.2 (05-test_definition_v0.md)
Reference: R06 §3.2 (06-dependency_analysis_v0.md)
Reference: R03 §2 (03-mutation_output_specification_v0.md)
"""

import unittest


class TestConsequenceTypeProperties(unittest.TestCase):
    """Tests for ConsequenceType tense-aware properties.

    Reference: R05 §3.2 - ConsequenceType Behavior test group
    """

    def test_all_types_have_prompt_label(self):
        """All ConsequenceType members should have prompt_label property."""
        from hatch.cli.cli_utils import ConsequenceType

        for ct in ConsequenceType:
            self.assertTrue(
                hasattr(ct, "prompt_label"), f"{ct.name} missing prompt_label property"
            )
            self.assertIsInstance(ct.prompt_label, str)
            self.assertTrue(
                len(ct.prompt_label) > 0, f"{ct.name}.prompt_label should not be empty"
            )

    def test_all_types_have_result_label(self):
        """All ConsequenceType members should have result_label property."""
        from hatch.cli.cli_utils import ConsequenceType

        for ct in ConsequenceType:
            self.assertTrue(
                hasattr(ct, "result_label"), f"{ct.name} missing result_label property"
            )
            self.assertIsInstance(ct.result_label, str)
            self.assertTrue(
                len(ct.result_label) > 0, f"{ct.name}.result_label should not be empty"
            )

    def test_all_types_have_prompt_color(self):
        """All ConsequenceType members should have prompt_color property."""
        from hatch.cli.cli_utils import ConsequenceType, Color

        for ct in ConsequenceType:
            self.assertTrue(
                hasattr(ct, "prompt_color"), f"{ct.name} missing prompt_color property"
            )
            self.assertIsInstance(ct.prompt_color, Color)

    def test_all_types_have_result_color(self):
        """All ConsequenceType members should have result_color property."""
        from hatch.cli.cli_utils import ConsequenceType, Color

        for ct in ConsequenceType:
            self.assertTrue(
                hasattr(ct, "result_color"), f"{ct.name} missing result_color property"
            )
            self.assertIsInstance(ct.result_color, Color)

    def test_irregular_verbs_prompt_equals_result(self):
        """Irregular verbs (SET, EXISTS, UNCHANGED) should have same prompt and result labels."""
        from hatch.cli.cli_utils import ConsequenceType

        irregular_verbs = [
            ConsequenceType.SET,
            ConsequenceType.EXISTS,
            ConsequenceType.UNCHANGED,
            ConsequenceType.INFO,
        ]

        for ct in irregular_verbs:
            self.assertEqual(
                ct.prompt_label,
                ct.result_label,
                f"{ct.name} is irregular: prompt_label should equal result_label",
            )

    def test_regular_verbs_result_ends_with_ed(self):
        """Regular verbs should have result_label ending with 'ED'."""
        from hatch.cli.cli_utils import ConsequenceType

        # Irregular verbs that don't follow -ED pattern
        irregular = {"SET", "EXISTS", "UNCHANGED", "INFO"}

        for ct in ConsequenceType:
            if ct.name not in irregular:
                self.assertTrue(
                    ct.result_label.endswith("ED"),
                    f"{ct.name}.result_label '{ct.result_label}' should end with 'ED'",
                )


if __name__ == "__main__":
    unittest.main()
