#!/usr/bin/env python3
"""
ActionGuard Configuration Management

Handles configuration loading, environment variable overrides, and runtime settings
for ActionGuard verification system.

Configuration sources (priority order):
1. Environment variables (highest priority)
2. Config file (JSON/YAML)
3. Defaults (lowest priority)

Created: 2026-06-04
Part of: Phase 1 Integration (Week 4 - Production Deployment)
"""

import os
import json
from pathlib import Path
from typing import Dict, Optional, List, Any
from dataclasses import dataclass, asdict
from enum import Enum


class VerificationMode(Enum):
    """Verification modes"""
    DISABLED = "disabled"  # Guard completely disabled
    OPT_IN = "opt_in"      # Only verify if explicitly requested
    OPT_OUT = "opt_out"    # Verify by default, can disable per-operation
    ALWAYS_ON = "always_on"  # Cannot disable (production mode)


@dataclass
class ActionGuardConfig:
    """ActionGuard configuration"""

    # Core settings
    enabled: bool = True
    mode: str = "opt_in"  # disabled, opt_in, opt_out, always_on

    # Tool-specific toggles
    bash_enabled: bool = True
    write_enabled: bool = True
    edit_enabled: bool = True
    delete_enabled: bool = True
    task_enabled: bool = True

    # Performance settings
    async_enabled: bool = False
    async_mode: str = "future"  # optimistic, future, background
    timeout_ms: int = 5000  # Verification timeout
    pattern_match_only: bool = False  # Skip full verification, just check patterns

    # Pattern configuration
    trigger_patterns_enabled: bool = True
    custom_patterns_file: Optional[str] = None
    pattern_severity_threshold: float = 0.75  # Minimum severity to trigger

    # Database and logging
    audit_db_path: Optional[str] = None
    audit_log_path: Optional[str] = None
    knowledge_base_path: Optional[str] = None

    # Audit settings
    audit_enabled: bool = True
    audit_all_operations: bool = False  # Audit low-stakes too

    # Override and bypass
    allow_override: bool = True
    override_requires_justification: bool = True
    emergency_bypass_enabled: bool = False  # True = complete bypass available

    # Monitoring and metrics
    metrics_enabled: bool = True
    dashboard_enabled: bool = True
    alert_on_block: bool = False
    alert_on_false_positive: bool = True

    # Development settings
    debug_mode: bool = False
    verbose_logging: bool = False
    test_mode: bool = False


