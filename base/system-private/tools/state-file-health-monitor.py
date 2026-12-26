#!/usr/bin/env python3
"""
State File Health Monitor - Prevents crashes from unbounded file growth

Implements Patterns 157-159 from 2026-03-21 bloat cleanup:
- Pattern 157: Unbounded State File Growth
- Pattern 158: Decorative Data Accumulation
- Pattern 159: Backup Accumulation Without Rotation Policy

Created: 2026-03-22
Author: Jengo (Autonomous System Builder)
"""

import os
import json
import time
import shutil
from pathlib import Path
from datetime import datetime, timedelta

# Jengo path resolver
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from resolve_jengo_path import resolve_path

from typing import List, Dict

# Thresholds (from 2026-03-21 recommendations)
WARNING_SIZE_KB = 300
CRITICAL_SIZE_KB = 500
MAX_BACKUPS = 3
DECORATIVE_AGE_DAYS = 14  # No modification in 2 weeks = potentially decorative

STATE_DIR = resolve_path("agentidentity/state")

class StateFileStatus:
    def __init__(self, path: Path):
        self.path = path
        self.name = path.name
        self.size_kb = round(path.stat().st_size / 1024, 1) if path.exists() else 0
        self.age_hours = round((time.time() - path.stat().st_mtime) / 3600, 1) if path.exists() else 0
        self.is_backup = any(x in path.name.lower() for x in ['.backup', '.bak', '.old'])

    def classify(self):
        if self.is_backup:
            return 'backup'
        elif self.size_kb > CRITICAL_SIZE_KB:
            return 'critical'
        elif self.size_kb > WARNING_SIZE_KB:
            return 'warning'
        elif self.age_hours > (DECORATIVE_AGE_DAYS * 24) and self.size_kb > 100:
            return 'decorative'
        else:
            return 'healthy'

def scan_state_files() -> Dict[str, List[StateFileStatus]]:
    """Scan all state files and classify them"""
    files = {
        'critical': [],
        'warning': [],
        'decorative': [],
        'backup': [],
        'healthy': []
    }

    for pattern in ['*.json', '*.yaml', '*.jsonl']:
        for file_path in STATE_DIR.glob(pattern):
            status = StateFileStatus(file_path)
            category = status.classify()
            files[category].append(status)

    # Sort by size (largest first)
    for category in files:
        files[category].sort(key=lambda x: x.size_kb, reverse=True)

    return files

def print_report(files: Dict[str, List[StateFileStatus]]):
    """Print health report"""
    print("=" * 60)
    print("  STATE FILE HEALTH MONITOR")
    print("  Pattern 157-159: Bloat Detection & Prevention")
    print("=" * 60)
    print()

    total_files = sum(len(f) for f in files.values())
    total_size_mb = sum(sum(s.size_kb for s in f) for f in files.values()) / 1024
    print(f"Total State Files: {total_files}")
    print(f"Total Size: {total_size_mb:.2f} MB")
    print()

    # Critical
    print(f"[CRITICAL] >{CRITICAL_SIZE_KB} KB - Crash Risk:")
    if not files['critical']:
        print("  [OK] None")
    else:
        for item in files['critical']:
            print(f"  [!] {item.name}: {item.size_kb} KB (age: {item.age_hours:.1f}h)")
    print()

    # Warning
    print(f"[WARNING] >{WARNING_SIZE_KB} KB:")
    if not files['warning']:
        print("  [OK] None")
    else:
        for item in files['warning']:
            print(f"  [!] {item.name}: {item.size_kb} KB (age: {item.age_hours:.1f}h)")
    print()

    # Decorative
    print(f"[DECORATIVE] >{DECORATIVE_AGE_DAYS} days old, >100KB:")
    if not files['decorative']:
        print("  [OK] None")
    else:
        for item in files['decorative']:
            age_days = round(item.age_hours / 24, 1)
            print(f"  [-] {item.name}: {item.size_kb} KB (age: {age_days} days)")
    print()

    # Backups
    print("[BACKUPS]:")
    if not files['backup']:
        print("  [OK] None")
    else:
        backup_size_mb = sum(b.size_kb for b in files['backup']) / 1024
        print(f"  [*] {len(files['backup'])} files, {backup_size_mb:.2f} MB total")
        if len(files['backup']) > MAX_BACKUPS:
            print(f"  [!] Exceeds max backups ({MAX_BACKUPS}) - cleanup recommended")
    print()

    # Healthy
    print("[HEALTHY]:")
    print(f"  [OK] {len(files['healthy'])} files (<{WARNING_SIZE_KB} KB, active)")
    print()

def auto_rotate(files: Dict[str, List[StateFileStatus]]):
    """Automatically rotate critical files"""
    if not files['critical']:
        print("No critical files to rotate.")
        return

    timestamp = datetime.now().strftime('%Y-%m-%d-%H%M')
    archive_dir = STATE_DIR / f"archive-{timestamp}"
    archive_dir.mkdir(exist_ok=True)

    print("=" * 60)
    print("  AUTO-ROTATION ENABLED")
    print("=" * 60)
    print()
    print(f"Archive directory: {archive_dir}")
    print()

    for item in files['critical']:
        # Backup
        backup_name = f"{item.name}.backup-{timestamp}"
        backup_path = archive_dir / backup_name
        shutil.copy2(item.path, backup_path)

        print(f"Rotating: {item.name} ({item.size_kb} KB)")
        print(f"  [OK] Archived to: {backup_name}")

        # Create fresh file
        if item.path.suffix == '.json':
            item.path.write_text('{}')
        elif item.path.suffix == '.yaml':
            item.path.write_text(f"# Fresh state file - rotated {timestamp}\n")
        elif item.path.suffix == '.jsonl':
            item.path.write_text('')  # Empty JSONL

        print(f"  [OK] Created fresh: {item.name}")

    # Cleanup old backups
    if len(files['backup']) > MAX_BACKUPS:
        files_to_delete = sorted(files['backup'], key=lambda x: x.age_hours, reverse=True)[MAX_BACKUPS:]
        for old in files_to_delete:
            old.path.unlink()
            print(f"  [-] Removed old backup: {old.name}")

    print()
    print("[OK] Auto-rotation complete!")
    print()

def main():
    import argparse
    parser = argparse.ArgumentParser(description='State File Health Monitor')
    parser.add_argument('--auto-rotate', action='store_true', help='Automatically rotate files >500KB')
    parser.add_argument('--report', action='store_true', help='Generate report only (no actions)')
    args = parser.parse_args()

    files = scan_state_files()
    print_report(files)

    if args.auto_rotate and files['critical']:
        auto_rotate(files)

    # Summary
    print("=" * 60)
    print("  SUMMARY")
    print("=" * 60)
    critical = len(files['critical'])
    warning = len(files['warning'])
    decorative = len(files['decorative'])
    healthy = len(files['healthy'])
    print(f"Critical: {critical} | Warning: {warning} | Decorative: {decorative} | Healthy: {healthy}")
    print()

    # Recommendations
    if files['critical'] and not args.auto_rotate:
        print("[!] RECOMMENDATION: Run with --auto-rotate to rotate critical files")
        print("    Command: python state-file-health-monitor.py --auto-rotate")

    if files['decorative']:
        print("[!] RECOMMENDATION: Review decorative files - may be safe to archive")

    # Exit code for automation
    if critical > 0:
        return 2  # Critical issues
    elif warning > 0:
        return 1  # Warnings
    else:
        return 0  # Healthy

if __name__ == '__main__':
    exit(main())
