"""
MCP host strategy implementations with decorator-based registration.

This module provides concrete implementations of host strategies for all
supported MCP hosts including Claude family, Cursor family, and independent
strategies with decorator registration following Hatchling patterns.
"""

import platform
import json
import re
import tomllib  # Python 3.11+ built-in
import tomli_w  # TOML writing
from pathlib import Path
from typing import Optional, Dict, Any, Callable, TextIO
import logging

from .host_management import MCPHostStrategy, register_host_strategy
from .models import MCPHostType, MCPServerConfig, HostConfiguration
from .backup import MCPHostConfigBackupManager, AtomicFileOperations
from .adapters import get_adapter
from .adapters.opencode import OpenCodeAdapter

logger = logging.getLogger(__name__)


def _merge_server_table(
    config: HostConfiguration,
    serialize: Callable[[str, MCPServerConfig], Any],
) -> Dict[str, Any]:
    """Build the server table to write, keeping untargeted entries as read.

    Writes rewrite the whole server table. Re-serializing every server would
    drop entries Hatch cannot decode and strip fields Hatch does not model, so
    only servers an operation added are serialized; every other entry read
    from the file goes back verbatim, in file order, and removed ones go.
    """
    table: Dict[str, Any] = {}
    for name, raw in config.raw_entries.items():
        if not config.is_targeted(name):
            table[name] = raw
        elif name in config.servers:
            table[name] = serialize(name, config.servers[name])
    for name, server_config in config.servers.items():
        if name not in table and (
            config.is_targeted(name) or name not in config.raw_entries
        ):
            table[name] = serialize(name, server_config)
    return table


class ClaudeHostStrategy(MCPHostStrategy):
    """Base strategy for Claude family hosts with shared patterns."""

    def __init__(self):
        self.company_origin = "Anthropic"
        self.config_format = "claude_format"

    def get_adapter_host_name(self) -> str:
        """Return the adapter host name for this strategy.

        Subclasses should override to return their specific adapter host name.
        Default is 'claude-desktop' for backward compatibility.
        """
        return "claude-desktop"

    def get_config_key(self) -> str:
        """Claude family uses 'mcpServers' key."""
        return "mcpServers"

    def validate_server_config(self, server_config: MCPServerConfig) -> bool:
        """Claude family validation - accepts any valid command or URL.

        Claude Desktop accepts both absolute and relative paths for commands.
        Commands are resolved at runtime using the system PATH, similar to
        how shell commands work. This validation only checks that either a
        command or URL is provided, not the path format.
        """
        # Accept local servers (command-based)
        if server_config.command:
            return True
        # Accept remote servers (URL-based)
        if server_config.url:
            return True
        # Reject if neither command nor URL is provided
        return False

    def _preserve_claude_settings(
        self, existing_config: Dict, new_servers: Dict
    ) -> Dict:
        """Preserve Claude-specific settings when updating configuration."""
        # Preserve non-MCP settings like theme, auto_update, etc.
        preserved_config = existing_config.copy()
        preserved_config[self.get_config_key()] = new_servers
        return preserved_config

    def read_configuration(self) -> HostConfiguration:
        """Read Claude configuration file."""
        config_path = self.get_config_path()
        if not config_path or not config_path.exists():
            return HostConfiguration()

        try:
            with open(config_path, "r") as f:
                config_data = json.load(f)

            # Extract MCP servers from Claude configuration
            mcp_servers = config_data.get(self.get_config_key(), {})

            # Convert to MCPServerConfig objects
            servers = {}
            raw_entries = dict(mcp_servers)
            for name, server_data in mcp_servers.items():
                try:
                    servers[name] = MCPServerConfig(**server_data)
                except Exception as e:
                    logger.warning(
                        f"Keeping undecodable server config {name} as-is: {e}"
                    )

            return HostConfiguration(servers=servers, raw_entries=raw_entries)

        except Exception as e:
            logger.error(f"Failed to read Claude configuration: {e}")
            return HostConfiguration()

    def write_configuration(
        self, config: HostConfiguration, no_backup: bool = False
    ) -> bool:
        """Write Claude configuration file using adapter-based serialization."""
        config_path = self.get_config_path()
        if not config_path:
            return False

        try:
            # Ensure parent directory exists
            config_path.parent.mkdir(parents=True, exist_ok=True)

            # Read existing configuration to preserve non-MCP settings
            existing_config = {}
            if config_path.exists():
                try:
                    with open(config_path, "r") as f:
                        existing_config = json.load(f)
                except Exception:
                    pass  # Start with empty config if read fails

            # Use adapter for serialization (includes validation and field filtering)
            adapter = get_adapter(self.get_adapter_host_name())
            servers_dict = _merge_server_table(
                config, lambda _name, server: adapter.serialize(server)
            )

            # Preserve Claude-specific settings
            updated_config = self._preserve_claude_settings(
                existing_config, servers_dict
            )

            # Write atomically
            temp_path = config_path.with_suffix(".tmp")
            with open(temp_path, "w") as f:
                json.dump(updated_config, f, indent=2)

            temp_path.replace(config_path)
            return True

        except Exception as e:
            logger.error(f"Failed to write Claude configuration: {e}")
            return False


