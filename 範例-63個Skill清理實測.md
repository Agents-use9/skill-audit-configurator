# 63 個 Skill 清理實測範例（示範性質）

> [!NOTE]
> **示範資料聲明**：本範例使用 `examples/63-skills-demo/` 內的 **63 個合成假 `SKILL.md` 檔案**與 2 個示範專案，**完全不是真實用戶資料**。之所以選擇「63 個」的規模，是致敬 Syntax 第 1058 集（2026-11-25）Wes Bos 提到的 `"I have 63 skills. Oh my goodness. Too many skills."` 實況規模，用以在隔離暫存目錄實際跑通整套稽核、備份、清理、驗收與復原 SOP。

---

## 一、測試環境與夾具設計（63 個全域 + 1 個專案層）

由 `scripts/generate_demo_63.py` 在 `examples/63-skills-demo/` 產生以下結構：

| 群組類別 | 數量 | 模擬目的 | 代表假 Skill 名稱 |
| :--- | :---: | :--- | :--- |
| **1. 核心通用（應留全域）** | 8 | 跨專案通用工作流 | `git-commit-conventions`、`requirement-locker`、`false-green-detector`、`license-risk-checker` 等 |
| **2. 衝突（Conflict）** | 10 | 互搶工具、技術棧字眼殘留、同名覆蓋 | `demo-chrome-devtools-mcp` vs `demo-agent-browser`、`demo-html-spelt-legacy`（含 `"10 mentions of spelt"` 示範）、`deploy-helper`（與 `project-b` 同名）、`demo-vitest-runner` vs `demo-jest-runner`、`demo-poetry-workflow` vs `demo-uv-workflow` |
| **3. 重複（Duplicate）** | 16 | 合集包與單體重疊、多版冗餘 | `demo-mega-pack-frontend` + `demo-tailwind-helper`/`demo-a11y-checker`/`demo-seo-meta-helper`、`demo-social-post-v1`/`v2` 等 4 群組 |
| **4. 過時 / 殘缺（Stale）** | 14 | 過期、deprecated、EOL 技術、缺少欄位 | `demo-legacy-webpack-4`、`demo-broken-frontmatter`（缺 `description`）、`demo-empty-body-stub`（`TBD`）、`demo-temp-hackathon-2025` 等 |
| **5. 專案專屬（Project-Only）** | 15 | 僅屬單一專案技術棧，不該常駐全域 | `demo-nextjs-app-router`、`demo-prisma-migrations`、`demo-fastapi-endpoints`、`demo-pytest-fixtures` 等 |
| **合計（全域）** | **63** | — | — |
| **預設專案層干擾項** | 1 | 驗證 Name Shadowing 偵測 | `projects/project-b-python-api/.agents/skills/deploy-helper/` |

---

## 二、步驟 1：清理前掃描（實際跑通結果）

### 執行指令
```bash
python3 -B scripts/audit_skills.py scan \
  --global-dir examples/63-skills-demo/global-skills \
  --project project-a-web-app=examples/63-skills-demo/projects/project-a-web-app/.agents/skills \
  --project project-b-python-api=examples/63-skills-demo/projects/project-b-python-api/.agents/skills
```

### 實際輸出摘要（`summary` 與完整報表見 `examples/63-skills-demo/sample-audit-report.md`）
- 稽核基準日：`2026-11-30`（過時門檻：`180` 天）
- 全域 skills 總數：**63**；專案層 skills 總數：**1**
- **分類標記結果**：
  - 衝突標記（Conflict）：**12**（包含 10 個衝突群組成員＋`demo-playwright-e2e` 亦命中瀏覽器自動化群組＋`demo-deprecated-cra-setup` 亦命中前端框架偏見群組，以及 `deploy-helper` 跨層同名覆蓋）
  - 過時標記（Stale / Broken）：**14**（精確抓出全部 14 個過時/殘缺項，包含 `demo-broken-frontmatter` 缺少 `description` 與 `demo-empty-body-stub` 正文過短）
  - 重複標記（Duplicate）：**17**（16 個重複群組成員＋`demo-tailwind-v3-only` 同時符合過時與前端 tailwind 重疊）
- **初步自動處置建議分佈**：
  - `keep-global`：**8**
  - `move-to-project:*`：**20**
  - `archive-stale` / `dedupe-or-archive`：**30**
  - `resolve-conflict`：**5**
  - （合計：`8 + 20 + 30 + 5 = 63`）

---

## 三、步驟 2：備份 → 套用清理計畫 → 清理後驗證 → 復原演練（實際跑通結果）

### 執行指令
```bash
python3 -B examples/63-skills-demo/test_audit_e2e.py
```

`test_audit_e2e.py` 會將 `examples/63-skills-demo/` 複製到系統暫存目錄執行完整 SOP（不改動倉庫內的原始夾具）：

1. **清理前強制備份（`create_backup`）**：
   - 打包 `global-skills`（63 檔）＋ `project-b`（1 檔）為 `skills-backup-<timestamp>.tar.gz` 與對應 `manifest.json`。
   - 實測驗證壓縮檔可讀且內含檔案數：`verified_file_count = 64`。
2. **依 `cleanup-plan.json` 執行遷移與封存（`apply_cleanup_plan`）**：
   - `kept_global_count`: **8**
   - `moved_to_project_count`: **19**（11 個進 `project-a-web-app/.agents/skills/`，8 個進 `project-b-python-api/.agents/skills/`）
   - `quarantined_count`: **36**（移入隔離封存區，未直接 `rm -rf`）
3. **清理後四項驗證（`verify_workspace`）**：
   ```json
   {
     "global_remaining": 8,
     "project_remaining": 20,
     "broken_symlinks": [],
     "invalid_frontmatter": [],
     "name_shadowing": {},
     "ok": true
   }
   ```
   - `project_remaining = 20` 為 `project-a`（11 個）＋ `project-b`（原本的 `deploy-helper` 1 個＋遷入 8 個＝9 個）。
   - 全域 `deploy-helper` 移入封存區後，`name_shadowing` 降為 `{}`（零衝突）。
4. **單一復原演練（`restore_from_backup`）**：
   - 從 `.tar.gz` 備份成功救回 `demo-agent-browser`，全域數量從 8 變回 9，驗證備份可單一復原。

### `unittest` 實測終端機輸出
```text
test_01_scan_detects_63_skills_and_all_three_categories (__main__.TestSixtyThreeSkillsAuditSOP) ... ok
test_02_backup_apply_verify_and_rollback (__main__.TestSixtyThreeSkillsAuditSOP) ... ok

----------------------------------------------------------------------
Ran 2 tests in 約 0.1s

OK
```
