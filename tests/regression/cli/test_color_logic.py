"""Regression tests for color detection and enable/disable logic.

This module tests:
- True color (24-bit) terminal detection
- Color enable/disable decision logic (TTY, NO_COLOR)

Reference: R05 §3.4 (05-test_definition_v0.md)

Test Groups:
    TestTrueColorDetection: True color terminal detection
    TestColorsEnabled: Color enable/disable decision logic
"""

import os
import sys
import unittest
from unittest.mock import patch


class TestTrueColorDetection(unittest.TestCase):
    """Tests for true color (24-bit) terminal detection.

    Reference: R12 §7.2 (12-enhancing_colors_v0.md) - True color detection tests
    """

    def test_truecolor_detection_colorterm_truecolor(self):
        """True color should be detected when COLORTERM=truecolor."""
        from hatch.cli.cli_utils import _supports_truecolor

        with patch.dict(os.environ, {"COLORTERM": "truecolor"}, clear=True):
            self.assertTrue(_supports_truecolor())

    def test_truecolor_detection_colorterm_24bit(self):
        """True color should be detected when COLORTERM=24bit."""
        from hatch.cli.cli_utils import _supports_truecolor

        with patch.dict(os.environ, {"COLORTERM": "24bit"}, clear=True):
            self.assertTrue(_supports_truecolor())

    def test_truecolor_detection_term_program_iterm(self):
        """True color should be detected for iTerm.app."""
        from hatch.cli.cli_utils import _supports_truecolor

        with patch.dict(os.environ, {"TERM_PROGRAM": "iTerm.app"}, clear=True):
            self.assertTrue(_supports_truecolor())

    def test_truecolor_detection_term_program_vscode(self):
        """True color should be detected for VS Code terminal."""
        from hatch.cli.cli_utils import _supports_truecolor

        with patch.dict(os.environ, {"TERM_PROGRAM": "vscode"}, clear=True):
            self.assertTrue(_supports_truecolor())

    def test_truecolor_detection_windows_terminal(self):
        """True color should be detected for Windows Terminal (WT_SESSION)."""
        from hatch.cli.cli_utils import _supports_truecolor

        with patch.dict(os.environ, {"WT_SESSION": "some-session-id"}, clear=True):
            self.assertTrue(_supports_truecolor())

    def test_truecolor_detection_fallback_false(self):
        """True color should return False when no indicators present."""
        from hatch.cli.cli_utils import _supports_truecolor

        # Clear all true color indicators
        clean_env = {}
        with patch.dict(os.environ, clean_env, clear=True):
            self.assertFalse(_supports_truecolor())


class TestHighlightFunction(unittest.TestCase):
    """Tests for highlight() utility function.

    Reference: R12 §3.3 (12-enhancing_colors_v0.md) - Bold modifier
    """

    def test_highlight_with_colors_enabled(self):
        """highlight() should apply bold + amber when colors enabled."""
        from hatch.cli.cli_utils import highlight, Color

        env_without_no_color = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
        with patch.dict(os.environ, env_without_no_color, clear=True):
            with patch.object(sys.stdout, "isatty", return_value=True):
                result = highlight("test-entity")

                # Should contain bold escape
                self.assertIn("\033[1m", result)
                # Should contain amber color
                self.assertIn(Color.AMBER.value, result)
                # Should contain reset
                self.assertIn(Color.RESET.value, result)
                # Should contain the text
                self.assertIn("test-entity", result)

    def test_highlight_with_colors_disabled(self):
        """highlight() should return plain text when colors disabled."""
        from hatch.cli.cli_utils import highlight

        with patch.dict(os.environ, {"NO_COLOR": "1"}):
            result = highlight("test-entity")

            # Should be plain text without ANSI codes
            self.assertEqual(result, "test-entity")
            self.assertNotIn("\033[", result)

    def test_highlight_non_tty(self):
        """highlight() should return plain text in non-TTY mode."""
        from hatch.cli.cli_utils import highlight

        env_without_no_color = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
        with patch.dict(os.environ, env_without_no_color, clear=True):
            with patch.object(sys.stdout, "isatty", return_value=False):
                result = highlight("test-entity")

                # Should be plain text
                self.assertEqual(result, "test-entity")


class TestColorsEnabled(unittest.TestCase):
    """Tests for color enable/disable decision logic.

    Reference: R05 §3.4 - Color Enable/Disable Logic test group
    """

    def test_colors_disabled_when_no_color_set(self):
        """Colors should be disabled when NO_COLOR=1."""
        from hatch.cli.cli_utils import _colors_enabled

        with patch.dict(os.environ, {"NO_COLOR": "1"}):
            self.assertFalse(_colors_enabled())

    def test_colors_disabled_when_no_color_truthy(self):
        """Colors should be disabled when NO_COLOR=true."""
        from hatch.cli.cli_utils import _colors_enabled

        with patch.dict(os.environ, {"NO_COLOR": "true"}):
            self.assertFalse(_colors_enabled())

    def test_colors_enabled_when_no_color_empty(self):
        """Colors should be enabled when NO_COLOR is empty string (if TTY)."""
        from hatch.cli.cli_utils import _colors_enabled

        with patch.dict(os.environ, {"NO_COLOR": ""}, clear=False):
            with patch.object(sys.stdout, "isatty", return_value=True):
                self.assertTrue(_colors_enabled())

    def test_colors_enabled_when_no_color_unset(self):
        """Colors should be enabled when NO_COLOR is not set (if TTY)."""
        from hatch.cli.cli_utils import _colors_enabled

        env_without_no_color = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
        with patch.dict(os.environ, env_without_no_color, clear=True):
            with patch.object(sys.stdout, "isatty", return_value=True):
                self.assertTrue(_colors_enabled())

    def test_colors_disabled_when_not_tty(self):
        """Colors should be disabled when stdout is not a TTY."""
        from hatch.cli.cli_utils import _colors_enabled

        env_without_no_color = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
        with patch.dict(os.environ, env_without_no_color, clear=True):
            with patch.object(sys.stdout, "isatty", return_value=False):
                self.assertFalse(_colors_enabled())

    def test_colors_enabled_when_tty_and_no_no_color(self):
        """Colors should be enabled when TTY and NO_COLOR not set."""
        from hatch.cli.cli_utils import _colors_enabled

        env_without_no_color = {k: v for k, v in os.environ.items() if k != "NO_COLOR"}
        with patch.dict(os.environ, env_without_no_color, clear=True):
            with patch.object(sys.stdout, "isatty", return_value=True):
                self.assertTrue(_colors_enabled())


if __name__ == "__main__":
    unittest.main()