class ConfigManager:
    """Manages ActionGuard configuration"""

    DEFAULT_CONFIG_PATHS = [
        Path.home() / ".actionguard" / "config.json",
        Path.cwd() / "actionguard.json",
        Path.cwd() / ".actionguard.json",
    ]

    ENV_PREFIX = "ACTIONGUARD_"

    def __init__(self, config_path: Optional[Path] = None):
        """
        Initialize configuration manager

        Args:
            config_path: Optional explicit config file path
        """
        self.config_path = config_path
        self.config = self._load_config()

    def _load_config(self) -> ActionGuardConfig:
        """Load configuration from file and environment"""
        # Start with defaults
        config_dict = asdict(ActionGuardConfig())

        # Try to load from config file
        file_config = self._load_config_file()
        if file_config:
            config_dict.update(file_config)

        # Override with environment variables
        env_config = self._load_env_config()
        config_dict.update(env_config)

        # Create config object
        return ActionGuardConfig(**config_dict)

    def _load_config_file(self) -> Optional[Dict]:
        """Load configuration from JSON file"""
        # Try explicit path first
        if self.config_path and self.config_path.exists():
            return self._parse_config_file(self.config_path)

        # Try default paths
        for path in self.DEFAULT_CONFIG_PATHS:
            if path.exists():
                return self._parse_config_file(path)

        return None

    def _parse_config_file(self, path: Path) -> Dict:
        """Parse config file (JSON or YAML)"""
        try:
            with open(path, 'r') as f:
                if path.suffix == '.json':
                    return json.load(f)
                elif path.suffix in ['.yaml', '.yml']:
                    try:
                        import yaml
                        return yaml.safe_load(f)
                    except ImportError:
                        print(f"[CONFIG] YAML support not available, skipping {path}")
                        return {}
                else:
                    # Assume JSON
                    return json.load(f)
        except Exception as e:
            print(f"[CONFIG] Error loading config from {path}: {e}")
            return {}

    def _load_env_config(self) -> Dict:
        """Load configuration from environment variables"""
        config = {}

        # Map environment variables to config keys
        env_mappings = {
            'ENABLED': ('enabled', self._parse_bool),
            'MODE': ('mode', str),
            'BASH_ENABLED': ('bash_enabled', self._parse_bool),
            'WRITE_ENABLED': ('write_enabled', self._parse_bool),
            'EDIT_ENABLED': ('edit_enabled', self._parse_bool),
            'DELETE_ENABLED': ('delete_enabled', self._parse_bool),
            'TASK_ENABLED': ('task_enabled', self._parse_bool),
            'ASYNC_ENABLED': ('async_enabled', self._parse_bool),
            'ASYNC_MODE': ('async_mode', str),
            'TIMEOUT_MS': ('timeout_ms', int),
            'PATTERN_MATCH_ONLY': ('pattern_match_only', self._parse_bool),
            'AUDIT_DB_PATH': ('audit_db_path', str),
            'AUDIT_LOG_PATH': ('audit_log_path', str),
            'KNOWLEDGE_BASE_PATH': ('knowledge_base_path', str),
            'ALLOW_OVERRIDE': ('allow_override', self._parse_bool),
            'EMERGENCY_BYPASS': ('emergency_bypass_enabled', self._parse_bool),
            'DEBUG': ('debug_mode', self._parse_bool),
            'VERBOSE': ('verbose_logging', self._parse_bool),
            'TEST_MODE': ('test_mode', self._parse_bool),
        }

        for env_key, (config_key, parser) in env_mappings.items():
            env_var = f"{self.ENV_PREFIX}{env_key}"
            value = os.getenv(env_var)
            if value is not None:
                try:
                    config[config_key] = parser(value)
                except Exception as e:
                    print(f"[CONFIG] Error parsing {env_var}={value}: {e}")

        return config

    @staticmethod
    def _parse_bool(value: str) -> bool:
        """Parse boolean from string"""
        return value.lower() in ('true', '1', 'yes', 'on', 'enabled')

    def get_config(self) -> ActionGuardConfig:
        """Get current configuration"""
        return self.config

    def is_enabled(self, tool_name: Optional[str] = None) -> bool:
        """
        Check if ActionGuard is enabled

        Args:
            tool_name: Optional tool name (bash, write, edit, delete, task)

        Returns:
            True if enabled for this tool
        """
        if not self.config.enabled:
            return False

        if self.config.mode == "disabled":
            return False

        if tool_name:
            tool_enabled = getattr(self.config, f"{tool_name}_enabled", True)
            return tool_enabled

        return True

    def should_verify(self, operation_type: str, context: Optional[Dict] = None) -> bool:
        """
        Determine if operation should be verified

        Args:
            operation_type: Type of operation (bash, write, etc.)
            context: Operation context

        Returns:
            True if should verify
        """
        if not self.is_enabled(operation_type):
            return False

        mode = self.config.mode

        if mode == "disabled":
            return False
        elif mode == "opt_in":
            # Only verify if explicitly requested
            return context and context.get('verify', False)
        elif mode == "opt_out":
            # Verify unless explicitly disabled
            return not (context and context.get('skip_verify', False))
        elif mode == "always_on":
            # Always verify (cannot disable)
            return True

        return True

    def get_async_mode(self) -> Optional[str]:
        """Get async verification mode if enabled"""
        if not self.config.async_enabled:
            return None
        return self.config.async_mode

    def save_config(self, path: Optional[Path] = None):
        """
        Save current configuration to file

        Args:
            path: Optional explicit save path (defaults to first default path)
        """
        if path is None:
            path = self.DEFAULT_CONFIG_PATHS[0]

        # Create directory if needed
        path.parent.mkdir(parents=True, exist_ok=True)

        # Save as JSON
        config_dict = asdict(self.config)
        with open(path, 'w') as f:
            json.dump(config_dict, f, indent=2)

        print(f"[CONFIG] Saved configuration to {path}")

    def update_config(self, **kwargs):
        """
        Update configuration values

        Args:
            **kwargs: Config keys and values to update
        """
        config_dict = asdict(self.config)
        config_dict.update(kwargs)
        self.config = ActionGuardConfig(**config_dict)

    def print_config(self):
        """Print current configuration"""
        print("\n" + "="*60)
        print("ActionGuard Configuration")
        print("="*60)

        config_dict = asdict(self.config)

        # Group by category
        categories = {
            'Core Settings': ['enabled', 'mode'],
            'Tool Toggles': ['bash_enabled', 'write_enabled', 'edit_enabled', 'delete_enabled', 'task_enabled'],
            'Performance': ['async_enabled', 'async_mode', 'timeout_ms', 'pattern_match_only'],
            'Database': ['audit_db_path', 'audit_log_path', 'knowledge_base_path'],
            'Override': ['allow_override', 'override_requires_justification', 'emergency_bypass_enabled'],
            'Monitoring': ['metrics_enabled', 'dashboard_enabled', 'alert_on_block'],
            'Development': ['debug_mode', 'verbose_logging', 'test_mode'],
        }

        for category, keys in categories.items():
            print(f"\n{category}:")
            for key in keys:
                value = config_dict.get(key)
                print(f"  {key}: {value}")

        print("\n" + "="*60)