@register_host_strategy(MCPHostType.CLAUDE_DESKTOP)
class ClaudeDesktopStrategy(ClaudeHostStrategy):
    """Configuration strategy for Claude Desktop."""

    def get_config_path(self) -> Optional[Path]:
        """Get Claude Desktop configuration path."""
        system = platform.system()

        if system == "Darwin":  # macOS
            return (
                Path.home()
                / "Library"
                / "Application Support"
                / "Claude"
                / "claude_desktop_config.json"
            )
        elif system == "Windows":
            return (
                Path.home()
                / "AppData"
                / "Roaming"
                / "Claude"
                / "claude_desktop_config.json"
            )
        elif system == "Linux":
            return Path.home() / ".config" / "Claude" / "claude_desktop_config.json"
        return None

    def is_host_available(self) -> bool:
        """Check if Claude Desktop is installed."""
        config_path = self.get_config_path()
        return config_path is not None and config_path.parent.exists()


@register_host_strategy(MCPHostType.CLAUDE_CODE)
class ClaudeCodeStrategy(ClaudeHostStrategy):
    """Configuration strategy for Claude for VS Code."""

    def get_adapter_host_name(self) -> str:
        """Return the adapter host name for Claude Code."""
        return "claude-code"

    def get_config_path(self) -> Optional[Path]:
        """Get Claude Code configuration path (workspace-specific)."""
        # Claude Code uses workspace-specific configuration
        # This would be determined at runtime based on current workspace
        return Path.home() / ".claude.json"

    def is_host_available(self) -> bool:
        """Check if Claude Code is available."""
        # Check for Claude Code user configuration file
        vscode_dir = Path.home() / ".claude.json"
        return vscode_dir.exists()


class CursorBasedHostStrategy(MCPHostStrategy):
    """Base strategy for Cursor-based hosts (Cursor and LM Studio)."""

    def __init__(self):
        self.config_format = "cursor_format"
        self.supports_remote_servers = True

    def get_adapter_host_name(self) -> str:
        """Return the adapter host name for this strategy.

        Subclasses should override. Default is 'cursor'.
        """
        return "cursor"

    def get_config_key(self) -> str:
        """Cursor family uses 'mcpServers' key."""
        return "mcpServers"

    def validate_server_config(self, server_config: MCPServerConfig) -> bool:
        """Cursor family validation - supports both local and remote servers."""
        # Cursor family is more flexible with paths and supports remote servers
        if server_config.command:
            return True  # Local server
        elif server_config.url:
            return True  # Remote server
        return False

    def _format_cursor_server_config(self, server_config: MCPServerConfig) -> Dict:
        """Format server configuration for Cursor family.

        DEPRECATED: Use adapter.serialize() instead.
        """
        config = {}

        if server_config.command:
            # Local server configuration
            config["command"] = server_config.command
            if server_config.args:
                config["args"] = server_config.args
            if server_config.env:
                config["env"] = server_config.env
        elif server_config.url:
            # Remote server configuration
            config["url"] = server_config.url
            if server_config.headers:
                config["headers"] = server_config.headers

        return config

    def read_configuration(self) -> HostConfiguration:
        """Read Cursor-based configuration file."""
        config_path = self.get_config_path()
        if not config_path or not config_path.exists():
            return HostConfiguration()

        try:
            with open(config_path, "r") as f:
                config_data = json.load(f)

            # Extract MCP servers
            mcp_servers = config_data.get(self.get_config_key(), {})

            # Convert to MCPServerConfig objects
            servers = {}
            raw_entries = dict(mcp_servers)
            for name, server_data in mcp_servers.items():
                try:
                    servers[name] = MCPServerConfig(**server_data)
                except Exception as e:
                    logger.warning(
                        f"Keeping undecodable server config {name} as-is: {e}"
                    )

            return HostConfiguration(servers=servers, raw_entries=raw_entries)

        except Exception as e:
            logger.error(f"Failed to read Cursor configuration: {e}")
            return HostConfiguration()

    def write_configuration(
        self, config: HostConfiguration, no_backup: bool = False
    ) -> bool:
        """Write Cursor-based configuration file using adapter-based serialization."""
        config_path = self.get_config_path()
        if not config_path:
            return False

        try:
            # Ensure parent directory exists
            config_path.parent.mkdir(parents=True, exist_ok=True)

            # Read existing configuration
            existing_config = {}
            if config_path.exists():
                try:
                    with open(config_path, "r") as f:
                        existing_config = json.load(f)
                except Exception:
                    pass

            # Use adapter for serialization (includes validation and field filtering)
            adapter = get_adapter(self.get_adapter_host_name())
            servers_dict = _merge_server_table(
                config, lambda _name, server: adapter.serialize(server)
            )

            # Update configuration
            existing_config[self.get_config_key()] = servers_dict

            # Write atomically
            temp_path = config_path.with_suffix(".tmp")
            with open(temp_path, "w") as f:
                json.dump(existing_config, f, indent=2)

            temp_path.replace(config_path)
            return True

        except Exception as e:
            logger.error(f"Failed to write Cursor configuration: {e}")
            return False


