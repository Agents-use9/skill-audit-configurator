#!/usr/bin/env python3
"""Generate a deterministic 63-skill demo workspace for skill-audit-configurator.

All generated skills are synthetic demo fixtures (NOT real user data) designed
to test Conflict, Stale, Duplicate, Project-Only, and Keep-Global detection.
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path


DEMO_HEADER = "<!-- DEMO FIXTURE: 示範假資料，非真實用戶資料 -->"


def _skill_md(
    name: str | None,
    description: str | None,
    updated: str,
    tags: list[str],
    body: str,
    deprecated: bool = False,
) -> str:
    fm_lines = ["---"]
    if name is not None:
        fm_lines.append(f"name: {name}")
    if description is not None:
        fm_lines.append(f'description: "{description}"')
    fm_lines.append(f"updated: {updated}")
    if deprecated:
        fm_lines.append("deprecated: true")
    fm_lines.append(f"tags: [{', '.join(tags)}]")
    fm_lines.append("---")
    return "\n".join(fm_lines) + f"\n\n{DEMO_HEADER}\n\n{body.strip()}\n"


def build_demo_specs() -> list[tuple[str, str]]:
    """Return exactly 63 (folder_name, SKILL.md content) pairs."""
    specs: list[tuple[str, str]] = []

    # 1. Keep in Global (8 skills)
    keep_global = [
        ("git-commit-conventions", "統一團隊 Conventional Commits 格式與變更摘要規範，適用於所有 Git 倉庫。", ["git", "global"]),
        ("code-review-basics", "程式碼審查基本檢查清單：可讀性、錯誤處理與安全性紅線。", ["review", "global"]),
        ("security-secret-scan", "提交前檢查是否誤洩漏 API Key、Token 與私密金鑰。", ["security", "global"]),
        ("markdown-doc-lint", "檢查 Markdown 文件標題層級、斷鏈與程式碼區塊語言標註。", ["docs", "global"]),
        ("requirement-locker", "在寫碼前鎖定做什麼、不做什麼與驗收邊界，避免 AI 擅自膨脹功能。", ["spec", "global"]),
        ("false-green-detector", "審查測試是否流於同義反覆或過度 Mock，確保驗證真實行為。", ["testing", "global"]),
        ("license-risk-checker", "引入第三方套件前排查 MIT、Apache-2.0 與 GPL 等授權相容性風險。", ["license", "global"]),
        ("skill-audit-configurator", "定期稽核全域與專案層 skills，標出衝突、過時與重複項目並產出清理計畫。", ["audit", "global"]),
    ]
    for folder, desc, tags in keep_global:
        body = (
            f"# {folder}\n\n"
            "## 適用時機\n跨所有軟體專案皆適用的通用規範，建議保留於全域層。\n\n"
            "## 執行步驟\n1. 先讀取本目錄檢查項目。\n2. 執行靜態與邏輯核對後回報結果。\n"
        )
        specs.append((folder, _skill_md(folder, desc, "2026-11-20", tags, body)))

    # 2. Conflict group (10 skills across 5 competing pairs)
    conflicts = [
        (
            "demo-chrome-devtools-mcp",
            "使用 Chrome DevTools MCP 進行瀏覽器 DOM 檢查、Console 監看與網路除錯。",
            ["browser", "devtools"],
            "# Chrome DevTools MCP (Demo)\n\n建議僅在需要瀏覽器除錯的 Web 前端專案掛載，避免與其他瀏覽器工具同置全域。\n",
        ),
        (
            "demo-agent-browser",
            "使用 agent browser automation 進行頁面點擊、截圖與端對端瀏覽測試。",
            ["browser", "automation"],
            "# Agent Browser (Demo)\n\n與 Chrome DevTools MCP 同屬瀏覽器控制工具，同時放全域容易導致 agent 隨機挑錯工具。\n",
        ),
        (
            "deploy-helper",
            "協助產生 Vercel 部署設定與 Preview 環境檢查流程。",
            ["deploy", "vercel"],
            "# Deploy Helper - Global Vercel Edition (Demo)\n\n注意：若專案層亦存在同名 deploy-helper，專案層會覆蓋本全域設定。\n",
        ),
        (
            "demo-deploy-railway",
            "協助設定 Railway 服務部署與環境變數檢查流程。",
            ["deploy", "railway"],
            "# Deploy Railway (Demo)\n\n與 deploy-helper 的 Vercel 設定屬不同目標平台規範，應只放各自專案。\n",
        ),
        (
            "demo-html-spelt-legacy",
            "HTML 模板與頁面元件寫法指引（注意：此示範檔殘留了 10 mentions of spelt 假設）。",
            ["html", "frontend"],
            "# HTML Legacy Skill (Demo)\n\n本示範檔故意模擬殘留特定字眼（10 mentions of spelt）造成 agent 誤判非相關專案的現象。\n",
        ),
        (
            "demo-react-strict-spa",
            "強制所有前端頁面皆使用 React SPA 架構與單頁路由狀態管理。",
            ["react", "frontend"],
            "# React Strict SPA (Demo)\n\n含強烈單一框架偏見，放全域會污染其他非 React 專案，應下放對應專案層。\n",
        ),
        (
            "demo-vitest-runner",
            "使用 Vitest 撰寫單元測試，包含 vi.mock 與 expect 斷言規範。",
            ["testing", "vitest"],
            "# Vitest Runner (Demo)\n\n針對使用 Vitest 的 JS/TS 專案使用；與 Jest 同時放全域會混淆 mock API。\n",
        ),
        (
            "demo-jest-runner",
            "使用 Jest 撰寫單元測試，包含 jest.mock 與測試設定規範。",
            ["testing", "jest"],
            "# Jest Runner (Demo)\n\n針對使用 Jest 的專案使用；應放對應專案層而非全域。\n",
        ),
        (
            "demo-poetry-workflow",
            "強制使用 poetry install 與 poetry run 管理 Python 相依套件。",
            ["python", "poetry"],
            "# Poetry Workflow (Demo)\n\n與 uv workflow 互斥，僅適用於採用 Poetry 的 Python 專案。\n",
        ),
        (
            "demo-uv-workflow",
            "強制使用 uv sync 與 uv run 管理 Python 虛擬環境與相依套件。",
            ["python", "uv"],
            "# uv Workflow (Demo)\n\n與 poetry workflow 互斥，應配置於使用 uv 的 Python 專案層。\n",
        ),
    ]
    for folder, desc, tags, body in conflicts:
        specs.append((folder, _skill_md(folder, desc, "2026-11-10", tags, body)))

    # 3. Duplicate / Redundant group (16 skills across 4 clusters)
    duplicates = [
        ("demo-mega-pack-frontend", "前端大全集（含 Tailwind、A11y 無障礙與 SEO Meta 檢查規範）。", ["frontend", "pack"], "前端合集包，內含 Tailwind、A11y 與 SEO Meta 檢查。"),
        ("demo-tailwind-helper", "協助整理 Tailwind utility classes 排序與響應式樣式。", ["frontend", "css"], "提供 Tailwind class 編排建議，功能與 mega-pack 重疊。"),
        ("demo-a11y-checker", "檢查 HTML 語意標籤、ARIA 屬性與鍵盤可及性（A11y）。", ["frontend", "a11y"], "提供 Accessibility / A11y 檢查項目，功能與 mega-pack 重疊。"),
        ("demo-seo-meta-helper", "檢查頁面 SEO meta title、description 與 Open Graph 設定。", ["frontend", "seo"], "提供 SEO Meta 標籤檢查，功能與 mega-pack 重疊。"),
        ("demo-social-post-v1", "產出社群平台貼文草稿（social post v1 舊版模板）。", ["social", "copy"], "產出通用 social post 草稿，與 v2 重複。"),
        ("demo-social-post-v2", "產出社群平台貼文草稿（social post v2 改版模板）。", ["social", "copy"], "產出新版 social post 草稿，與 v1 功能高度重複。"),
        ("demo-ig-caption-writer", "撰寫 Instagram 貼文說明（ig caption）與主題標籤建議。", ["social", "instagram"], "產出 Instagram ig caption 與互動結尾。"),
        ("demo-thread-hook-generator", "生成社群貼文開場金句（thread hook）與轉發引導。", ["social", "copy"], "產出貼文 thread hook 與 social post 開頭句。"),
        ("demo-sql-formatter", "格式化 SQL 查詢語句並統一關鍵字大小寫。", ["database", "sql"], "整理 SQL 查詢縮排與欄位排版。"),
        ("demo-sql-query-helper", "協助撰寫與檢查 SQL 查詢語句（SELECT/JOIN/GROUP BY）。", ["database", "sql"], "撰寫與檢查一般 SQL 查詢語法。"),
        ("demo-postgres-tuning", "檢查 Postgres 索引設計與 SQL 執行計畫慢查詢。", ["database", "postgres"], "針對 Postgres SQL 查詢進行索引調校建議。"),
        ("demo-db-schema-helper", "設計關聯式 db schema 與外鍵命名規範。", ["database", "schema"], "協助規劃 SQL db schema 與資料表結構。"),
        ("demo-var-renamer", "建議更清楚的變數與函式命名（rename variable）。", ["refactor", "naming"], "執行 rename variable 命名改善檢查。"),
        ("demo-clean-function", "重構過長函式為小步驟（clean function）。", ["refactor", "clean-code"], "執行 clean function 函式拆分重構。"),
        ("demo-dry-refactor", "找出重複程式碼片段並抽成共用函式（DRY refactor）。", ["refactor", "dry"], "執行 DRY refactor 消除重複程式段落。"),
        ("demo-extract-helper", "將複雜條件區塊抽出為語意明確的 helper（extract helper）。", ["refactor", "helper"], "執行 extract helper 抽出輔助函式。"),
    ]
    for folder, desc, tags, detail in duplicates:
        body = f"# {folder} (Demo)\n\n## 用途\n{detail}\n\n## 注意\n此為示範重複技能群組之一員，稽核時應整併或僅留一版。\n"
        specs.append((folder, _skill_md(folder, desc, "2026-10-15", tags, body)))

    # 4. Stale / Outdated / Broken group (14 skills)
    stale_items = [
        ("demo-legacy-webpack-4", "Webpack 4 專案打包設定與 loader 調整（舊版維護）。", "2024-02-10", True, "針對 webpack 4 時代的舊式設定指引，已停止維護。"),
        ("demo-pages-router-v12", "Next.js 12 Pages Router 頁面與 getServerSideProps 寫法。", "2024-03-15", False, "適用於 Next.js 12 Pages Router 舊架構之專案指南。"),
        ("demo-node16-migration", "從 Node 14 升級至 Node 16 的相容性檢查步驟。", "2024-01-20", True, "針對已結束支援週期（EOL）之 Node 16 升級筆記。"),
        ("demo-openai-v3-sdk", "使用 openai v3 SDK 呼叫舊版 Completion 端點。", "2024-04-01", True, "包含已淘汰的 openai v3 舊版套件寫法。"),
        ("demo-eslint-v8-eslintrc", "撰寫舊式 .eslintrc.json 設定檔與 ESLint v8 外掛。", "2024-05-12", False, "使用舊式 .eslintrc 與 ESLint v8 規範，未升級 Flat Config。"),
        ("demo-python38-typing", "針對 Python 3.8 環境使用 typing.List 與 typing.Optional。", "2024-02-28", False, "針對已 EOL 的 Python 3.8 型別註記慣例。"),
        ("demo-temp-hackathon-2025", "2025 黑客松兩天活動專用臨時腳本與簡報整理。", "2025-01-08", False, "標註為 temporary hackathon 的一次性活動殘留技能。"),
        ("demo-oneoff-csv-fix", "一次性清理 2025 年初某張臨時 CSV 報表欄位格式。", "2025-02-14", False, "one-off 一次性資料修補腳本技能，不應長駐全域。"),
        ("demo-old-prompt-template", "舊版提示詞結構模板，已被新版工作流取代。", "2024-06-01", True, "已標註 deprecated 的舊版提示詞模板。"),
        ("demo-broken-frontmatter", None, "2025-03-01", False, "此示範檔案刻意缺少 description 欄位，供稽核腳本檢測殘缺 frontmatter。"),
        ("demo-empty-body-stub", "尚未寫完的示範草稿技能。", "2025-04-01", False, "TBD"),
        ("demo-tailwind-v3-only", "Tailwind v3 tailwind.config.js 主題擴充與舊外掛寫法。", "2024-07-19", False, "僅涵蓋 Tailwind v3 配置之舊版備忘。"),
        ("demo-deprecated-cra-setup", "使用 create-react-app 建立新前端專案與 eject 流程。", "2024-01-05", True, "針對已淘汰之 create-react-app（CRA）建置腳本。"),
        ("demo-old-docker-compose-v1", "使用 docker-compose v1（含連字號指令與 version 2 語法）。", "2024-04-22", False, "使用舊式 docker-compose v1 指令格式之容器腳本。"),
    ]
    for folder, desc, upd, dep, detail in stale_items:
        name_val = folder
        body = f"# {folder} (Demo)\n\n{detail}\n" if detail != "TBD" else "TBD"
        specs.append((folder, _skill_md(name_val, desc, upd, ["legacy", "demo"], body, deprecated=dep)))

    # 5. Project-Only group (15 skills: 8 web frontend + 7 python backend)
    project_only = [
        ("demo-nextjs-app-router", "Next.js App Router Server Components 與 Route Handlers 慣例。", ["nextjs", "frontend"], "僅適用於採用 Next.js App Router 的 Web 前端專案，應移至專案層。"),
        ("demo-prisma-migrations", "Prisma Schema 設計與 prisma migrate dev 資料庫遷移檢查。", ["prisma", "database"], "僅適用於使用 Prisma ORM 的專案，放全域會干擾非 Prisma 倉庫。"),
        ("demo-stripe-webhook-dev", "Stripe Webhook 簽章驗證與本地 stripe listen 測試流程。", ["stripe", "payments"], "僅適用於串接 Stripe 金流的專案，應置於該專案目錄。"),
        ("demo-playwright-e2e", "Playwright 端對端測試撰寫規範與 Page Object 結構。", ["playwright", "testing"], "僅適用於以 Playwright 跑 E2E 的專案；放全域也易與其他瀏覽器工具混淆。"),
        ("demo-shadcn-ui-patterns", "shadcn/ui 元件客製化與 Radix primitives 組合慣例。", ["shadcn", "react"], "僅適用於使用 shadcn/ui 的前端專案。"),
        ("demo-i18n-next-intl", "Next.js 多語系翻譯鍵命名與 next-intl 訊息檔檢查。", ["i18n", "nextjs"], "僅適用於採用 next-intl 的特定 Web 專案。"),
        ("demo-zod-form-validation", "使用 Zod schema 進行表單驗證與錯誤訊息對應。", ["zod", "typescript"], "僅適用於使用 Zod 驗證表單的 TS 前端專案。"),
        ("demo-sentry-frontend", "Sentry 前端錯誤回報 Source Maps 與敏感欄位遮罩設定。", ["sentry", "observability"], "僅適用於串接 Sentry 的前端專案。"),
        ("demo-fastapi-endpoints", "FastAPI 路由設計、依賴注入與 OpenAPI 回應模型規範。", ["fastapi", "python"], "僅適用於 Python FastAPI 後端專案，不該出現在前端專案上下文。"),
        ("demo-pydantic-v2-models", "Pydantic v2 BaseModel 欄位驗證與 model_validator 慣例。", ["pydantic", "python"], "僅適用於 Python Pydantic v2 專案。"),
        ("demo-alembic-migrations", "Alembic 資料庫版本遷移檔審查與降版檢查。", ["alembic", "python"], "僅適用於使用 SQLAlchemy + Alembic 的 Python 服務。"),
        ("demo-pytest-fixtures", "Pytest fixture scope、conftest.py 組織與 parametrize 規範。", ["pytest", "python"], "僅適用於使用 pytest 的 Python 專案。"),
        ("demo-ruff-formatting", "Python Ruff lint 與 format 規則設定與例外說明。", ["ruff", "python"], "僅適用於採用 Ruff 的 Python 專案。"),
        ("demo-celery-workers", "Celery 非同步任務重試、冪等性與死信佇列檢查。", ["celery", "python"], "僅適用於使用 Celery worker 的後端專案。"),
        ("demo-pandas-etl", "Pandas 資料清理記憶體控管與欄位型別檢查規範。", ["pandas", "python"], "僅適用於 Python 資料處理 ETL 專案。"),
    ]
    for folder, desc, tags, detail in project_only:
        body = f"# {folder} (Demo)\n\n## 適用範圍\n{detail}\n\n## 建議位置\n專案層（`.agents/skills/` 或 `.claude/skills/`）。\n"
        specs.append((folder, _skill_md(folder, desc, "2026-11-18", tags, body)))

    assert len(specs) == 63, f"Expected 63 skills, got {len(specs)}"
    return specs


def build_cleanup_plan() -> dict:
    """Create the deterministic cleanup plan for the 63-skill demo."""
    return {
        "plan_name": "63-skills-demo-cleanup-plan",
        "note": "示範清理計畫（非真實用戶資料）",
        "keep_global": [
            "git-commit-conventions",
            "code-review-basics",
            "security-secret-scan",
            "markdown-doc-lint",
            "requirement-locker",
            "false-green-detector",
            "license-risk-checker",
            "skill-audit-configurator",
        ],
        "move_to_project": {
            "project-a-web-app": [
                "demo-chrome-devtools-mcp",
                "demo-vitest-runner",
                "demo-react-strict-spa",
                "demo-nextjs-app-router",
                "demo-prisma-migrations",
                "demo-stripe-webhook-dev",
                "demo-playwright-e2e",
                "demo-shadcn-ui-patterns",
                "demo-i18n-next-intl",
                "demo-zod-form-validation",
                "demo-sentry-frontend",
            ],
            "project-b-python-api": [
                "demo-uv-workflow",
                "demo-fastapi-endpoints",
                "demo-pydantic-v2-models",
                "demo-alembic-migrations",
                "demo-pytest-fixtures",
                "demo-ruff-formatting",
                "demo-celery-workers",
                "demo-pandas-etl",
            ],
        },
        "archive": [
            # Unpicked conflict alternatives + shadowing global deploy-helper
            "demo-agent-browser",
            "deploy-helper",
            "demo-deploy-railway",
            "demo-html-spelt-legacy",
            "demo-jest-runner",
            "demo-poetry-workflow",
            # 16 duplicate cluster members
            "demo-mega-pack-frontend",
            "demo-tailwind-helper",
            "demo-a11y-checker",
            "demo-seo-meta-helper",
            "demo-social-post-v1",
            "demo-social-post-v2",
            "demo-ig-caption-writer",
            "demo-thread-hook-generator",
            "demo-sql-formatter",
            "demo-sql-query-helper",
            "demo-postgres-tuning",
            "demo-db-schema-helper",
            "demo-var-renamer",
            "demo-clean-function",
            "demo-dry-refactor",
            "demo-extract-helper",
            # 14 stale / broken items
            "demo-legacy-webpack-4",
            "demo-pages-router-v12",
            "demo-node16-migration",
            "demo-openai-v3-sdk",
            "demo-eslint-v8-eslintrc",
            "demo-python38-typing",
            "demo-temp-hackathon-2025",
            "demo-oneoff-csv-fix",
            "demo-old-prompt-template",
            "demo-broken-frontmatter",
            "demo-empty-body-stub",
            "demo-tailwind-v3-only",
            "demo-deprecated-cra-setup",
            "demo-old-docker-compose-v1",
        ],
    }


def generate_workspace(demo_root: Path) -> None:
    """Materialize the 63-skill demo workspace on disk cleanly."""
    global_dir = demo_root / "global-skills"
    proj_a_skills = demo_root / "projects" / "project-a-web-app" / ".agents" / "skills"
    proj_b_skills = demo_root / "projects" / "project-b-python-api" / ".agents" / "skills"

    for d in (global_dir, demo_root / "projects"):
        if d.exists():
            shutil.rmtree(d)

    for folder, content in build_demo_specs():
        target = global_dir / folder / "SKILL.md"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

    proj_a_skills.mkdir(parents=True, exist_ok=True)
    proj_b_skills.mkdir(parents=True, exist_ok=True)

    # Deliberately place a shadowing `deploy-helper` inside project-b to demonstrate name shadowing detection
    shadow_md = _skill_md(
        "deploy-helper",
        "專案專屬 Docker / Fly.io 部署與健康檢查流程（與全域 deploy-helper 同名覆蓋示範）。",
        "2026-11-22",
        ["deploy", "docker"],
        "# Deploy Helper - Project B (Demo)\n\n本檔案故意與全域層 `deploy-helper` 同名，用於驗證稽核工具抓出 Name Shadowing。\n",
    )
    (proj_b_skills / "deploy-helper").mkdir(parents=True, exist_ok=True)
    (proj_b_skills / "deploy-helper" / "SKILL.md").write_text(shadow_md, encoding="utf-8")

    # Write cleanup-plan.json
    plan = build_cleanup_plan()
    total_accounted = (
        len(plan["keep_global"])
        + sum(len(v) for v in plan["move_to_project"].values())
        + len(plan["archive"])
    )
    assert total_accounted == 63, f"Cleanup plan covers {total_accounted} instead of 63"
    (demo_root / "cleanup-plan.json").write_text(
        json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )


if __name__ == "__main__":
    default_root = Path(__file__).resolve().parent.parent / "examples" / "63-skills-demo"
    generate_workspace(default_root)
    print(f"Generated 63 demo skills + 2 demo projects in: {default_root}")
