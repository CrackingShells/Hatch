"""Regression tests for Consequence dataclass and ResultReporter class.

This module tests:
- Consequence children are not shared between instances
- ResultReporter tracks consequences in order
- ConversionReport to ResultReporter mapping

Reference: R05 §3.3 (05-test_definition_v0.md) - Nested Consequence Invariants
Reference: R05 §3.2 (05-test_definition_v0.md) - ResultReporter State Management
Reference: R06 §3.3, §3.4 (06-dependency_analysis_v0.md)
"""

import unittest


class TestConsequence(unittest.TestCase):
    """Tests for Consequence dataclass invariants.

    Reference: R06 §3.3 - Consequence interface contract
    Reference: R04 §5.1 - Consequence data model invariants
    """

    def test_consequence_children_default_not_shared(self):
        """Each Consequence should have its own children list (no shared mutable default)."""
        from hatch.cli.cli_utils import Consequence, ConsequenceType

        c1 = Consequence(type=ConsequenceType.CREATE, message="First")
        c2 = Consequence(type=ConsequenceType.CREATE, message="Second")

        # Modify c1's children
        c1.children.append(Consequence(type=ConsequenceType.UPDATE, message="child"))

        # c2's children should still be empty
        self.assertEqual(len(c2.children), 0)


class TestResultReporter(unittest.TestCase):
    """Tests for ResultReporter state management.

    Reference: R05 §3.2 - ResultReporter State Management test group
    Reference: R06 §3.4 - ResultReporter interface contract
    """

    def test_result_reporter_consequences_tracked_in_order(self):
        """Consequences should be tracked in order of add() calls."""
        from hatch.cli.cli_utils import ResultReporter, ConsequenceType

        reporter = ResultReporter("test")
        reporter.add(ConsequenceType.CREATE, "First")
        reporter.add(ConsequenceType.REMOVE, "Second")
        reporter.add(ConsequenceType.UPDATE, "Third")

        self.assertEqual(len(reporter.consequences), 3)
        self.assertEqual(reporter.consequences[0].message, "First")
        self.assertEqual(reporter.consequences[1].message, "Second")
        self.assertEqual(reporter.consequences[2].message, "Third")


if __name__ == "__main__":
    unittest.main()


