---
name: skill-audit-configurator
description: 全域 Skills 稽核／按專案配置器（Skill Audit Configurator v1.0）：針對全域安裝過多（例如數十個以上）導致 AI Agent 隨機挑錯工具、Context 殘留字眼誤判程式碼庫、或專案層與全域層互相覆蓋打架的問題，提供「衝突／過時／重複」三類稽核檢查清單、按專案配置模板、依據透明的衝突對照表、先備份再驗證的清理 SOP，以及 0 依賴 Python 3 稽核工具與 63 個示範 Skill 實跑案例。
---

# 全域 Skills 稽核／按專案配置器（Skill Audit Configurator）v1.0

本 Skill 協助使用 AI Coding Agent（Antigravity、OpenAI Codex CLI、Claude Code、Cursor 等）的開發者與創作者，定期盤點已安裝的全域與專案層 Skills，清理冗餘與過時項目，並把不該常駐全域的技能下放回對應專案層。

---

## 跟相鄰品的區別（定位邊界）

在開始使用前，請先區分本工具與相鄰工具的分工：
- **與 `#2 Skill 安裝健康檢查包` 的區別**：`#2` 管的是「**裝好了沒**」——在安裝當下驗一次檔案與路徑是否就緒；本品（`#41`）管的是「**裝太多、互相打架、哪個留給哪個專案**」——解決每天開工都在痛的配置膨脹與誤觸發管理。
- **與 `#27 多 repo 設定同步包` 的區別**：`#27` 管的是「**跨多個 repo 同步同一套設定**」；本品管的是「**全域裝太多、按專案進行取捨與精簡**」。

---

## 誠實邊界與免責聲明（Honest Boundaries）

> [!IMPORTANT]
> 1. **格式與 CLI 路徑版本變動風險**：各家 AI CLI／IDE 的全域與專案層目錄規則會隨改版變動。本 Skill 附帶之配置表皆標註查核日期（`2026-11-30`）與已知版本／適用範圍；未涵蓋或本機未實測的工具已明確註記，**不假裝全包所有 CLI**。
> 2. **主觀判斷與非零失誤保證**：「哪個 skill 該留全域、哪個該放專案層」本質上帶有專案與工作流主觀判斷。本 Skill 提供的是**稽核框架、判別標準與建議**，**不保證**套用後 AI Agent 在任何情況下 100% 不再挑錯工具（實際效果亦取決於各 skill 的 `description` 品質與提示詞寫法）。
> 3. **零瞎編原則**：痛點實例嚴格僅引用已核實來源；未經外部統計驗證的衝突組合與 63 個清理案例皆明確標註為 `【示範】`。

---

## 一、什麼是全域 Skill 失控？（Global Skill Bloat）

當開發者長期從社群或工具包安裝越來越多 Skills 到全域目錄（例如 `~/.claude/skills/`、`~/.codex/skills/`、`~/.gemini/config/`）時，往往會引發三種每日開工痛點：

1. **數量膨脹與選擇困難**：裝了幾十個 skill 卻分不清哪些還在用、哪些早已重複或過時。
2. **工具互相打架、Agent 隨機挑錯**：多個同性質工具同時存在全域上下文，agent 每次開新對話可能輪流挑錯工具。
3. **全域殘留字眼污染無關專案**：某個全域 skill 內含特定框架或技術棧殘留敘述，導致 agent 在完全不相干的專案誤判程式碼庫。

### 已核實外部痛點來源（Syntax 1058，2026-11-25）
- **出處**：Syntax FM 第 1058 集（`https://syntax.fm/show/1058/can-we-still-be-proud-of-what-we-build`，2026-11-25 逐字稿已核實）
- **已核實事實與引言**：
  - Wes Bos 原句：`"I have 63 skills. Oh my goodness. Too many skills."`
  - Scott 全域 skill 殘留 `"10 mentions of spelt"` 導致 agent 誤判程式碼庫（亦提及在全域同時放置 Chrome DevTools MCP skill 與 agent browser skill 造成 agent 困惑）。
  - 聽眾 Plum Duffer 的提問源自 10-29 那集已提過的全域 skills 之痛，問題在兩集節目中連續出現。

---

## 二、稽核檢查清單（衝突／過時／重複）

執行盤點時，將掃描到的所有 `SKILL.md` 依序歸類並標出以下三類問題（完整可勾選版本見 [稽核檢查清單與衝突對照表.md](./稽核檢查清單與衝突對照表.md)）：