# Singleton instance
_config_manager = None

def get_config() -> ActionGuardConfig:
    """Get singleton configuration instance"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager.get_config()

def get_config_manager() -> ConfigManager:
    """Get singleton configuration manager"""
    global _config_manager
    if _config_manager is None:
        _config_manager = ConfigManager()
    return _config_manager


# CLI for testing
if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description='ActionGuard Configuration')
    parser.add_argument('--show', action='store_true', help='Show current configuration')
    parser.add_argument('--enable', action='store_true', help='Enable ActionGuard')
    parser.add_argument('--disable', action='store_true', help='Disable ActionGuard')
    parser.add_argument('--mode', choices=['disabled', 'opt_in', 'opt_out', 'always_on'],
                       help='Set verification mode')
    parser.add_argument('--save', action='store_true', help='Save configuration to file')
    parser.add_argument('--config', type=str, help='Path to config file')

    args = parser.parse_args()

    # Create config manager
    config_path = Path(args.config) if args.config else None
    manager = ConfigManager(config_path=config_path)

    # Handle commands
    if args.enable:
        manager.update_config(enabled=True)
        print("[CONFIG] ActionGuard enabled")

    if args.disable:
        manager.update_config(enabled=False)
        print("[CONFIG] ActionGuard disabled")

    if args.mode:
        manager.update_config(mode=args.mode)
        print(f"[CONFIG] Mode set to: {args.mode}")

    if args.save:
        manager.save_config()

    if args.show or len(sys.argv) == 1:
        manager.print_config()

    # Example usage
    print("\n" + "="*60)
    print("Example Usage")
    print("="*60)
    print("""
# Enable ActionGuard via environment
export ACTIONGUARD_ENABLED=true
export ACTIONGUARD_MODE=opt_out
export ACTIONGUARD_BASH_ENABLED=true

# Or via config file
cat > ~/.actionguard/config.json <<EOF
{
  "enabled": true,
  "mode": "opt_out",
  "bash_enabled": true,
  "async_enabled": false
}
EOF

# Or via Python
from action_guard_config import get_config_manager

manager = get_config_manager()
manager.update_config(enabled=True, mode='opt_out')
manager.save_config()

# Check if should verify
config = manager.get_config()
if config.enabled and config.bash_enabled:
    # Run verification
    pass
""")