class TestConversionReportIntegration(unittest.TestCase):
    """Tests for ConversionReport → ResultReporter integration.

    Reference: R05 §3.5 - ConversionReport Integration test group
    Reference: R06 §3.5 - add_from_conversion_report interface
    Reference: R04 §1.2 - field operation → ConsequenceType mapping
    """

    def test_updated_maps_to_update_type(self):
        """FieldOperation 'UPDATED' should map to ConsequenceType.UPDATE."""
        from hatch.cli.cli_utils import ResultReporter, ConsequenceType
        from tests.test_data.fixtures.cli_reporter_fixtures import REPORT_SINGLE_UPDATE

        reporter = ResultReporter("test")
        reporter.add_from_conversion_report(REPORT_SINGLE_UPDATE)

        # Should have one resource consequence with one child
        self.assertEqual(len(reporter.consequences), 1)
        self.assertEqual(len(reporter.consequences[0].children), 1)
        self.assertEqual(
            reporter.consequences[0].children[0].type, ConsequenceType.UPDATE
        )

    def test_unsupported_maps_to_skip_type(self):
        """FieldOperation 'UNSUPPORTED' should map to ConsequenceType.SKIP."""
        from hatch.cli.cli_utils import ResultReporter, ConsequenceType
        from tests.test_data.fixtures.cli_reporter_fixtures import (
            REPORT_ALL_UNSUPPORTED,
        )

        reporter = ResultReporter("test")
        reporter.add_from_conversion_report(REPORT_ALL_UNSUPPORTED)

        # All children should be SKIP type
        for child in reporter.consequences[0].children:
            self.assertEqual(child.type, ConsequenceType.SKIP)

    def test_unchanged_maps_to_unchanged_type(self):
        """FieldOperation 'UNCHANGED' should map to ConsequenceType.UNCHANGED."""
        from hatch.cli.cli_utils import ResultReporter, ConsequenceType
        from tests.test_data.fixtures.cli_reporter_fixtures import REPORT_ALL_UNCHANGED

        reporter = ResultReporter("test")
        reporter.add_from_conversion_report(REPORT_ALL_UNCHANGED)

        # All children should be UNCHANGED type
        for child in reporter.consequences[0].children:
            self.assertEqual(child.type, ConsequenceType.UNCHANGED)

    def test_field_name_preserved_in_mapping(self):
        """Field name should be preserved in consequence message."""
        from hatch.cli.cli_utils import ResultReporter
        from tests.test_data.fixtures.cli_reporter_fixtures import REPORT_SINGLE_UPDATE

        reporter = ResultReporter("test")
        reporter.add_from_conversion_report(REPORT_SINGLE_UPDATE)

        child_message = reporter.consequences[0].children[0].message
        self.assertIn("command", child_message)

    def test_old_new_values_preserved(self):
        """Old and new values should be preserved in consequence message."""
        from hatch.cli.cli_utils import ResultReporter
        from tests.test_data.fixtures.cli_reporter_fixtures import (
            REPORT_MIXED_OPERATIONS,
        )

        reporter = ResultReporter("test")
        reporter.add_from_conversion_report(REPORT_MIXED_OPERATIONS)

        # Find the command field child (first one with UPDATED)
        command_child = reporter.consequences[0].children[0]
        self.assertIn("node", command_child.message)  # old value
        self.assertIn("python", command_child.message)  # new value

    def test_all_fields_mapped_no_data_loss(self):
        """All field operations should be mapped (no data loss)."""
        from hatch.cli.cli_utils import ResultReporter
        from tests.test_data.fixtures.cli_reporter_fixtures import (
            REPORT_MIXED_OPERATIONS,
        )

        reporter = ResultReporter("test")
        reporter.add_from_conversion_report(REPORT_MIXED_OPERATIONS)

        # REPORT_MIXED_OPERATIONS has 4 field operations
        self.assertEqual(len(reporter.consequences[0].children), 4)

    def test_empty_conversion_report_handled(self):
        """Empty ConversionReport should not raise exception."""
        from hatch.cli.cli_utils import ResultReporter
        from tests.test_data.fixtures.cli_reporter_fixtures import REPORT_EMPTY_FIELDS

        reporter = ResultReporter("test")
        # Should not raise
        reporter.add_from_conversion_report(REPORT_EMPTY_FIELDS)

        # Should have resource consequence with no children
        self.assertEqual(len(reporter.consequences), 1)
        self.assertEqual(len(reporter.consequences[0].children), 0)

    def test_resource_consequence_type_from_operation(self):
        """Resource consequence type should be derived from report.operation."""
        from hatch.cli.cli_utils import ResultReporter, ConsequenceType
        from tests.test_data.fixtures.cli_reporter_fixtures import (
            REPORT_SINGLE_UPDATE,  # operation="create"
            REPORT_MIXED_OPERATIONS,  # operation="update"
        )

        reporter1 = ResultReporter("test")
        reporter1.add_from_conversion_report(REPORT_SINGLE_UPDATE)
        # "create" operation should map to CONFIGURE (for MCP server creation)
        self.assertIn(
            reporter1.consequences[0].type,
            [ConsequenceType.CONFIGURE, ConsequenceType.CREATE],
        )

        reporter2 = ResultReporter("test")
        reporter2.add_from_conversion_report(REPORT_MIXED_OPERATIONS)
        # "update" operation should map to CONFIGURE or UPDATE
        self.assertIn(
            reporter2.consequences[0].type,
            [ConsequenceType.CONFIGURE, ConsequenceType.UPDATE],
        )

    def test_server_name_in_resource_message(self):
        """Server name should appear in resource consequence message."""
        from hatch.cli.cli_utils import ResultReporter
        from tests.test_data.fixtures.cli_reporter_fixtures import (
            REPORT_MIXED_OPERATIONS,
        )

        reporter = ResultReporter("test")
        reporter.add_from_conversion_report(REPORT_MIXED_OPERATIONS)

        self.assertIn("weather-server", reporter.consequences[0].message)

    def test_target_host_in_resource_message(self):
        """Target host should appear in resource consequence message."""
        from hatch.cli.cli_utils import ResultReporter
        from tests.test_data.fixtures.cli_reporter_fixtures import (
            REPORT_MIXED_OPERATIONS,
        )

        reporter = ResultReporter("test")
        reporter.add_from_conversion_report(REPORT_MIXED_OPERATIONS)

        self.assertIn("cursor", reporter.consequences[0].message.lower())


class TestReportError(unittest.TestCase):
    """Tests for ResultReporter.report_error() method.

    Reference: R13 §4.2.3 (13-error_message_formatting_v0.md)
    Reference: R13 §7 - Contracts & Invariants
    """

    def test_report_error_basic(self):
        """report_error should print [ERROR] prefix with summary."""
        from hatch.cli.cli_utils import ResultReporter
        import io
        import sys

        reporter = ResultReporter("test")

        # Capture stdout
        captured = io.StringIO()
        sys.stdout = captured
        try:
            reporter.report_error("Test error message")
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        self.assertIn("[ERROR]", output)
        self.assertIn("Test error message", output)

    def test_report_error_with_details(self):
        """report_error should print details with indentation."""
        from hatch.cli.cli_utils import ResultReporter
        import io
        import sys

        reporter = ResultReporter("test")

        captured = io.StringIO()
        sys.stdout = captured
        try:
            reporter.report_error("Summary", details=["Detail 1", "Detail 2"])
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        self.assertIn("Detail 1", output)
        self.assertIn("Detail 2", output)
        # Details should be indented (2 spaces)
        self.assertIn("  Detail 1", output)

    def test_report_error_empty_summary_no_output(self):
        """report_error with empty summary should produce no output."""
        from hatch.cli.cli_utils import ResultReporter
        import io
        import sys

        reporter = ResultReporter("test")

        captured = io.StringIO()
        sys.stdout = captured
        try:
            reporter.report_error("")
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        self.assertEqual(output, "")

    def test_report_error_no_color_in_non_tty(self):
        """report_error should not include ANSI codes when not in TTY."""
        from hatch.cli.cli_utils import ResultReporter
        import io
        import sys

        reporter = ResultReporter("test")

        # StringIO is not a TTY, so colors should be disabled
        captured = io.StringIO()
        sys.stdout = captured
        try:
            reporter.report_error("Test error")
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        # Should not contain ANSI escape codes
        self.assertNotIn("\033[", output)

    def test_report_error_none_details_handled(self):
        """report_error should handle None details gracefully."""
        from hatch.cli.cli_utils import ResultReporter
        import io
        import sys

        reporter = ResultReporter("test")

        captured = io.StringIO()
        sys.stdout = captured
        try:
            reporter.report_error("Test error", details=None)
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        self.assertIn("[ERROR]", output)
        self.assertIn("Test error", output)


