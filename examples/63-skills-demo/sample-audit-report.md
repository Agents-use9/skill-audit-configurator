# 全域 Skills 稽核報告

- 稽核基準日：`2026-11-30`（過時門檻：`180` 天）
- 全域 skills 總數：**63**
- 專案層 skills 總數：**1**

## 一、分類統計摘要

| 類別 / 處置建議 | 數量 | 說明 |
| :--- | :---: | :--- |
| 衝突標記（Conflict） | 12 | 與其他全域或專案 skill 搶工具、框架字眼污染或同名覆蓋 |
| 過時標記（Stale / Broken） | 14 | 超過維護期限、deprecated、舊版技術標記或 frontmatter 殘缺 |
| 重複標記（Duplicate） | 17 | 與合集包或同功能 skill 高度重疊 |
| 建議保留於全域（Keep Global） | 8 | 跨專案通用且無衝突/過時/重複異常 |
| 建議下放專案層（Move to Project） | 20 | 具明確語言或框架邊界，放專案層更安全 |
| 建議人工裁決衝突（Resolve Conflict） | 5 | 同名或目標平台衝突，需逐一拍板留誰 |
| 建議封存/去重（Archive / Dedupe） | 30 | 過時或重複冗餘，先備份再移入封存區 |

## 二、偵測到的衝突群組

- **瀏覽器自動化 / DevTools 工具競爭** (`browser-automation`)
  - 依據：參考 Syntax 1058（Scott 實例：同時裝 Chrome DevTools MCP 與 agent browser skill 致 agent 挑錯工具）
  - 涉及 skills：`demo-agent-browser, demo-chrome-devtools-mcp, demo-playwright-e2e`
- **JS/TS 測試框架規範競爭（示範規則）** (`js-test-runner`)
  - 依據：【示範規則】同語言生態之競爭測試框架同時放全域易混淆斷言與 mock 語法
  - 涉及 skills：`demo-jest-runner, demo-vitest-runner`
- **Python 套件管理工具規範競爭（示範規則）** (`python-pkg-manager`)
  - 依據：【示範規則】poetry 與 uv 等指令互斥之工具鏈規範應依專案隔離
  - 涉及 skills：`demo-poetry-workflow, demo-uv-workflow`
- **特定前端框架關鍵字殘留與競爭** (`frontend-framework-bias`)
  - 依據：參考 Syntax 1058（Scott 實例：全域 HTML skill 殘留特定框架字眼導致誤判程式碼庫）+ 示範框架競爭
  - 涉及 skills：`demo-deprecated-cra-setup, demo-html-spelt-legacy, demo-react-strict-spa`
- **部署目標平台規範競爭（示範規則）** (`deploy-target`)
  - 依據：【示範規則】不同 PaaS / 部署目標同時常駐全域會導致產生錯誤設定檔
  - 涉及 skills：`demo-deploy-railway, deploy-helper`

## 三、偵測到的重複群組

- `frontend-pack-overlap`：`demo-a11y-checker, demo-mega-pack-frontend, demo-seo-meta-helper, demo-tailwind-helper, demo-tailwind-v3-only`
- `social-copywriting`：`demo-ig-caption-writer, demo-social-post-v1, demo-social-post-v2, demo-thread-hook-generator`
- `sql-database-helper`：`demo-db-schema-helper, demo-postgres-tuning, demo-sql-formatter, demo-sql-query-helper`
- `micro-refactoring`：`demo-clean-function, demo-dry-refactor, demo-extract-helper, demo-var-renamer`

## 四、全域 Skills 逐項稽核清單

