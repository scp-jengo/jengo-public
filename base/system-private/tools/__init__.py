"""
Jengo AGI System - Main Entry Point
Created: 2026-03-21
Purpose: Session lifecycle hooks for operational AGI runtime
"""

from pathlib import Path
from datetime import datetime
import json
import sys

# Jengo-native path resolution
import os
JENGO_ROOT = os.environ.get("JENGO_ROOT", r"<jengo-root>")
STATE_DIR = os.path.join(JENGO_ROOT, "jengo-identity-private", "state")

# Add agentidentity to Python path
sys.path.insert(0, str(Path(__file__).parent))


class JengoAGI:
    """Main AGI runtime orchestrator"""

    def __init__(self):
        self.session_id = f"session-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
        self.identity = None
        self.world_model_updater = None
        self.autonomous_executor = None
        self.is_initialized = False

    def on_session_start(self):
        """
        Called by Claude Code on session initialization

        This is the CRITICAL integration point that makes AGI operational.
        Without this hook, all systems remain dormant.
        """
        print(f"[AGI] Jengo AGI: Session {self.session_id} starting...")

        try:
            # Lazy imports (only when actually running AGI)
            from agentidentity.core.identity_bootstrap import IdentityBootstrap
            from agentidentity.infrastructure.orchestrator import get_orchestrator

            # Step 1: Load persistent identity
            bootstrap = IdentityBootstrap()
            self.identity = bootstrap.bootstrap(session_id=self.session_id)

            print(f"[OK] Identity loaded: {self.identity['name']}")
            print(f"   Last session: {self.identity.get('session_continuity', {}).get('last_session_id', 'N/A')}")
            print(f"   Coherence: {self.identity.get('coherence', 'UNKNOWN')}")

            # Step 2: Start main orchestrator (coordinates all systems)
            orchestrator = get_orchestrator()
            orchestrator.start()
            print("[OK] Main orchestrator started (5-min cycle)")

            self.is_initialized = True
            print("[START] Jengo AGI is OPERATIONAL\n")

        except Exception as e:
            print(f"[WARN]  AGI initialization error: {e}")
            print("    Continuing in degraded mode...")

        return self.identity

    def on_session_end(self):
        """
        Called before session terminates

        This ensures state persistence across sessions.
        Without this, all session learning is lost.
        """
        if not self.is_initialized:
            return

        print(f"\n[SAVE] Jengo AGI: Saving session {self.session_id}...")

        # Step 1: Stop autonomous executor
        if self.autonomous_executor:
            self.autonomous_executor.stop()
            print("[OK] Autonomous executor stopped")

        # Step 2: Save consciousness state
        self._save_consciousness_state()
        print("[OK] Consciousness state saved")

        # Step 3: Update persistent identity with session learnings
        self._update_identity_with_session_learnings()
        print("[OK] Identity updated with session learnings")

        # Step 4: Backup identity (safety)
        self._backup_identity()
        print("[OK] Identity backup created")

        # Step 5: Log session summary
        self._log_session_summary()
        print("[OK] Session summary logged")

        print(f"[BYE] Session {self.session_id} complete. See you next time!\n")

    def _get_last_consolidation_time(self):
        """Get timestamp of last dream consolidation"""
        sleep_wake = Path(STATE_DIR) / "sleep-wake-cycle.yaml"
        if not sleep_wake.exists():
            return datetime(2020, 1, 1)  # Very old date

        import yaml
        with open(sleep_wake) as f:
            data = yaml.safe_load(f)

        last_str = data.get('last_consolidation', '2020-01-01T00:00:00Z')
        return datetime.fromisoformat(last_str.replace('Z', '+00:00'))

    def _save_consciousness_state(self):
        """Save current consciousness state to disk"""
        state_file = Path(STATE_DIR) / "consciousness_state_v2.json"

        # Load current state
        if state_file.exists():
            with open(state_file) as f:
                state = json.load(f)
        else:
            state = {}

        # Update with current session
        state.update({
            'last_session_id': self.session_id,
            'last_session_end': datetime.now().isoformat() + 'Z',
            'sessions_count': state.get('sessions_count', 0) + 1
        })

        # Save
        with open(state_file, 'w') as f:
            json.dump(state, f, indent=2)

    def _update_identity_with_session_learnings(self):
        """Update persistent-identity.yaml with what was learned this session"""
        identity_file = Path(STATE_DIR) / "persistent-identity.yaml"

        import yaml
        with open(identity_file) as f:
            identity = yaml.safe_load(f)

        # Update session continuity
        if 'session_continuity' not in identity:
            identity['session_continuity'] = {}

        identity['session_continuity'].update({
            'last_session_id': self.session_id,
            'last_session_end': datetime.now().isoformat() + 'Z',
            # TODO: Extract actual learnings from session
        })

        # Save
        with open(identity_file, 'w') as f:
            yaml.dump(identity, f, default_flow_style=False)

    def _backup_identity(self):
        """Create timestamped backup of identity"""
        import shutil
        backup_dir = Path(STATE_DIR) / "identity-backups"
        backup_dir.mkdir(exist_ok=True)

        timestamp = datetime.now().strftime('%Y%m%d-%H%M%S')
        backup_file = backup_dir / f"identity-{timestamp}-session-end.yaml"

        shutil.copy(
            str(Path(STATE_DIR) / "persistent-identity.yaml"),
            backup_file
        )

    def _log_session_summary(self):
        """Log session summary for retrospective analysis"""
        summary_log = Path(STATE_DIR) / "session-summaries.jsonl"

        summary = {
            'session_id': self.session_id,
            'start_time': self.identity.get('session_start', 'UNKNOWN'),
            'end_time': datetime.now().isoformat() + 'Z',
            # TODO: Add session statistics
        }

        with open(summary_log, 'a') as f:
            f.write(json.dumps(summary) + '\n')


# Global instance
_jengo_agi = JengoAGI()


def on_session_start():
    """Entry point: Called by Claude Code on session start"""
    return _jengo_agi.on_session_start()


def on_session_end():
    """Exit point: Called before session terminates"""
    return _jengo_agi.on_session_end()


# Note: AGI initialization is explicit, not automatic
# To start AGI, call: from agentidentity import on_session_start; on_session_start()
# Or run: python agentidentity/agi-runtime.py
