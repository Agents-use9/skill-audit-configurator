#!/usr/bin/env python3
"""Zero-dependency Skill Audit & Per-Project Configurator CLI (Python 3 stdlib).

Scans global and project-level SKILL.md directories, flags Conflict, Stale,
Duplicate, and Scope-mismatch issues, enforces backup-before-clean SOP,
verifies post-clean state, and supports single-skill rollback.
"""

from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import hashlib
import json
import os
import re
import shutil
import sys
import tarfile
from pathlib import Path
from typing import Any


# Heuristic conflict groups: mutually competing tools/stacks in global scope.
CONFLICT_GROUPS: dict[str, dict[str, Any]] = {
    "browser-automation": {
        "label": "瀏覽器自動化 / DevTools 工具競爭",
        "basis": "參考 Syntax 1058（Scott 實例：同時裝 Chrome DevTools MCP 與 agent browser skill 致 agent 挑錯工具）",
        "keywords": ("chrome devtools", "playwright", "puppeteer", "agent browser", "browser automation", "headless browser"),
    },
    "js-test-runner": {
        "label": "JS/TS 測試框架規範競爭（示範規則）",
        "basis": "【示範規則】同語言生態之競爭測試框架同時放全域易混淆斷言與 mock 語法",
        "keywords": ("vitest", "jest"),
    },
    "python-pkg-manager": {
        "label": "Python 套件管理工具規範競爭（示範規則）",
        "basis": "【示範規則】poetry 與 uv 等指令互斥之工具鏈規範應依專案隔離",
        "keywords": ("poetry", "uv sync", "uv pip"),
    },
    "frontend-framework-bias": {
        "label": "特定前端框架關鍵字殘留與競爭",
        "basis": "參考 Syntax 1058（Scott 實例：全域 HTML skill 殘留特定框架字眼導致誤判程式碼庫）+ 示範框架競爭",
        "keywords": ("spelt", "svelte", "react spa", "create-react-app"),
    },
    "deploy-target": {
        "label": "部署目標平台規範競爭（示範規則）",
        "basis": "【示範規則】不同 PaaS / 部署目標同時常駐全域會導致產生錯誤設定檔",
        "keywords": ("vercel", "railway", "fly.io", "docker deploy"),
    },
}

# Heuristic domain clusters for duplicate / overlap detection.
DUPLICATE_CLUSTERS: dict[str, tuple[str, ...]] = {
    "frontend-pack-overlap": ("mega-pack", "tailwind", "a11y", "accessibility", "seo meta"),
    "social-copywriting": ("social post", "ig caption", "thread hook", "instagram"),
    "sql-database-helper": ("sql", "postgres", "db schema", "database query"),
    "micro-refactoring": ("rename variable", "clean function", "dry refactor", "extract helper"),
}

# Keywords suggesting project-level placement rather than global scope.
PROJECT_SCOPE_HINTS: dict[str, tuple[str, ...]] = {
    "web-frontend": ("nextjs", "next.js", "shadcn", "prisma", "stripe", "playwright", "i18n", "zod", "sentry", "react", "tailwind", "vitest", "jest"),
    "python-backend": ("fastapi", "pydantic", "alembic", "pytest", "ruff", "celery", "pandas", "poetry", "uv "),
}

STALE_BODY_MARKERS: tuple[str, ...] = (
    "webpack 4",
    "next.js 12",
    "pages router",
    "node 16",
    "nodejs 16",
    "openai v3",
    ".eslintrc",
    "eslint v8",
    "python 3.8",
    "create-react-app",
    "docker-compose v1",
    "tailwind v3",
    "temporary hackathon",
    "one-off",
)


@dataclasses.dataclass
class SkillRecord:
    """Parsed metadata and audit findings for a single skill directory."""

    folder_name: str
    scope: str  # "global" or project name
    path: Path
    skill_md_path: Path
    name: str | None
    description: str | None
    updated: str | None
    deprecated: bool
    tags: list[str]
    body: str
    body_nonempty_chars: int
    issues: list[dict[str, str]] = dataclasses.field(default_factory=list)
    recommendation: str = "keep-global"

    def to_dict(self) -> dict[str, Any]:
        return {
            "folder_name": self.folder_name,
            "scope": self.scope,
            "path": str(self.path),
            "name": self.name,
            "description": self.description,
            "updated": self.updated,
            "deprecated": self.deprecated,
            "tags": self.tags,
            "body_nonempty_chars": self.body_nonempty_chars,
            "issues": self.issues,
            "recommendation": self.recommendation,
        }