```mermaid
flowchart TD
    A["掃描全域與各專案 SKILL.md"] --> B{"1. 是否過時 / 殘缺？<br>（deprecated、>180天未維護、EOL技術、缺name/description）"}
    B -- 是 --> C["標記 Stale：備份後移入封存區"]
    B -- 否 --> D{"2. 是否重複 / 冗餘？<br>（合集包與單體重疊、v1/v2並存）"}
    D -- 是 --> E["標記 Duplicate：去重留優或整併"]
    D -- 否 --> F{"3. 是否衝突 / 污染？<br>（同動詞競品、特定框架偏見、跨層同名覆蓋）"}
    F -- 是 --> G["標記 Conflict：對照取捨或下放單一專案層"]
    F -- 否 --> H{"4. 是否跨所有專案通用？"}
    H -- 否 --> I["Move to Project：移至對應專案 .agents/skills/ 等"]
    H -- 是 --> J["Keep Global：列入全域白名單（建議 5-10 個）"]
```

### 1. 衝突（Conflict）判別方法
- **同功能競爭**：檢查所有全域 skill 的 `description`，若同一個任務動詞（例如「瀏覽器檢查」「跑單元測試」「部署」）會同時命中 2 個以上 skill，標記為競爭衝突。
- **特定技術棧污染**：全域 skill 內文或描述出現特定框架／ORM／雲端服務名稱，應視作跨專案污染風險。
- **同名覆蓋（Name Shadowing）**：全域層與專案層存在相同 YAML `name` 或相同資料夾名時，專案層會覆蓋全域層，造成行為與預期不符。

### 2. 過時（Stale）判別方法
- **維護與廢棄標記**：檢查 frontmatter 的 `deprecated: true`、更新日期是否超過門檻（預設建議 `180` 天），或綁定已結束支援週期（EOL）之技術版本／一次性活動腳本。
- **結構殘缺**：缺少 YAML frontmatter 必要欄位 `name` 或 `description`，或正文無實質指令（空殼草稿）。

### 3. 重複（Duplicate）判別方法
- **合集包 vs 單體並存**：全功能打包 skill 與其中已涵蓋的單體 skill 同時放全域。
- **同義／多版本並存**：如 `*-v1`、`*-v2` 或功能描述高度重疊的多個微技能。

> **自動化輔助**：可使用零依賴腳本執行初篩：
> `python3 scripts/audit_skills.py scan --global-dir <全域路徑> --project <專案名>=<專案路徑>`

---

## 三、按專案配置模板（放全域 vs 放專案層）

**核心原則**：全域只保留「跨任何技術棧都成立」的通用工程規範（建議控制在 5–10 個以內）；特定語言、框架、測試器、部署目標一律下放專案層。

### 空白配置模板（完整版與各家 CLI 路徑版本表見 [按專案配置模板.md](./按專案配置模板.md)）

```markdown
| 專案名稱 | 技術棧摘要 | 保留於全域（Global） | 放專案層（Project） | 明確排除項目 |
| :--- | :--- | :--- | :--- | :--- |
| `<project-a>` | `<stack>` | `<通用 skill 1, 2>` | `<專案專屬 skill 1, 2>` | `<衝突/他專案 skill>` |
```

### 填好的示範（節錄自 63 個 Skill 示範案例）

| 專案名稱 | 技術棧摘要 | 保留於全域（Global，共 8 個） | 放專案層（Project） | 明確排除項目 |
| :--- | :--- | :--- | :--- | :--- |
| `project-a-web-app` | Next.js App Router + Prisma + Vitest + Stripe | `git-commit-conventions`、`code-review-basics`、`security-secret-scan`、`markdown-doc-lint`、`requirement-locker`、`false-green-detector`、`license-risk-checker`、`skill-audit-configurator` | `demo-chrome-devtools-mcp`、`demo-vitest-runner`、`demo-react-strict-spa`、`demo-nextjs-app-router` 等共 **11 個** | `demo-agent-browser`、`demo-jest-runner`、`demo-html-spelt-legacy`、所有 Python skills |
| `project-b-python-api` | Python 3.12 + FastAPI + Pydantic v2 + uv + Docker | 同上（共用 8 個通用白名單） | `deploy-helper`（專案版）、`demo-uv-workflow`、`demo-fastapi-endpoints`、`demo-pytest-fixtures` 等共 **9 個** | `demo-poetry-workflow`、全域版 `deploy-helper`、所有前端 skills |

---

## 四、衝突對照表（依據來源 vs 示範組合）

> 只列舉「有明確來源依據」或明確標註為 `【示範】` 的組合，絕不將示範編造成真實事故。