@register_host_strategy(MCPHostType.CURSOR)
class CursorHostStrategy(CursorBasedHostStrategy):
    """Configuration strategy for Cursor IDE."""

    def get_config_path(self) -> Optional[Path]:
        """Get Cursor configuration path."""
        return Path.home() / ".cursor" / "mcp.json"

    def is_host_available(self) -> bool:
        """Check if Cursor IDE is installed."""
        cursor_dir = Path.home() / ".cursor"
        return cursor_dir.exists()


@register_host_strategy(MCPHostType.LMSTUDIO)
class LMStudioHostStrategy(CursorBasedHostStrategy):
    """Configuration strategy for LM Studio (follows Cursor format)."""

    def get_adapter_host_name(self) -> str:
        """Return the adapter host name for LM Studio."""
        return "lmstudio"

    def get_config_path(self) -> Optional[Path]:
        """Get LM Studio configuration path."""
        return Path.home() / ".lmstudio" / "mcp.json"

    def is_host_available(self) -> bool:
        """Check if LM Studio is installed."""
        return self.get_config_path().parent.exists()


@register_host_strategy(MCPHostType.VSCODE)
class VSCodeHostStrategy(MCPHostStrategy):
    """Configuration strategy for VS Code MCP extension with user-wide mcp support."""

    def get_adapter_host_name(self) -> str:
        """Return the adapter host name for VS Code."""
        return "vscode"

    def get_config_path(self) -> Optional[Path]:
        """Get VS Code user mcp configuration path (cross-platform)."""
        try:
            system = platform.system()
            if system == "Windows":
                # Windows: %APPDATA%\Code\User\mcp.json
                appdata = Path.home() / "AppData" / "Roaming"
                return appdata / "Code" / "User" / "mcp.json"
            elif system == "Darwin":  # macOS
                # macOS: $HOME/Library/Application Support/Code/User/mcp.json
                return (
                    Path.home()
                    / "Library"
                    / "Application Support"
                    / "Code"
                    / "User"
                    / "mcp.json"
                )
            elif system == "Linux":
                # Linux: $HOME/.config/Code/User/mcp.json
                return Path.home() / ".config" / "Code" / "User" / "mcp.json"
            else:
                logger.warning(f"Unsupported platform for VS Code: {system}")
                return None
        except Exception as e:
            logger.error(f"Failed to determine VS Code user mcp path: {e}")
            return None

    def get_config_key(self) -> str:
        """VS Code uses direct servers configuration structure."""
        return "servers"  # VS Code specific direct key

    def is_host_available(self) -> bool:
        """Check if VS Code is installed by checking for user directory."""
        try:
            config_path = self.get_config_path()
            if not config_path:
                return False

            # Check if VS Code user directory exists (indicates VS Code installation)
            user_dir = config_path.parent
            return user_dir.exists()
        except Exception:
            return False

    def validate_server_config(self, server_config: MCPServerConfig) -> bool:
        """VS Code validation - flexible path handling."""
        return server_config.command is not None or server_config.url is not None

    def read_configuration(self) -> HostConfiguration:
        """Read VS Code mcp.json configuration."""
        config_path = self.get_config_path()
        if not config_path or not config_path.exists():
            return HostConfiguration()

        try:
            with open(config_path, "r") as f:
                config_data = json.load(f)

            # Extract MCP servers from direct structure
            mcp_servers = config_data.get(self.get_config_key(), {})

            # Convert to MCPServerConfig objects
            servers = {}
            raw_entries = dict(mcp_servers)
            for name, server_data in mcp_servers.items():
                try:
                    servers[name] = MCPServerConfig(**server_data)
                except Exception as e:
                    logger.warning(
                        f"Keeping undecodable server config {name} as-is: {e}"
                    )

            return HostConfiguration(servers=servers, raw_entries=raw_entries)

        except Exception as e:
            logger.error(f"Failed to read VS Code configuration: {e}")
            return HostConfiguration()

    def write_configuration(
        self, config: HostConfiguration, no_backup: bool = False
    ) -> bool:
        """Write VS Code mcp.json configuration using adapter-based serialization."""
        config_path = self.get_config_path()
        if not config_path:
            return False

        try:
            # Ensure parent directory exists
            config_path.parent.mkdir(parents=True, exist_ok=True)

            # Read existing configuration to preserve non-MCP settings
            existing_config = {}
            if config_path.exists():
                try:
                    with open(config_path, "r") as f:
                        existing_config = json.load(f)
                except Exception:
                    pass

            # Use adapter for serialization (includes validation and field filtering)
            adapter = get_adapter(self.get_adapter_host_name())
            servers_dict = _merge_server_table(
                config, lambda _name, server: adapter.serialize(server)
            )

            # Update configuration with new servers (preserves non-MCP settings)
            existing_config[self.get_config_key()] = servers_dict

            # Write atomically
            temp_path = config_path.with_suffix(".tmp")
            with open(temp_path, "w") as f:
                json.dump(existing_config, f, indent=2)

            temp_path.replace(config_path)
            return True

        except Exception as e:
            logger.error(f"Failed to write VS Code configuration: {e}")
            return False