| # | Skill 資料夾 | 問題類別 | 建議處置 | 關鍵說明 |
| :---: | :--- | :--- | :--- | :--- |
| 1 | `code-review-basics` | `clean` | `keep-global` | 無異常，跨專案通用 |
| 2 | `demo-a11y-checker` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `frontend-pack-overlap`（同群組：demo-mega-pack-frontend, demo-seo-meta-helper, demo-tailwind-helper, demo-tailwind-v3-only） |
| 3 | `demo-agent-browser` | `conflict` | `resolve-conflict` | 瀏覽器自動化 / DevTools 工具競爭，同組還有：demo-chrome-devtools-mcp, demo-playwright-e2e |
| 4 | `demo-alembic-migrations` | `clean` | `move-to-project:python-backend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 5 | `demo-broken-frontmatter` | `stale` | `archive-stale` | 缺少必要 YAML frontmatter 欄位：description; 最後更新 2025-03-01（距基準日已 639 天 > 180 天） |
| 6 | `demo-celery-workers` | `clean` | `move-to-project:python-backend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 7 | `demo-chrome-devtools-mcp` | `conflict` | `resolve-conflict` | 瀏覽器自動化 / DevTools 工具競爭，同組還有：demo-agent-browser, demo-playwright-e2e |
| 8 | `demo-clean-function` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `micro-refactoring`（同群組：demo-dry-refactor, demo-extract-helper, demo-var-renamer） |
| 9 | `demo-db-schema-helper` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `sql-database-helper`（同群組：demo-postgres-tuning, demo-sql-formatter, demo-sql-query-helper） |
| 10 | `demo-deploy-railway` | `conflict` | `resolve-conflict` | 部署目標平台規範競爭（示範規則），同組還有：deploy-helper |
| 11 | `demo-deprecated-cra-setup` | `conflict, stale` | `archive-stale` | frontmatter 明確標註 deprecated: true; 最後更新 2024-01-05（距基準日已 1060 天 > 180 天）; 偵測到舊版／已過時或一次性標記關鍵字：create-react-app; 特定前端框架關鍵字殘留與競爭，同組還有：demo-html-spelt-legacy, demo-react-strict-spa |
| 12 | `demo-dry-refactor` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `micro-refactoring`（同群組：demo-clean-function, demo-extract-helper, demo-var-renamer） |
| 13 | `demo-empty-body-stub` | `stale` | `archive-stale` | SKILL.md 內文有效字元僅 35 字元（疑似未完成空殼）; 最後更新 2025-04-01（距基準日已 608 天 > 180 天） |
| 14 | `demo-eslint-v8-eslintrc` | `stale` | `archive-stale` | 最後更新 2024-05-12（距基準日已 932 天 > 180 天）; 偵測到舊版／已過時或一次性標記關鍵字：.eslintrc |
| 15 | `demo-extract-helper` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `micro-refactoring`（同群組：demo-clean-function, demo-dry-refactor, demo-var-renamer） |
| 16 | `demo-fastapi-endpoints` | `clean` | `move-to-project:python-backend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 17 | `demo-html-spelt-legacy` | `conflict` | `resolve-conflict` | 特定前端框架關鍵字殘留與競爭，同組還有：demo-deprecated-cra-setup, demo-react-strict-spa |
| 18 | `demo-i18n-next-intl` | `clean` | `move-to-project:web-frontend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 19 | `demo-ig-caption-writer` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `social-copywriting`（同群組：demo-social-post-v1, demo-social-post-v2, demo-thread-hook-generator） |
| 20 | `demo-jest-runner` | `conflict` | `move-to-project:web-frontend` | JS/TS 測試框架規範競爭（示範規則），同組還有：demo-vitest-runner |
| 21 | `demo-legacy-webpack-4` | `stale` | `archive-stale` | frontmatter 明確標註 deprecated: true; 最後更新 2024-02-10（距基準日已 1024 天 > 180 天）; 偵測到舊版／已過時或一次性標記關鍵字：webpack 4 |
| 22 | `demo-mega-pack-frontend` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `frontend-pack-overlap`（同群組：demo-a11y-checker, demo-seo-meta-helper, demo-tailwind-helper, demo-tailwind-v3-only） |
| 23 | `demo-nextjs-app-router` | `clean` | `move-to-project:web-frontend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 24 | `demo-node16-migration` | `stale` | `archive-stale` | frontmatter 明確標註 deprecated: true; 最後更新 2024-01-20（距基準日已 1045 天 > 180 天）; 偵測到舊版／已過時或一次性標記關鍵字：node 16 |
| 25 | `demo-old-docker-compose-v1` | `stale` | `archive-stale` | 最後更新 2024-04-22（距基準日已 952 天 > 180 天）; 偵測到舊版／已過時或一次性標記關鍵字：docker-compose v1 |
| 26 | `demo-old-prompt-template` | `stale` | `archive-stale` | frontmatter 明確標註 deprecated: true; 最後更新 2024-06-01（距基準日已 912 天 > 180 天） |
| 27 | `demo-oneoff-csv-fix` | `stale` | `archive-stale` | 最後更新 2025-02-14（距基準日已 654 天 > 180 天）; 偵測到舊版／已過時或一次性標記關鍵字：one-off |
| 28 | `demo-openai-v3-sdk` | `stale` | `archive-stale` | frontmatter 明確標註 deprecated: true; 最後更新 2024-04-01（距基準日已 973 天 > 180 天）; 偵測到舊版／已過時或一次性標記關鍵字：openai v3 |
| 29 | `demo-pages-router-v12` | `stale` | `archive-stale` | 最後更新 2024-03-15（距基準日已 990 天 > 180 天）; 偵測到舊版／已過時或一次性標記關鍵字：next.js 12 |
| 30 | `demo-pandas-etl` | `clean` | `move-to-project:python-backend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 31 | `demo-playwright-e2e` | `conflict` | `move-to-project:web-frontend` | 瀏覽器自動化 / DevTools 工具競爭，同組還有：demo-agent-browser, demo-chrome-devtools-mcp |
| 32 | `demo-poetry-workflow` | `conflict` | `move-to-project:python-backend` | Python 套件管理工具規範競爭（示範規則），同組還有：demo-uv-workflow |
| 33 | `demo-postgres-tuning` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `sql-database-helper`（同群組：demo-db-schema-helper, demo-sql-formatter, demo-sql-query-helper） |
| 34 | `demo-prisma-migrations` | `clean` | `move-to-project:web-frontend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 35 | `demo-pydantic-v2-models` | `clean` | `move-to-project:python-backend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 36 | `demo-pytest-fixtures` | `clean` | `move-to-project:python-backend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 37 | `demo-python38-typing` | `stale` | `archive-stale` | 最後更新 2024-02-28（距基準日已 1006 天 > 180 天）; 偵測到舊版／已過時或一次性標記關鍵字：python 3.8 |
| 38 | `demo-react-strict-spa` | `conflict` | `move-to-project:web-frontend` | 特定前端框架關鍵字殘留與競爭，同組還有：demo-deprecated-cra-setup, demo-html-spelt-legacy |
| 39 | `demo-ruff-formatting` | `clean` | `move-to-project:python-backend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 40 | `demo-sentry-frontend` | `clean` | `move-to-project:web-frontend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 41 | `demo-seo-meta-helper` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `frontend-pack-overlap`（同群組：demo-a11y-checker, demo-mega-pack-frontend, demo-tailwind-helper, demo-tailwind-v3-only） |
| 42 | `demo-shadcn-ui-patterns` | `clean` | `move-to-project:web-frontend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 43 | `demo-social-post-v1` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `social-copywriting`（同群組：demo-ig-caption-writer, demo-social-post-v2, demo-thread-hook-generator） |
| 44 | `demo-social-post-v2` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `social-copywriting`（同群組：demo-ig-caption-writer, demo-social-post-v1, demo-thread-hook-generator） |
| 45 | `demo-sql-formatter` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `sql-database-helper`（同群組：demo-db-schema-helper, demo-postgres-tuning, demo-sql-query-helper） |
| 46 | `demo-sql-query-helper` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `sql-database-helper`（同群組：demo-db-schema-helper, demo-postgres-tuning, demo-sql-formatter） |
| 47 | `demo-stripe-webhook-dev` | `clean` | `move-to-project:web-frontend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 48 | `demo-tailwind-helper` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `frontend-pack-overlap`（同群組：demo-a11y-checker, demo-mega-pack-frontend, demo-seo-meta-helper, demo-tailwind-v3-only） |
| 49 | `demo-tailwind-v3-only` | `duplicate, stale` | `archive-stale` | 最後更新 2024-07-19（距基準日已 864 天 > 180 天）; 偵測到舊版／已過時或一次性標記關鍵字：tailwind v3; 功能高度重疊群組 `frontend-pack-overlap`（同群組：demo-a11y-checker, demo-mega-pack-frontend, demo-seo-meta-helper, demo-tailwind-helper） |
| 50 | `demo-temp-hackathon-2025` | `stale` | `archive-stale` | 最後更新 2025-01-08（距基準日已 691 天 > 180 天）; 偵測到舊版／已過時或一次性標記關鍵字：temporary hackathon |
| 51 | `demo-thread-hook-generator` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `social-copywriting`（同群組：demo-ig-caption-writer, demo-social-post-v1, demo-social-post-v2） |
| 52 | `demo-uv-workflow` | `conflict` | `move-to-project:python-backend` | Python 套件管理工具規範競爭（示範規則），同組還有：demo-poetry-workflow |
| 53 | `demo-var-renamer` | `duplicate` | `dedupe-or-archive` | 功能高度重疊群組 `micro-refactoring`（同群組：demo-clean-function, demo-dry-refactor, demo-extract-helper） |
| 54 | `demo-vitest-runner` | `conflict` | `move-to-project:web-frontend` | JS/TS 測試框架規範競爭（示範規則），同組還有：demo-jest-runner |
| 55 | `demo-zod-form-validation` | `clean` | `move-to-project:web-frontend` | 無衝突/過時/重複異常，但具單一技術棧邊界，建議下放專案層 |
| 56 | `deploy-helper` | `conflict` | `resolve-conflict` | 同名 skill `deploy-helper` 同時存在於多個位置（global, project-b-python-api），專案層會覆蓋全域層; 部署目標平台規範競爭（示範規則），同組還有：demo-deploy-railway |
| 57 | `false-green-detector` | `clean` | `keep-global` | 無異常，跨專案通用 |
| 58 | `git-commit-conventions` | `clean` | `keep-global` | 無異常，跨專案通用 |
| 59 | `license-risk-checker` | `clean` | `keep-global` | 無異常，跨專案通用 |
| 60 | `markdown-doc-lint` | `clean` | `keep-global` | 無異常，跨專案通用 |
| 61 | `requirement-locker` | `clean` | `keep-global` | 無異常，跨專案通用 |
| 62 | `security-secret-scan` | `clean` | `keep-global` | 無異常，跨專案通用 |
| 63 | `skill-audit-configurator` | `clean` | `keep-global` | 無異常，跨專案通用 |