| 組合 | 依據屬性 | 衝突原因 | 建議取捨 |
| :--- | :--- | :--- | :--- |
| **Chrome DevTools MCP ＋ agent browser skill** | **Syntax 1058（2026-11-25，Scott 實例）** | 兩者同屬瀏覽器操控／除錯，同放全域讓 agent 困惑並隨機選用。 | 移出全域；僅在需要的前端專案層擇一掛載。 |
| **全域 HTML/通用 skill 殘留特定技術字眼**（如 `"10 mentions of spelt"`） | **Syntax 1058（2026-11-25，Scott 實例）** | 特定字眼常駐全域導致 agent 誤判其他專案程式碼庫。 | 移除殘留字眼或下放至實際採用該技術的專案層。 |
| **全域層與專案層存在同名 Skill** | **Antigravity `agy-customizations`（2026-11-30 查核）** | 專案層優先序蓋過全域層，修改全域看似無效。 | 刪除全域同名複本或替專案版加上明確後綴改名。 |
| **【示範】Vitest vs Jest / Poetry vs uv / Vercel vs Railway / 合集包 vs 單體** | **【示範】**（非真實外部事故統計） | 互斥工具鏈或重複敘述同時被觸發，造成語法混用與 token 浪費。 | 工具鏈專屬 skill 全數下放各專案層；合集與單體擇一去重。 |

---

## 五、清理 SOP（先備份 → 隔離封存 → 清理後驗證 → 復原演練）

1. **Step 1：先備份再動手（禁止直接 `rm -rf`）**
   ```bash
   python3 scripts/audit_skills.py backup --global-dir <全域路徑> --backup-dir ~/.skill-audit-backups
   ```
   確認產出 `.tar.gz` 與 `*-manifest.json`，並核對 `verified_file_count` 與原檔案數完全一致。
2. **Step 2：遷移與隔離封存（Quarantine）**
   - 將專案專屬 skill 搬入該專案的 `.agents/skills/`（或 `.claude/skills/`）。
   - 將過時、重複與落選衝突項搬到帶日期的隔離封存目錄（觀察 3–7 天確認無誤再刪除），或用 `audit_skills.py apply` 一次執行「備份→遷移→封存」。
3. **Step 3：清理後四項具體檢查（驗什麼、怎麼驗）**
   - **數量與斷鏈檢查**：執行 `audit_skills.py verify`，確認 `global_remaining` 符合白名單數、且 `broken_symlinks == []`。
   - **YAML 與重名檢查**：確認 `invalid_frontmatter == []` 且 `name_shadowing == {}`。
   - **殘留關鍵字複檢**：在全域目錄搜尋原本造成誤判的技術關鍵字，確認已清零。
   - **新對話抽測**：在各目標專案開新對話確認能正常觸發專案層 skill，且不再誤觸他專案技能。
4. **Step 4：復原演練（Rollback Check）**
   - 測試 `audit_skills.py restore --archive <備份檔> --skill <名稱> --global-dir <全域路徑>` 確認可單一救回誤封存的 skill。

---

## 六、63 個 Skill 清理實測範例（示範案例，可本機實跑）

> **示範聲明**：`examples/63-skills-demo/` 內含 **63 個合成假 `SKILL.md` 檔案**與 2 個示範專案，屬於示範性質（非真實用戶資料），已在本機實際跑通。

- **實跑結果摘要**（完整步驟與終端機輸出見 [範例-63個Skill清理實測.md](./範例-63個Skill清理實測.md)）：
  - **清理前**：掃描出 `63` 個全域 skill ＋ `1` 個專案層同名覆蓋（`deploy-helper`），標出衝突 `12` 項、過時 `14` 項、重複 `17` 項。
  - **執行 `test_audit_e2e.py`**：強制備份 `64` 檔 → 保留全域 `8` 個 → 下放 `19` 個至 2 個示範專案 → 封存 `36` 個 → 清理後驗證 `ok: true`（0 斷鏈、0 殘缺 frontmatter、0 重名覆蓋）→ 單一復原測試通過（`Ran 2 tests in 約 0.1s - OK`）。

---

## 七、常用指令（Slash Commands / CLI）

- `/skill-audit-scan`：盤點全域與專案 skills，分類標記衝突、過時、重複與可下放項目。
- `/skill-audit-plan`：套用按專案配置模板，產出全域白名單與各專案配置矩陣。
- `/skill-audit-clean`：依清理 SOP 執行「強制備份 → 遷移封存 → 清理後四項驗證」。
