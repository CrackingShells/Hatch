"""Unit tests for MCP Host Adapter protocol compliance.

Test IDs: AP-05, AP-06 (per 02-test_architecture_rebuild_v0.md)
Scope: No None values in serialized output; host type to adapter mapping.
"""

import unittest

from hatch.mcp_host_config.models import MCPServerConfig, MCPHostType
from hatch.mcp_host_config.adapters import (
    get_adapter,
    AugmentAdapter,
    ClaudeAdapter,
    CodexAdapter,
    CursorAdapter,
    GeminiAdapter,
    KiroAdapter,
    LMStudioAdapter,
    MistralVibeAdapter,
    VSCodeAdapter,
)
from hatch.mcp_host_config.adapters.opencode import OpenCodeAdapter

# All adapter classes to test
ALL_ADAPTERS = [
    AugmentAdapter,
    ClaudeAdapter,
    CodexAdapter,
    CursorAdapter,
    GeminiAdapter,
    KiroAdapter,
    LMStudioAdapter,
    MistralVibeAdapter,
    OpenCodeAdapter,
    VSCodeAdapter,
]

# Map host types to their expected adapter classes
HOST_ADAPTER_MAP = {
    MCPHostType.AUGMENT: AugmentAdapter,
    MCPHostType.CLAUDE_DESKTOP: ClaudeAdapter,
    MCPHostType.CLAUDE_CODE: ClaudeAdapter,
    MCPHostType.CODEX: CodexAdapter,
    MCPHostType.CURSOR: CursorAdapter,
    MCPHostType.GEMINI: GeminiAdapter,
    MCPHostType.KIRO: KiroAdapter,
    MCPHostType.LMSTUDIO: LMStudioAdapter,
    MCPHostType.MISTRAL_VIBE: MistralVibeAdapter,
    MCPHostType.OPENCODE: OpenCodeAdapter,
    MCPHostType.VSCODE: VSCodeAdapter,
}


class TestAdapterProtocol(unittest.TestCase):
    """Tests for adapter protocol compliance (AP-05, AP-06)."""

    def test_AP05_serialize_never_returns_none_values(self):
        """AP-05: `serialize()` returns no None values."""
        config = MCPServerConfig(name="test-server", command="python")

        for adapter_cls in ALL_ADAPTERS:
            adapter = adapter_cls()
            with self.subTest(adapter=adapter_cls.__name__):
                result = adapter.serialize(config)
                for key, value in result.items():
                    self.assertIsNotNone(
                        value,
                        f"{adapter_cls.__name__}.serialize() returned None for '{key}'",
                    )

    def test_AP06_get_adapter_returns_correct_type(self):
        """AP-06: get_adapter() returns correct adapter for each host type."""
        for host_type, expected_cls in HOST_ADAPTER_MAP.items():
            with self.subTest(host=host_type.value):
                adapter = get_adapter(host_type)
                self.assertIsInstance(
                    adapter,
                    expected_cls,
                    f"get_adapter({host_type}) returned {type(adapter)}, expected {expected_cls}",
                )


if __name__ == "__main__":
    unittest.main()
