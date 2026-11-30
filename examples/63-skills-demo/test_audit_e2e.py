#!/usr/bin/env python3
"""End-to-end runnable verification for the 63-skill demo audit & cleanup SOP.

Copies the 63-skill demo fixture into an isolated temporary directory, runs:
1. Pre-cleanup scan (verifies 63 global skills + Conflict/Stale/Duplicate/Shadowing flags)
2. Backup -> Cleanup Plan Apply -> Post-clean Verification
3. Rollback check (restores a single archived skill from tar.gz backup)
"""

from __future__ import annotations

import datetime as dt
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

DEMO_DIR = Path(__file__).resolve().parent
SCRIPTS_DIR = DEMO_DIR.parent.parent / "scripts"
sys.path.insert(0, str(SCRIPTS_DIR))

import audit_skills  # noqa: E402


class TestSixtyThreeSkillsAuditSOP(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp(prefix="skill-audit-63-test-"))
        self.work_demo = self.tmp / "63-skills-demo"
        shutil.copytree(DEMO_DIR, self.work_demo, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))

        self.global_dir = self.work_demo / "global-skills"
        self.proj_a = self.work_demo / "projects" / "project-a-web-app" / ".agents" / "skills"
        self.proj_b = self.work_demo / "projects" / "project-b-python-api" / ".agents" / "skills"
        self.plan_path = self.work_demo / "cleanup-plan.json"
        self.backup_dir = self.tmp / "backups"
        self.quarantine_dir = self.tmp / "quarantine"

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_01_scan_detects_63_skills_and_all_three_categories(self) -> None:
        g_recs = audit_skills.discover_skills(self.global_dir, "global")
        p_recs = (
            audit_skills.discover_skills(self.proj_a, "project-a-web-app")
            + audit_skills.discover_skills(self.proj_b, "project-b-python-api")
        )
        self.assertEqual(len(g_recs), 63)
        self.assertEqual(len(p_recs), 1)

        report = audit_skills.analyze_skills(
            g_recs,
            p_recs,
            reference_date=dt.date(2026, 11, 30),
            stale_days=180,
        )
        s = report["summary"]
        self.assertEqual(s["global_total"], 63)
        self.assertGreaterEqual(s["flagged_conflict"], 10)
        self.assertEqual(s["flagged_stale"], 14)
        self.assertGreaterEqual(s["flagged_duplicate"], 16)
        self.assertEqual(s["recommended_keep_global"], 8)

        # Verify deploy-helper shadowing between global and project-b is detected
        shadowed_groups = [
            r for r in report["global_skills"]
            if r["folder_name"] == "deploy-helper"
            and any(i["rule"] == "name-shadowing" for i in r["issues"])
        ]
        self.assertEqual(len(shadowed_groups), 1)

        # Verify broken frontmatter is detected
        broken = [
            r for r in report["global_skills"]
            if r["folder_name"] == "demo-broken-frontmatter"
            and any(i["rule"] == "broken-frontmatter" for i in r["issues"])
        ]
        self.assertEqual(len(broken), 1)

    def test_02_backup_apply_verify_and_rollback(self) -> None:
        targets = {
            "project-a-web-app": self.proj_a,
            "project-b-python-api": self.proj_b,
        }
        result = audit_skills.apply_cleanup_plan(
            global_dir=self.global_dir,
            plan_path=self.plan_path,
            backup_dir=self.backup_dir,
            quarantine_dir=self.quarantine_dir,
            project_targets=targets,
        )

        self.assertEqual(result["backup"]["verified_file_count"], 64)  # 63 global + 1 project-b SKILL.md
        self.assertEqual(result["kept_global_count"], 8)
        self.assertEqual(result["moved_to_project_count"], 19)  # 11 -> proj_a, 8 -> proj_b
        self.assertEqual(result["quarantined_count"], 36)

        v = result["verification"]
        self.assertTrue(v["ok"], msg=f"Post-clean verification failed: {json.dumps(v, ensure_ascii=False)}")
        self.assertEqual(v["global_remaining"], 8)
        self.assertEqual(v["project_remaining"], 20)  # 11 in proj_a + (8 moved + 1 existing deploy-helper) in proj_b
        self.assertEqual(v["broken_symlinks"], [])
        self.assertEqual(v["invalid_frontmatter"], [])
        self.assertEqual(v["name_shadowing"], {})

        # Verify rollback of a quarantined skill from tar.gz archive
        archive_path = Path(result["backup"]["archive_path"])
        restored = audit_skills.restore_from_backup(archive_path, "demo-agent-browser", self.global_dir)
        self.assertTrue((restored / "SKILL.md").exists())
        self.assertEqual(len(audit_skills.discover_skills(self.global_dir, "global")), 9)


if __name__ == "__main__":
    unittest.main(verbosity=2)