@register_host_strategy(MCPHostType.KIRO)
class KiroHostStrategy(MCPHostStrategy):
    """Configuration strategy for Kiro IDE."""

    def get_adapter_host_name(self) -> str:
        """Return the adapter host name for Kiro."""
        return "kiro"

    def get_config_path(self) -> Optional[Path]:
        """Get Kiro configuration path (user-level only per constraint)."""
        return Path.home() / ".kiro" / "settings" / "mcp.json"

    def get_config_key(self) -> str:
        """Kiro uses 'mcpServers' key."""
        return "mcpServers"

    def is_host_available(self) -> bool:
        """Check if Kiro is available by checking for settings directory."""
        kiro_dir = Path.home() / ".kiro" / "settings"
        return kiro_dir.exists()

    def validate_server_config(self, server_config: MCPServerConfig) -> bool:
        """Kiro validation - supports both local and remote servers."""
        return server_config.command is not None or server_config.url is not None

    def read_configuration(self) -> HostConfiguration:
        """Read Kiro configuration file."""
        config_path_str = self.get_config_path()
        if not config_path_str:
            return HostConfiguration(servers={})

        config_path = Path(config_path_str)
        if not config_path.exists():
            return HostConfiguration(servers={})

        try:
            with open(config_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            servers = {}
            mcp_servers = data.get(self.get_config_key(), {})
            raw_entries = dict(mcp_servers)

            for name, config in mcp_servers.items():
                try:
                    servers[name] = MCPServerConfig(**config)
                except Exception as e:
                    logger.warning(
                        f"Keeping undecodable server config {name} as-is: {e}"
                    )

            return HostConfiguration(servers=servers, raw_entries=raw_entries)

        except Exception as e:
            logger.error(f"Failed to read Kiro configuration: {e}")
            return HostConfiguration(servers={})

    def write_configuration(
        self, config: HostConfiguration, no_backup: bool = False
    ) -> bool:
        """Write configuration to Kiro with backup support using adapter-based serialization."""
        config_path_str = self.get_config_path()
        if not config_path_str:
            return False

        config_path = Path(config_path_str)

        try:
            # Ensure directory exists
            config_path.parent.mkdir(parents=True, exist_ok=True)

            # Read existing configuration to preserve other settings
            existing_data = {}
            if config_path.exists():
                with open(config_path, "r", encoding="utf-8") as f:
                    existing_data = json.load(f)

            # Use adapter for serialization (includes validation and field filtering)
            adapter = get_adapter(self.get_adapter_host_name())
            servers_data = _merge_server_table(
                config, lambda _name, server: adapter.serialize(server)
            )

            existing_data[self.get_config_key()] = servers_data

            # Use atomic write with backup support
            backup_manager = MCPHostConfigBackupManager()
            atomic_ops = AtomicFileOperations()

            atomic_ops.atomic_write_with_backup(
                file_path=config_path,
                data=existing_data,
                backup_manager=backup_manager,
                hostname="kiro",
                skip_backup=no_backup,
            )

            return True

        except Exception as e:
            logger.error(f"Failed to write Kiro configuration: {e}")
            return False


@register_host_strategy(MCPHostType.GEMINI)
class GeminiHostStrategy(MCPHostStrategy):
    """Configuration strategy for Google Gemini CLI MCP integration."""

    def get_adapter_host_name(self) -> str:
        """Return the adapter host name for Gemini."""
        return "gemini"

    def get_config_path(self) -> Optional[Path]:
        """Get Gemini configuration path based on official documentation."""
        # Based on official Gemini CLI documentation: ~/.gemini/settings.json
        return Path.home() / ".gemini" / "settings.json"

    def get_config_key(self) -> str:
        """Gemini uses 'mcpServers' key in settings.json."""
        return "mcpServers"

    def is_host_available(self) -> bool:
        """Check if Gemini CLI is available."""
        # Check if Gemini CLI directory exists
        gemini_dir = Path.home() / ".gemini"
        return gemini_dir.exists()

    def validate_server_config(self, server_config: MCPServerConfig) -> bool:
        """Gemini validation - supports both local and remote servers."""
        # Gemini CLI supports both command-based and URL-based servers
        return server_config.command is not None or server_config.url is not None

    def read_configuration(self) -> HostConfiguration:
        """Read Gemini settings.json configuration."""
        config_path = self.get_config_path()
        if not config_path or not config_path.exists():
            return HostConfiguration()

        try:
            with open(config_path, "r") as f:
                config_data = json.load(f)

            # Extract MCP servers from Gemini configuration
            mcp_servers = config_data.get(self.get_config_key(), {})

            # Convert to MCPServerConfig objects
            servers = {}
            raw_entries = dict(mcp_servers)
            for name, server_data in mcp_servers.items():
                try:
                    servers[name] = MCPServerConfig(**server_data)
                except Exception as e:
                    logger.warning(
                        f"Keeping undecodable server config {name} as-is: {e}"
                    )

            return HostConfiguration(servers=servers, raw_entries=raw_entries)

        except Exception as e:
            logger.error(f"Failed to read Gemini configuration: {e}")
            return HostConfiguration()

    def write_configuration(
        self, config: HostConfiguration, no_backup: bool = False
    ) -> bool:
        """Write Gemini settings.json configuration using adapter-based serialization."""
        config_path = self.get_config_path()
        if not config_path:
            return False

        try:
            # Ensure parent directory exists
            config_path.parent.mkdir(parents=True, exist_ok=True)

            # Read existing configuration to preserve non-MCP settings
            existing_config = {}
            if config_path.exists():
                try:
                    with open(config_path, "r") as f:
                        existing_config = json.load(f)
                except Exception:
                    pass

            # Use adapter for serialization (includes validation and field filtering)
            adapter = get_adapter(self.get_adapter_host_name())
            servers_dict = _merge_server_table(
                config, lambda _name, server: adapter.serialize(server)
            )

            # Update configuration with new servers (preserves non-MCP settings)
            existing_config[self.get_config_key()] = servers_dict

            # Write atomically with enhanced error handling
            temp_path = config_path.with_suffix(".tmp")
            try:
                with open(temp_path, "w") as f:
                    json.dump(existing_config, f, indent=2, ensure_ascii=False)

                # Verify the JSON is valid by reading it back
                with open(temp_path, "r") as f:
                    json.load(f)  # This will raise an exception if JSON is invalid

                # Only replace if verification succeeds
                temp_path.replace(config_path)
                return True
            except Exception as json_error:
                # Clean up temp file on JSON error
                if temp_path.exists():
                    temp_path.unlink()
                logger.error(f"JSON serialization/verification failed: {json_error}")
                raise

        except Exception as e:
            logger.error(f"Failed to write Gemini configuration: {e}")
            return False


@register_host_strategy(MCPHostType.CODEX)
class CodexHostStrategy(MCPHostStrategy):
    """Configuration strategy for Codex IDE with TOML support.

    Codex uses TOML configuration at ~/.codex/config.toml with a unique
    structure using [mcp_servers.<server-name>] tables.
    """

    def __init__(self):
        self.config_format = "toml"
        self._preserved_features = {}  # Preserve [features] section

    def get_adapter_host_name(self) -> str:
        """Return the adapter host name for Codex."""
        return "codex"

    def get_config_path(self) -> Optional[Path]:
        """Get Codex configuration path."""
        return Path.home() / ".codex" / "config.toml"

    def get_config_key(self) -> str:
        """Codex uses 'mcp_servers' key (note: underscore, not camelCase)."""
        return "mcp_servers"

    def is_host_available(self) -> bool:
        """Check if Codex is available by checking for config directory."""
        codex_dir = Path.home() / ".codex"
        return codex_dir.exists()

    def validate_server_config(self, server_config: MCPServerConfig) -> bool:
        """Codex validation - supports both STDIO and HTTP servers."""
        return server_config.command is not None or server_config.url is not None

    def read_configuration(self) -> HostConfiguration:
        """Read Codex TOML configuration file."""
        config_path = self.get_config_path()
        if not config_path or not config_path.exists():
            return HostConfiguration(servers={})

        try:
            with open(config_path, "rb") as f:
                toml_data = tomllib.load(f)

            # Preserve [features] section for later write
            self._preserved_features = toml_data.get("features", {})

            # Extract MCP servers from [mcp_servers.*] tables
            mcp_servers = toml_data.get(self.get_config_key(), {})

            servers = {}
            raw_entries = {}
            for name, server_data in mcp_servers.items():
                raw_entries[name] = self._repair_arguments(server_data)
                try:
                    # Flatten nested env section if present
                    flat_data = self._flatten_toml_server(server_data)
                    servers[name] = MCPServerConfig(**flat_data)
                except Exception as e:
                    logger.warning(
                        f"Keeping undecodable server config {name} as-is: {e}"
                    )

            return HostConfiguration(servers=servers, raw_entries=raw_entries)

        except Exception as e:
            logger.error(f"Failed to read Codex configuration: {e}")
            return HostConfiguration(servers={})

    def write_configuration(
        self, config: HostConfiguration, no_backup: bool = False
    ) -> bool:
        """Write Codex TOML configuration file with backup support using adapter-based serialization."""
        config_path = self.get_config_path()
        if not config_path:
            return False

        try:
            config_path.parent.mkdir(parents=True, exist_ok=True)

            # Read existing configuration to preserve non-MCP settings
            existing_data = {}
            if config_path.exists():
                try:
                    with open(config_path, "rb") as f:
                        existing_data = tomllib.load(f)
                except Exception:
                    pass

            # Preserve [features] section
            if "features" in existing_data:
                self._preserved_features = existing_data["features"]

            # Use adapter for serialization (includes validation and field filtering)
            adapter = get_adapter(self.get_adapter_host_name())
            # Adapter serializes and filters fields, then apply TOML-specific transforms
            servers_data = _merge_server_table(
                config,
                lambda _name, server: self._to_toml_server_from_dict(
                    adapter.serialize(server)
                ),
            )

            # Build final TOML structure
            final_data = {}

            # Preserve [features] at top
            if self._preserved_features:
                final_data["features"] = self._preserved_features

            # Add MCP servers
            final_data[self.get_config_key()] = servers_data

            # Preserve other top-level keys
            for key, value in existing_data.items():
                if key not in ("features", self.get_config_key()):
                    final_data[key] = value

            # Use atomic write with TOML serializer
            backup_manager = MCPHostConfigBackupManager()
            atomic_ops = AtomicFileOperations()

            def toml_serializer(data: Any, f: TextIO) -> None:
                # tomli_w.dumps returns a string, write it to the file
                toml_str = tomli_w.dumps(data)
                f.write(toml_str)

            atomic_ops.atomic_write_with_serializer(
                file_path=config_path,
                data=final_data,
                serializer=toml_serializer,
                backup_manager=backup_manager,
                hostname="codex",
                skip_backup=no_backup,
            )

            return True

        except Exception as e:
            logger.error(f"Failed to write Codex configuration: {e}")
            return False

    def _flatten_toml_server(self, server_data: Dict[str, Any]) -> Dict[str, Any]:
        """Flatten nested TOML server structure to flat dict.

        TOML structure:
            [mcp_servers.name]
            command = "npx"
            args = ["-y", "package"]
            [mcp_servers.name.env]
            VAR = "value"

        Becomes:
            {"command": "npx", "args": [...], "env": {"VAR": "value"}}

        Also maps Codex-specific 'http_headers' to universal 'headers' field,
        and repairs 'arguments' back to 'args' (see _repair_arguments).
        """
        # TOML already parses nested tables into nested dicts
        # So [mcp_servers.name.env] becomes {"env": {...}}
        data = dict(server_data)

        # Map Codex 'http_headers' to universal 'headers' for MCPServerConfig
        if "http_headers" in data:
            data["headers"] = data.pop("http_headers")

        return self._repair_arguments(data)

    @staticmethod
    def _repair_arguments(server_data: Any) -> Any:
        """Rename 'arguments' (written by Hatch <= 0.8.3) to 'args'.

        Codex ignores unknown server keys, so such a server starts with no
        arguments; Codex never reads 'arguments', so renaming it is safe.
        """
        if (
            isinstance(server_data, dict)
            and "arguments" in server_data
            and "args" not in server_data
        ):
            data = dict(server_data)
            data["args"] = data.pop("arguments")
            return data
        return server_data

    def _to_toml_server(self, server_config: MCPServerConfig) -> Dict[str, Any]:
        """Convert MCPServerConfig to TOML-compatible dict structure.

        Maps universal 'headers' field back to Codex-specific 'http_headers'.
        """
        data = server_config.model_dump(exclude_unset=True)

        # Remove 'name' field as it's the table key in TOML
        data.pop("name", None)

        # Map universal 'headers' to Codex 'http_headers' for TOML
        if "headers" in data:
            data["http_headers"] = data.pop("headers")

        return data

    def _to_toml_server_from_dict(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Apply TOML-specific transformations to an already-serialized dict.

        This is used after adapter serialization to apply Codex-specific field mappings.
        Maps universal 'headers' field back to Codex-specific 'http_headers'.
        """
        result = dict(data)

        # Remove 'name' field as it's the table key in TOML
        result.pop("name", None)

        # Map universal 'headers' to Codex 'http_headers' for TOML
        if "headers" in result:
            result["http_headers"] = result.pop("headers")

        return result


@register_host_strategy(MCPHostType.OPENCODE)
class OpenCodeHostStrategy(MCPHostStrategy):
    """Configuration strategy for OpenCode AI editor.

    OpenCode stores MCP configuration in opencode.json under the 'mcp' key.
    The config file may contain JSONC-style // comments which are stripped
    before JSON parsing.

    OpenCode uses a discriminated-union format that differs from canonical form:
    - 'type' is 'local' or 'remote' (not 'stdio'/'sse')
    - 'command' is an array: [executable, ...args]
    - 'env' is 'environment' in the file
    - OAuth is nested under an 'oauth' key, or set to false to disable

    The pre-processor in read_configuration() normalises raw server data back
    into MCPServerConfig-compatible form before Pydantic construction.
    """

    def get_adapter_host_name(self) -> str:
        """Return the adapter host name for OpenCode."""
        return "opencode"

    def get_config_path(self) -> Optional[Path]:
        """Get OpenCode configuration path (platform-aware)."""
        system = platform.system()
        if system == "Windows":
            return Path.home() / "AppData" / "Roaming" / "opencode" / "opencode.json"
        # macOS and Linux both use XDG-style ~/.config/
        return Path.home() / ".config" / "opencode" / "opencode.json"

    def get_config_key(self) -> str:
        """OpenCode uses 'mcp' key."""
        return "mcp"

    def is_host_available(self) -> bool:
        """Check if OpenCode is available by checking for its config directory."""
        config_path = self.get_config_path()
        return config_path is not None and config_path.parent.exists()

    def validate_server_config(self, server_config: MCPServerConfig) -> bool:
        """OpenCode validation - supports both local and remote servers."""
        return server_config.command is not None or server_config.url is not None

    @staticmethod
    def _pre_process_server(raw: Dict[str, Any]) -> Dict[str, Any]:
        """Normalise a raw OpenCode server entry into MCPServerConfig-compatible form.

        Transforms:
        - Strips 'type' key (raw values 'local'/'remote' are invalid for MCPServerConfig)
        - Splits command array: command[0] → command str, command[1:] → args list
        - Renames 'environment' → 'env'
        - Unnests 'oauth' dict → oauth_clientId, oauth_clientSecret, opencode_oauth_scope
        - oauth: false → opencode_oauth_disable=True

        Args:
            raw: Raw server dict read from opencode.json

        Returns:
            Dict suitable for MCPServerConfig(**result) construction
        """
        data = dict(raw)

        # Strip transport type discriminator (opencode uses 'local'/'remote')
        data.pop("type", None)

        # Split command array into command string + args list
        if "command" in data and isinstance(data["command"], list):
            command_list = data["command"]
            data["command"] = command_list[0] if command_list else ""
            if len(command_list) > 1:
                data["args"] = command_list[1:]

        # Rename environment → env
        if "environment" in data:
            data["env"] = data.pop("environment")

        # Unnest oauth
        oauth_value = data.pop("oauth", None)
        if oauth_value is False:
            data["opencode_oauth_disable"] = True
        elif isinstance(oauth_value, dict):
            if "clientId" in oauth_value:
                data["oauth_clientId"] = oauth_value["clientId"]
            if "clientSecret" in oauth_value:
                data["oauth_clientSecret"] = oauth_value["clientSecret"]
            if "scope" in oauth_value:
                data["opencode_oauth_scope"] = oauth_value["scope"]

        return data

    def read_configuration(self) -> HostConfiguration:
        """Read OpenCode configuration file with JSONC comment stripping."""
        config_path = self.get_config_path()
        if not config_path or not config_path.exists():
            return HostConfiguration()

        try:
            raw_text = config_path.read_text(encoding="utf-8")

            # Strip // line comments (JSONC support) — only strip lines that
            # START with optional whitespace + //, never inside string values
            stripped = re.sub(r"(?m)^\s*//[^\n]*", "", raw_text)

            config_data = json.loads(stripped)
            mcp_servers = config_data.get(self.get_config_key(), {})

            servers = {}
            raw_entries = dict(mcp_servers)
            for name, server_data in mcp_servers.items():
                try:
                    processed = self._pre_process_server(server_data)
                    servers[name] = MCPServerConfig(**processed)
                except Exception as e:
                    logger.warning(
                        f"Keeping undecodable server config {name} as-is: {e}"
                    )

            return HostConfiguration(servers=servers, raw_entries=raw_entries)

        except Exception as e:
            logger.error(f"Failed to read OpenCode configuration: {e}")
            return HostConfiguration()

    def write_configuration(
        self, config: HostConfiguration, no_backup: bool = False
    ) -> bool:
        """Write OpenCode configuration with read-before-write to preserve other keys."""
        config_path = self.get_config_path()
        if not config_path:
            return False

        try:
            config_path.parent.mkdir(parents=True, exist_ok=True)

            # Read existing config to preserve non-mcp keys (theme, model, etc.)
            existing_data: Dict[str, Any] = {}
            if config_path.exists():
                try:
                    raw_text = config_path.read_text(encoding="utf-8")
                    stripped = re.sub(r"(?m)^\s*//[^\n]*", "", raw_text)
                    existing_data = json.loads(stripped)
                except Exception:
                    pass

            # Serialize all servers using the OpenCode adapter, then apply
            # structural transforms to produce OpenCode-native file format
            adapter = get_adapter(self.get_adapter_host_name())
            servers_dict = _merge_server_table(
                config,
                lambda _name, server: OpenCodeAdapter.to_native_format(
                    adapter.serialize(server)
                ),
            )

            existing_data[self.get_config_key()] = servers_dict

            # Write atomically with backup support
            backup_manager = MCPHostConfigBackupManager()
            atomic_ops = AtomicFileOperations()

            atomic_ops.atomic_write_with_backup(
                file_path=config_path,
                data=existing_data,
                backup_manager=backup_manager,
                hostname="opencode",
                skip_backup=no_backup,
            )

            return True

        except Exception as e:
            logger.error(f"Failed to write OpenCode configuration: {e}")
            return False


@register_host_strategy(MCPHostType.MISTRAL_VIBE)
class MistralVibeHostStrategy(MCPHostStrategy):
    """Configuration strategy for Mistral Vibe's TOML-based MCP settings."""

    def get_adapter_host_name(self) -> str:
        """Return the adapter host name for Mistral Vibe."""
        return "mistral-vibe"

    def _project_config_path(self) -> Path:
        return Path.cwd() / ".vibe" / "config.toml"

    def _global_config_path(self) -> Path:
        return Path.home() / ".vibe" / "config.toml"

    def get_config_path(self) -> Optional[Path]:
        """Get Mistral Vibe configuration path.

        Vibe prefers project-local `./.vibe/config.toml` when it exists, and
        otherwise falls back to the user-global `~/.vibe/config.toml`.
        """
        project_path = self._project_config_path()
        global_path = self._global_config_path()

        if project_path.exists():
            return project_path
        if global_path.exists():
            return global_path
        if project_path.parent.exists():
            return project_path
        return global_path

    def get_config_key(self) -> str:
        """Mistral Vibe uses the `mcp_servers` top-level key."""
        return "mcp_servers"

    def is_host_available(self) -> bool:
        """Check if Mistral Vibe is available by checking config directories."""
        return (
            self._project_config_path().parent.exists()
            or self._global_config_path().parent.exists()
        )

    def validate_server_config(self, server_config: MCPServerConfig) -> bool:
        """Vibe supports local stdio and remote HTTP transports."""
        return any(
            value is not None
            for value in (
                server_config.command,
                server_config.url,
                server_config.httpUrl,
            )
        )

    def read_configuration(self) -> HostConfiguration:
        """Read Mistral Vibe TOML configuration."""
        config_path = self.get_config_path()
        if not config_path or not config_path.exists():
            return HostConfiguration(servers={})

        try:
            with open(config_path, "rb") as f:
                toml_data = tomllib.load(f)

            raw_servers = toml_data.get(self.get_config_key(), [])
            if not isinstance(raw_servers, list):
                logger.warning(
                    "Invalid Mistral Vibe configuration: mcp_servers must be a list"
                )
                return HostConfiguration(servers={})

            servers = {}
            # Raw [[mcp_servers]] items, name included, keyed by name (or by
            # position when unnamed) so write_configuration can put them back.
            raw_entries = {}
            for index, server_data in enumerate(raw_servers):
                key = f"<unnamed entry {index}>"
                if isinstance(server_data, dict) and server_data.get("name"):
                    key = server_data["name"]
                raw_entries[key] = server_data
                try:
                    normalized = dict(server_data)
                    name = normalized.pop("name", None)
                    if not name:
                        raise ValueError("entry has no name")

                    transport = normalized.get("transport")
                    if transport == "stdio":
                        normalized.setdefault("type", "stdio")
                    elif transport in ("http", "streamable-http"):
                        normalized.setdefault("type", "http")

                    servers[name] = MCPServerConfig(name=name, **normalized)
                except Exception as e:
                    logger.warning(
                        f"Keeping undecodable Mistral Vibe server config {key} as-is: {e}"
                    )

            return HostConfiguration(servers=servers, raw_entries=raw_entries)
        except Exception as e:
            logger.error(f"Failed to read Mistral Vibe configuration: {e}")
            return HostConfiguration(servers={})

    def write_configuration(
        self, config: HostConfiguration, no_backup: bool = False
    ) -> bool:
        """Write Mistral Vibe TOML configuration while preserving other keys."""
        config_path = self.get_config_path()
        if not config_path:
            return False

        try:
            config_path.parent.mkdir(parents=True, exist_ok=True)

            existing_data: Dict[str, Any] = {}
            if config_path.exists():
                try:
                    with open(config_path, "rb") as f:
                        existing_data = tomllib.load(f)
                except Exception:
                    pass

            adapter = get_adapter(self.get_adapter_host_name())
            servers_data = list(
                _merge_server_table(
                    config,
                    lambda name, server: {"name": name, **adapter.serialize(server)},
                ).values()
            )

            final_data = {
                key: value
                for key, value in existing_data.items()
                if key != self.get_config_key()
            }
            final_data[self.get_config_key()] = servers_data

            backup_manager = MCPHostConfigBackupManager()
            atomic_ops = AtomicFileOperations()

            def toml_serializer(data: Any, f: TextIO) -> None:
                f.write(tomli_w.dumps(data))

            atomic_ops.atomic_write_with_serializer(
                file_path=config_path,
                data=final_data,
                serializer=toml_serializer,
                backup_manager=backup_manager,
                hostname="mistral-vibe",
                skip_backup=no_backup,
            )

            return True
        except Exception as e:
            logger.error(f"Failed to write Mistral Vibe configuration: {e}")
            return False


@register_host_strategy(MCPHostType.AUGMENT)
class AugmentHostStrategy(ClaudeHostStrategy):
    """Configuration strategy for Augment Code (auggie CLI + extensions).

    Augment Code stores MCP configuration in ~/.augment/settings.json under
    the 'mcpServers' key -- the same format as Claude. The settings.json file
    may contain other non-MCP Augment settings which are preserved via the
    inherited _preserve_claude_settings() mechanism.
    """

    def get_adapter_host_name(self) -> str:
        """Return the adapter host name for Augment Code."""
        return "augment"

    def get_config_path(self) -> Optional[Path]:
        """Get Augment Code configuration path.

        Same path on macOS, Linux, and Windows WSL.
        Native Windows (non-WSL) is not yet confirmed and returns None.
        """
        system = platform.system()
        if system in ("Darwin", "Linux"):
            return Path.home() / ".augment" / "settings.json"
        return None

    def is_host_available(self) -> bool:
        """Check if Augment Code is installed by checking for ~/.augment/ directory."""
        return (Path.home() / ".augment").exists()