def parse_frontmatter(text: str) -> tuple[dict[str, Any], str]:
    """Parse simple YAML frontmatter from SKILL.md without external packages."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text

    end_idx = None
    for idx in range(1, len(lines)):
        if lines[idx].strip() == "---":
            end_idx = idx
            break
    if end_idx is None:
        return {}, text

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :])
    meta: dict[str, Any] = {}

    i = 0
    while i < len(fm_lines):
        raw = fm_lines[i]
        stripped = raw.strip()
        if not stripped or stripped.startswith("#"):
            i += 1
            continue
        if ":" not in raw:
            i += 1
            continue
        key, val = raw.split(":", 1)
        key = key.strip()
        val = val.strip()

        # Handle folded/literal multiline scalar (>- or |)
        if val in (">-", ">", "|", "|-"):
            collected: list[str] = []
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith("  ") or fm_lines[i].startswith("\t") or fm_lines[i].strip() == ""):
                if fm_lines[i].strip():
                    collected.append(fm_lines[i].strip())
                i += 1
            meta[key] = " ".join(collected).strip()
            continue

        # Handle simple inline list [a, b]
        if val.startswith("[") and val.endswith("]"):
            inner = val[1:-1].strip()
            meta[key] = [item.strip().strip("'\"") for item in inner.split(",") if item.strip()]
            i += 1
            continue

        # Handle YAML list lines (- item)
        if val == "":
            items: list[str] = []
            j = i + 1
            while j < len(fm_lines) and fm_lines[j].lstrip().startswith("- "):
                items.append(fm_lines[j].lstrip()[2:].strip().strip("'\""))
                j += 1
            if items:
                meta[key] = items
                i = j
                continue

        # Strip surrounding quotes
        if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
            val = val[1:-1]
        if val.lower() == "true":
            meta[key] = True
        elif val.lower() == "false":
            meta[key] = False
        else:
            meta[key] = val
        i += 1

    return meta, body


def discover_skills(root_dir: Path, scope: str) -> list[SkillRecord]:
    """Discover skill subdirectories containing SKILL.md under root_dir."""
    records: list[SkillRecord] = []
    if not root_dir.exists():
        return records

    for entry in sorted(root_dir.iterdir(), key=lambda p: p.name):
        if entry.name.startswith(".") or not entry.is_dir():
            continue
        skill_md = entry / "SKILL.md"
        if not skill_md.exists():
            continue
        text = skill_md.read_text(encoding="utf-8", errors="replace")
        meta, body = parse_frontmatter(text)
        raw_tags = meta.get("tags", [])
        if isinstance(raw_tags, str):
            tags = [t.strip() for t in raw_tags.split(",") if t.strip()]
        elif isinstance(raw_tags, list):
            tags = [str(t) for t in raw_tags]
        else:
            tags = []

        body_chars = len(re.sub(r"\s+", "", body))
        records.append(
            SkillRecord(
                folder_name=entry.name,
                scope=scope,
                path=entry,
                skill_md_path=skill_md,
                name=str(meta["name"]).strip() if meta.get("name") else None,
                description=str(meta["description"]).strip() if meta.get("description") else None,
                updated=str(meta["updated"]).strip() if meta.get("updated") else None,
                deprecated=bool(meta.get("deprecated", False)),
                tags=tags,
                body=body,
                body_nonempty_chars=body_chars,
            )
        )
    return records


def _searchable_text(rec: SkillRecord) -> str:
    parts = [rec.folder_name, rec.name or "", rec.description or "", " ".join(rec.tags), rec.body]
    return "\n".join(parts).lower()


def _contains_keyword(text: str, kw: str) -> bool:
    """Match keyword cleanly, using word boundaries for short alphanumeric tokens."""
    if re.fullmatch(r"[a-z0-9_.-]+", kw):
        return re.search(rf"(?<![a-z0-9]){re.escape(kw)}(?![a-z0-9])", text) is not None
    return kw in text


def _parse_iso_date(date_str: str | None) -> dt.date | None:
    if not date_str:
        return None
    m = re.match(r"^(\d{4})-(\d{2})-(\d{2})", date_str.strip())
    if not m:
        return None
    try:
        return dt.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    except ValueError:
        return None


def analyze_skills(
    global_skills: list[SkillRecord],
    project_skills: list[SkillRecord],
    reference_date: dt.date,
    stale_days: int = 180,
) -> dict[str, Any]:
    """Classify skills into Conflict, Stale, Duplicate, Project-Only, and Keep-Global."""
    all_records = global_skills + project_skills

    # 1. Stale / Broken check (on each record independently)
    for rec in all_records:
        text = _searchable_text(rec)
        if not rec.name or not rec.description:
            missing = [f for f, v in (("name", rec.name), ("description", rec.description)) if not v]
            rec.issues.append({
                "category": "stale",
                "rule": "broken-frontmatter",
                "detail": f"缺少必要 YAML frontmatter 欄位：{', '.join(missing)}",
            })
        if rec.body_nonempty_chars < 40:
            rec.issues.append({
                "category": "stale",
                "rule": "empty-stub",
                "detail": f"SKILL.md 內文有效字元僅 {rec.body_nonempty_chars} 字元（疑似未完成空殼）",
            })
        if rec.deprecated:
            rec.issues.append({
                "category": "stale",
                "rule": "deprecated-flag",
                "detail": "frontmatter 明確標註 deprecated: true",
            })
        upd = _parse_iso_date(rec.updated)
        if upd is not None and (reference_date - upd).days > stale_days:
            age = (reference_date - upd).days
            rec.issues.append({
                "category": "stale",
                "rule": "outdated-timestamp",
                "detail": f"最後更新 {rec.updated}（距基準日已 {age} 天 > {stale_days} 天）",
            })
        for marker in STALE_BODY_MARKERS:
            if marker in text:
                rec.issues.append({
                    "category": "stale",
                    "rule": "legacy-tech-marker",
                    "detail": f"偵測到舊版／已過時或一次性標記關鍵字：{marker}",
                })
                break

    # 2. Name shadowing & duplicate names across global & projects
    by_name: dict[str, list[SkillRecord]] = {}
    for rec in all_records:
        key = (rec.name or rec.folder_name).lower()
        by_name.setdefault(key, []).append(rec)

    for key, grp in by_name.items():
        if len(grp) > 1:
            scopes = ", ".join(r.scope for r in grp)
            for r in grp:
                r.issues.append({
                    "category": "conflict",
                    "rule": "name-shadowing",
                    "detail": f"同名 skill `{key}` 同時存在於多個位置（{scopes}），專案層會覆蓋全域層",
                })

    # 3. Conflict groups among global skills
    conflict_findings: list[dict[str, Any]] = []
    for gid, cfg in CONFLICT_GROUPS.items():
        matched: list[SkillRecord] = []
        for rec in global_skills:
            txt = _searchable_text(rec)
            if any(_contains_keyword(txt, kw) for kw in cfg["keywords"]):
                matched.append(rec)
        if len(matched) >= 2:
            names = [r.folder_name for r in matched]
            conflict_findings.append({
                "group": gid,
                "label": cfg["label"],
                "basis": cfg["basis"],
                "skills": names,
            })
            for rec in matched:
                others = [n for n in names if n != rec.folder_name]
                rec.issues.append({
                    "category": "conflict",
                    "rule": f"competing-group:{gid}",
                    "detail": f"{cfg['label']}，同組還有：{', '.join(others)}",
                })

    # 4. Duplicate clusters among global skills
    duplicate_findings: list[dict[str, Any]] = []
    for cid, kws in DUPLICATE_CLUSTERS.items():
        matched = [r for r in global_skills if any(_contains_keyword(_searchable_text(r), kw) for kw in kws)]
        if len(matched) >= 2:
            names = [r.folder_name for r in matched]
            duplicate_findings.append({
                "cluster": cid,
                "skills": names,
            })
            for rec in matched:
                others = [n for n in names if n != rec.folder_name]
                rec.issues.append({
                    "category": "duplicate",
                    "rule": f"cluster:{cid}",
                    "detail": f"功能高度重疊群組 `{cid}`（同群組：{', '.join(others)}）",
                })

    # 5. Compute recommendations for global skills
    for rec in global_skills:
        cats = {iss["category"] for iss in rec.issues}
        txt = _searchable_text(rec)
        if "stale" in cats:
            rec.recommendation = "archive-stale"
        elif "duplicate" in cats:
            rec.recommendation = "dedupe-or-archive"
        elif "conflict" in cats:
            # Determine if a project-specific fit exists
            if any(kw in txt for kw in PROJECT_SCOPE_HINTS["web-frontend"]):
                rec.recommendation = "move-to-project:web-frontend"
            elif any(kw in txt for kw in PROJECT_SCOPE_HINTS["python-backend"]):
                rec.recommendation = "move-to-project:python-backend"
            else:
                rec.recommendation = "resolve-conflict"
        else:
            if any(kw in txt for kw in PROJECT_SCOPE_HINTS["web-frontend"]):
                rec.recommendation = "move-to-project:web-frontend"
            elif any(kw in txt for kw in PROJECT_SCOPE_HINTS["python-backend"]):
                rec.recommendation = "move-to-project:python-backend"
            else:
                rec.recommendation = "keep-global"

    summary = {
        "reference_date": reference_date.isoformat(),
        "stale_days_threshold": stale_days,
        "global_total": len(global_skills),
        "project_total": len(project_skills),
        "flagged_conflict": sum(1 for r in global_skills if any(i["category"] == "conflict" for i in r.issues)),
        "flagged_stale": sum(1 for r in global_skills if any(i["category"] == "stale" for i in r.issues)),
        "flagged_duplicate": sum(1 for r in global_skills if any(i["category"] == "duplicate" for i in r.issues)),
        "recommended_keep_global": sum(1 for r in global_skills if r.recommendation == "keep-global"),
        "recommended_move_to_project": sum(1 for r in global_skills if r.recommendation.startswith("move-to-project:")),
        "recommended_archive_or_dedupe": sum(1 for r in global_skills if r.recommendation in ("archive-stale", "dedupe-or-archive")),
        "recommended_resolve_conflict": sum(1 for r in global_skills if r.recommendation == "resolve-conflict"),
    }

    return {
        "summary": summary,
        "conflict_groups": conflict_findings,
        "duplicate_clusters": duplicate_findings,
        "global_skills": [r.to_dict() for r in global_skills],
        "project_skills": [r.to_dict() for r in project_skills],
    }


def render_markdown_report(result: dict[str, Any]) -> str:
    """Format audit result as a readable Traditional Chinese Markdown report."""
    s = result["summary"]
    lines: list[str] = [
        "# 全域 Skills 稽核報告",
        "",
        f"- 稽核基準日：`{s['reference_date']}`（過時門檻：`{s['stale_days_threshold']}` 天）",
        f"- 全域 skills 總數：**{s['global_total']}**",
        f"- 專案層 skills 總數：**{s['project_total']}**",
        "",
        "## 一、分類統計摘要",
        "",
        "| 類別 / 處置建議 | 數量 | 說明 |",
        "| :--- | :---: | :--- |",
        f"| 衝突標記（Conflict） | {s['flagged_conflict']} | 與其他全域或專案 skill 搶工具、框架字眼污染或同名覆蓋 |",
        f"| 過時標記（Stale / Broken） | {s['flagged_stale']} | 超過維護期限、deprecated、舊版技術標記或 frontmatter 殘缺 |",
        f"| 重複標記（Duplicate） | {s['flagged_duplicate']} | 與合集包或同功能 skill 高度重疊 |",
        f"| 建議保留於全域（Keep Global） | {s['recommended_keep_global']} | 跨專案通用且無衝突/過時/重複異常 |",
        f"| 建議下放專案層（Move to Project） | {s['recommended_move_to_project']} | 具明確語言或框架邊界，放專案層更安全 |",
        f"| 建議人工裁決衝突（Resolve Conflict） | {s['recommended_resolve_conflict']} | 同名或目標平台衝突，需逐一拍板留誰 |",
        f"| 建議封存/去重（Archive / Dedupe） | {s['recommended_archive_or_dedupe']} | 過時或重複冗餘，先備份再移入封存區 |",
        "",
        "## 二、偵測到的衝突群組",
        "",
    ]

    if not result["conflict_groups"]:
        lines.append("（無衝突群組）")
    else:
        for cg in result["conflict_groups"]:
            lines.append(f"- **{cg['label']}** (`{cg['group']}`)")
            lines.append(f"  - 依據：{cg['basis']}")
            lines.append(f"  - 涉及 skills：`{', '.join(cg['skills'])}`")

    lines.extend(["", "## 三、偵測到的重複群組", ""])
    if not result["duplicate_clusters"]:
        lines.append("（無重複群組）")
    else:
        for dc in result["duplicate_clusters"]:
            lines.append(f"- `{dc['cluster']}`：`{', '.join(dc['skills'])}`")

    lines.extend([
        "",
        "## 四、全域 Skills 逐項稽核清單",
        "",
        "| # | Skill 資料夾 | 問題類別 | 建議處置 | 關鍵說明 |",
        "| :---: | :--- | :--- | :--- | :--- |",
    ])
    for idx, item in enumerate(result["global_skills"], start=1):
        cats = sorted({iss["category"] for iss in item["issues"]})
        cat_str = ", ".join(cats) if cats else "clean"
        if item["issues"]:
            detail = "; ".join(iss["detail"] for iss in item["issues"])
        elif item["recommendation"].startswith("move-to-project:"):
            detail = "無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層"
        else:
            detail = "無異常，跨專案通用"
        lines.append(f"| {idx} | `{item['folder_name']}` | `{cat_str}` | `{item['recommendation']}` | {detail} |")

    return "\n".join(lines) + "\n"


def _dir_inventory(root_dir: Path) -> list[dict[str, str]]:
    items: list[dict[str, str]] = []
    for file_path in sorted(p for p in root_dir.rglob("*") if p.is_file()):
        rel = file_path.relative_to(root_dir).as_posix()
        digest = hashlib.sha256(file_path.read_bytes()).hexdigest()
        items.append({"relpath": rel, "sha256": digest})
    return items


def create_backup(global_dir: Path, backup_dir: Path, project_dirs: list[Path] | None = None) -> dict[str, Any]:
    """Create and verify a tar.gz backup before any destructive cleanup."""
    backup_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    archive_path = backup_dir / f"skills-backup-{stamp}.tar.gz"
    manifest_path = backup_dir / f"skills-backup-{stamp}-manifest.json"

    sources: dict[str, Path] = {"global": global_dir}
    for p in project_dirs or []:
        sources[f"project_{p.parent.parent.name if p.parent.name == 'skills' else p.name}"] = p

    manifest: dict[str, Any] = {"created_utc": stamp, "archive": str(archive_path), "sources": {}}
    total_files = 0
    with tarfile.open(archive_path, "w:gz") as tf:
        for label, src in sources.items():
            if not src.exists():
                continue
            inv = _dir_inventory(src)
            total_files += len(inv)
            manifest["sources"][label] = {"root": str(src), "file_count": len(inv), "files": inv}
            tf.add(src, arcname=label)

    # Verify archive can be opened and file count matches
    with tarfile.open(archive_path, "r:gz") as tf:
        archived_files = [m for m in tf.getmembers() if m.isfile()]
    if len(archived_files) != total_files:
        raise RuntimeError(f"備份驗證失敗：預期 {total_files} 檔，壓縮檔實含 {len(archived_files)} 檔")

    manifest["verified_archived_file_count"] = len(archived_files)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "archive_path": str(archive_path),
        "manifest_path": str(manifest_path),
        "verified_file_count": len(archived_files),
    }


def apply_cleanup_plan(
    global_dir: Path,
    plan_path: Path,
    backup_dir: Path,
    quarantine_dir: Path,
    project_targets: dict[str, Path],
) -> dict[str, Any]:
    """Execute backup -> move-to-project / quarantine -> post-clean verification."""
    plan = json.loads(plan_path.read_text(encoding="utf-8"))
    backup_info = create_backup(global_dir, backup_dir, list(project_targets.values()))

    quarantine_dir.mkdir(parents=True, exist_ok=True)
    moved_to_project: list[dict[str, str]] = []
    quarantined: list[str] = []
    kept: list[str] = list(plan.get("keep_global", []))

    for target_key, skill_names in plan.get("move_to_project", {}).items():
        if target_key not in project_targets:
            raise KeyError(f"未設定專案目標路徑：{target_key}")
        dest_root = project_targets[target_key]
        dest_root.mkdir(parents=True, exist_ok=True)
        for name in skill_names:
            src = global_dir / name
            dst = dest_root / name
            if not src.exists():
                raise FileNotFoundError(f"找不到待遷移 skill：{src}")
            if dst.exists():
                shutil.rmtree(dst)
            shutil.move(str(src), str(dst))
            moved_to_project.append({"skill": name, "target": target_key, "dest": str(dst)})

    for name in plan.get("archive", []):
        src = global_dir / name
        dst = quarantine_dir / name
        if not src.exists():
            raise FileNotFoundError(f"找不到待封存 skill：{src}")
        if dst.exists():
            shutil.rmtree(dst)
        shutil.move(str(src), str(dst))
        quarantined.append(name)

    # Also support resolving shadowed project skills if specified
    removed_project_shadows: list[str] = []
    for item in plan.get("archive_project_skills", []):
        proj_key = item["project"]
        skill_name = item["skill"]
        src = project_targets[proj_key] / skill_name
        if src.exists():
            dst = quarantine_dir / f"project_{proj_key}__{skill_name}"
            if dst.exists():
                shutil.rmtree(dst)
            shutil.move(str(src), str(dst))
            removed_project_shadows.append(f"{proj_key}/{skill_name}")

    verify_info = verify_workspace(global_dir, list(project_targets.values()))
    return {
        "backup": backup_info,
        "kept_global_count": len(kept),
        "moved_to_project_count": len(moved_to_project),
        "quarantined_count": len(quarantined),
        "removed_project_shadows": removed_project_shadows,
        "verification": verify_info,
    }


def verify_workspace(global_dir: Path, project_dirs: list[Path] | None = None) -> dict[str, Any]:
    """Verify post-cleanup skill directories: symlinks, frontmatter, name shadowing."""
    broken_symlinks: list[str] = []
    for root in [global_dir] + (project_dirs or []):
        if not root.exists():
            continue
        for p in root.rglob("*"):
            if p.is_symlink() and not p.exists():
                broken_symlinks.append(str(p))

    global_recs = discover_skills(global_dir, "global")
    project_recs: list[SkillRecord] = []
    for p in project_dirs or []:
        label = p.parent.parent.name if p.parent.name in (".agents", ".claude", ".cursor") else p.name
        project_recs.extend(discover_skills(p, label))

    invalid_frontmatter: list[str] = []
    seen_names: dict[str, list[str]] = {}
    for rec in global_recs + project_recs:
        if not rec.name or not rec.description:
            invalid_frontmatter.append(f"{rec.scope}:{rec.folder_name}")
        key = (rec.name or rec.folder_name).lower()
        seen_names.setdefault(key, []).append(rec.scope)

    shadowed = {k: v for k, v in seen_names.items() if len(v) > 1}
    return {
        "global_remaining": len(global_recs),
        "project_remaining": len(project_recs),
        "broken_symlinks": broken_symlinks,
        "invalid_frontmatter": invalid_frontmatter,
        "name_shadowing": shadowed,
        "ok": not broken_symlinks and not invalid_frontmatter and not shadowed,
    }


def restore_from_backup(archive_path: Path, skill_name: str, dest_global_dir: Path) -> Path:
    """Restore a single skill directory from a tar.gz backup archive."""
    prefix = f"global/{skill_name}/"
    extracted = 0
    dest_global_dir.mkdir(parents=True, exist_ok=True)
    with tarfile.open(archive_path, "r:gz") as tf:
        members = [m for m in tf.getmembers() if m.name == f"global/{skill_name}" or m.name.startswith(prefix)]
        if not members:
            raise KeyError(f"備份檔內找不到 skill：{skill_name}")
        for m in members:
            rel = Path(m.name).relative_to("global")
            target = (dest_global_dir / rel).resolve()
            if not str(target).startswith(str(dest_global_dir.resolve())):
                raise ValueError(f"不安全的路徑：{m.name}")
            if m.isdir():
                target.mkdir(parents=True, exist_ok=True)
            elif m.isfile():
                target.parent.mkdir(parents=True, exist_ok=True)
                fobj = tf.extractfile(m)
                if fobj is not None:
                    target.write_bytes(fobj.read())
                    extracted += 1
    if extracted == 0:
        raise RuntimeError(f"復原失敗：{skill_name} 未解出任何檔案")
    return dest_global_dir / skill_name


def _parse_kv_paths(items: list[str] | None) -> dict[str, Path]:
    out: dict[str, Path] = {}
    for item in items or []:
        if "=" not in item:
            raise ValueError(f"格式必須為 name=path，收到：{item}")
        k, v = item.split("=", 1)
        out[k.strip()] = Path(v.strip())
    return out


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="全域 Skills 稽核／按專案配置 CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    p_scan = sub.add_parser("scan", help="掃描全域與專案 skills 並輸出稽核報告")
    p_scan.add_argument("--global-dir", required=True, type=Path, help="全域 skills 目錄路徑")
    p_scan.add_argument("--project", action="append", default=[], help="專案目錄（格式：name=/path/to/skills）")
    p_scan.add_argument("--reference-date", default="2026-11-30", help="過時判斷基準日 YYYY-MM-DD")
    p_scan.add_argument("--stale-days", type=int, default=180, help="超過幾天未更新視為過時")
    p_scan.add_argument("--format", choices=("md", "json"), default="md", help="輸出格式")
    p_scan.add_argument("--output", type=Path, help="將報告寫入檔案")

    p_bak = sub.add_parser("backup", help="清理前建立並驗證 tar.gz 備份")
    p_bak.add_argument("--global-dir", required=True, type=Path)
    p_bak.add_argument("--backup-dir", required=True, type=Path)
    p_bak.add_argument("--project", action="append", default=[])

    p_apply = sub.add_parser("apply", help="依計畫執行：先備份→遷移/封存→清理後驗證")
    p_apply.add_argument("--global-dir", required=True, type=Path)
    p_apply.add_argument("--plan", required=True, type=Path)
    p_apply.add_argument("--backup-dir", required=True, type=Path)
    p_apply.add_argument("--quarantine-dir", required=True, type=Path)
    p_apply.add_argument("--project", action="append", default=[])

    p_ver = sub.add_parser("verify", help="清理後驗證（斷連結、frontmatter、重名覆蓋）")
    p_ver.add_argument("--global-dir", required=True, type=Path)
    p_ver.add_argument("--project", action="append", default=[])

    p_res = sub.add_parser("restore", help="從備份檔單一復原指定 skill（Rollback）")
    p_res.add_argument("--archive", required=True, type=Path)
    p_res.add_argument("--skill", required=True)
    p_res.add_argument("--global-dir", required=True, type=Path)

    args = parser.parse_args(argv)

    if args.command == "scan":
        proj_map = _parse_kv_paths(args.project)
        g_recs = discover_skills(args.global_dir, "global")
        p_recs: list[SkillRecord] = []
        for name, pdir in proj_map.items():
            p_recs.extend(discover_skills(pdir, name))
        ref_date = dt.date.fromisoformat(args.reference_date)
        res = analyze_skills(g_recs, p_recs, reference_date=ref_date, stale_days=args.stale_days)
        rendered = json.dumps(res, ensure_ascii=False, indent=2) if args.format == "json" else render_markdown_report(res)
        if args.output:
            args.output.parent.mkdir(parents=True, exist_ok=True)
            args.output.write_text(rendered, encoding="utf-8")
        else:
            sys.stdout.write(rendered)
        return 0

    if args.command == "backup":
        proj_map = _parse_kv_paths(args.project)
        info = create_backup(args.global_dir, args.backup_dir, list(proj_map.values()))
        sys.stdout.write(json.dumps(info, ensure_ascii=False, indent=2) + "\n")
        return 0

    if args.command == "apply":
        proj_map = _parse_kv_paths(args.project)
        info = apply_cleanup_plan(args.global_dir, args.plan, args.backup_dir, args.quarantine_dir, proj_map)
        sys.stdout.write(json.dumps(info, ensure_ascii=False, indent=2) + "\n")
        return 0 if info["verification"]["ok"] else 1

    if args.command == "verify":
        proj_map = _parse_kv_paths(args.project)
        info = verify_workspace(args.global_dir, list(proj_map.values()))
        sys.stdout.write(json.dumps(info, ensure_ascii=False, indent=2) + "\n")
        return 0 if info["ok"] else 1

    if args.command == "restore":
        restored_path = restore_from_backup(args.archive, args.skill, args.global_dir)
        sys.stdout.write(json.dumps({"restored": str(restored_path)}, ensure_ascii=False, indent=2) + "\n")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