class TestReportPartialSuccess(unittest.TestCase):
    """Tests for ResultReporter.report_partial_success() method.

    Reference: R13 §4.2.3 (13-error_message_formatting_v0.md)
    Reference: R13 §7 - Contracts & Invariants
    """

    def test_report_partial_success_basic(self):
        """report_partial_success should print [WARNING] prefix."""
        from hatch.cli.cli_utils import ResultReporter
        import io
        import sys

        reporter = ResultReporter("test")

        captured = io.StringIO()
        sys.stdout = captured
        try:
            reporter.report_partial_success(
                "Test summary", ["ok"], [("fail", "reason")]
            )
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        self.assertIn("[WARNING]", output)
        self.assertIn("Test summary", output)

    def test_report_partial_success_unicode_symbols(self):
        """report_partial_success should use ✓/✗ symbols in UTF-8 terminals."""
        from hatch.cli.cli_utils import ResultReporter, _supports_unicode
        import io
        import sys

        reporter = ResultReporter("test")

        captured = io.StringIO()
        sys.stdout = captured
        try:
            reporter.report_partial_success("Test", ["success"], [("fail", "reason")])
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        if _supports_unicode():
            self.assertIn("✓", output)
            self.assertIn("✗", output)
        else:
            self.assertIn("+", output)
            self.assertIn("x", output)

    def test_report_partial_success_ascii_fallback(self):
        """report_partial_success should use +/x in non-UTF8 terminals."""
        from hatch.cli.cli_utils import ResultReporter
        import io
        import sys
        import unittest.mock as mock

        reporter = ResultReporter("test")

        captured = io.StringIO()
        sys.stdout = captured
        try:
            # Mock _supports_unicode to return False
            with mock.patch(
                "hatch.cli.cli_utils._supports_unicode", return_value=False
            ):
                reporter.report_partial_success(
                    "Test", ["success"], [("fail", "reason")]
                )
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        self.assertIn("+", output)
        self.assertIn("x", output)

    def test_report_partial_success_summary_line(self):
        """report_partial_success should include summary line with counts."""
        from hatch.cli.cli_utils import ResultReporter
        import io
        import sys

        reporter = ResultReporter("test")

        captured = io.StringIO()
        sys.stdout = captured
        try:
            reporter.report_partial_success(
                "Test",
                ["ok1", "ok2"],
                [("fail1", "r1"), ("fail2", "r2"), ("fail3", "r3")],
            )
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        self.assertIn("Summary: 2/5 succeeded", output)

    def test_report_partial_success_no_color_in_non_tty(self):
        """report_partial_success should not include ANSI codes when not in TTY."""
        from hatch.cli.cli_utils import ResultReporter
        import io
        import sys

        reporter = ResultReporter("test")

        captured = io.StringIO()
        sys.stdout = captured
        try:
            reporter.report_partial_success("Test", ["ok"], [("fail", "reason")])
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        self.assertNotIn("\033[", output)

    def test_report_partial_success_failure_reason_shown(self):
        """report_partial_success should show failure reason after colon."""
        from hatch.cli.cli_utils import ResultReporter
        import io
        import sys

        reporter = ResultReporter("test")

        captured = io.StringIO()
        sys.stdout = captured
        try:
            reporter.report_partial_success(
                "Test", [], [("cursor", "Config file not found")]
            )
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        self.assertIn("cursor: Config file not found", output)

    def test_report_partial_success_empty_lists(self):
        """report_partial_success should handle empty success/failure lists."""
        from hatch.cli.cli_utils import ResultReporter
        import io
        import sys

        reporter = ResultReporter("test")

        captured = io.StringIO()
        sys.stdout = captured
        try:
            reporter.report_partial_success("Test", [], [])
        finally:
            sys.stdout = sys.__stdout__

        output = captured.getvalue()
        self.assertIn("[WARNING]", output)
        self.assertIn("Summary: 0/0 succeeded", output)
