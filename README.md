# 全域 Skills 稽核／按專案配置器（Skill Audit Configurator）v1.0

> **把失控膨脹的幾十個全域 Skills 收斂回來：先稽核、再按專案分層配置，最後先備份再安全清理。**  
> 一個免費開源（MIT）的 AI Coding Agent 治理 Skill 與 0 依賴 Python 3 稽核工具，適用於 Antigravity、OpenAI Codex CLI、Claude Code 與 Cursor 等工作流。

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Status: Free & Open Source](https://img.shields.io/badge/Status-Free%20%26%20Open%20Source-green.svg)](#)
[![Python: 3.12 Tested](https://img.shields.io/badge/Python-0%20Dependencies%20Tested-blue.svg)](#)

---

## 這是什麼？（What It Is）

隨著 AI Agent 生態擴張，開發者常在全域目錄（如 `~/.claude/skills/`、`~/.codex/skills/`、`~/.gemini/config/`）越裝越多 skill。裝了數十個之後，常見現象包括：同性質工具互相打架、agent 隨機挑錯工具、某個全域 skill 的殘留字眼害 agent 誤判不相干的程式碼庫。

本專案提供一套完整可實跑的稽核與配置系統：
1. **三類稽核檢查清單**：掃描已裝 skills，標出 **衝突（Conflict）**、**過時（Stale）**、**重複（Duplicate）**。
2. **按專案配置模板**：空白模板＋填好示範＋各家 CLI 全域／專案層路徑版本對照表，決定每個 skill 放全域還是專案層。
3. **依據透明的衝突對照表**：嚴格區分「有外部/官方依據」與 `【示範】` 案例，不編造事故。
4. **先備份再驗證的清理 SOP**：強制 `.tar.gz` 備份＋四項清理後驗證＋單一復原演練。
5. **63 個 Skill 示範實跑套件**：`0` 外部依賴 Python 3 腳本（`scripts/audit_skills.py`）＋真實可跑的 63 個合成假 skill 夾具（`examples/63-skills-demo/`）。

---

## 與相鄰工具的定位區別

| 工具代號 | 負責階段與核心問題 | 與本專案差異 |
| :--- | :--- | :--- |
| **`#2` Skill 安裝健康檢查包** | 管「**裝好了沒**」——安裝當下驗一次檔案與路徑是否正確。 | 本專案（`#41`）管的是「**裝太多、互相打架、哪個留給哪個專案**」的日常配置管理。 |
| **`#27` 多 repo 設定同步包** | 管「**跨多個 repo 同步同一套設定**」。 | 本專案管的是「**全域裝太多、按專案進行取捨與瘦身**」。 |

---

## 給誰用？（Target Audience）

- 在 Claude Code / Codex / Cursor / Antigravity 全域裝了十幾個甚至數十個 skill、開始覺得 agent 常挑錯工具的開發者。
- 同時維護多個不同技術棧專案（例如一個 Next.js 前端＋一個 Python FastAPI 後端），不想讓前端規範污染後端專案的工程師。
- 剛下載多包開源或社群 skill，需要一張表決定「哪些留全域、哪些下放單一專案」的使用者。

---

## 痛點來源（已核實）

本專案聚焦解決的痛點來自公開節目實況紀錄：
- **來源**：Syntax FM 第 1058 集〈Can we still be proud of what we build〉（`2026-11-25`，逐字稿已核實）
- **來源連結**：https://syntax.fm/show/1058/can-we-still-be-proud-of-what-we-build
- **已核實內容**：
  - Wes Bos 原句：`"I have 63 skills. Oh my goodness. Too many skills."`
  - Scott 分享全域 skill 殘留 `"10 mentions of spelt"` 導致 agent 誤判程式碼庫（亦提及全域同時放置 Chrome DevTools MCP skill 與 agent browser skill 造成 agent 困惑）。
  - 聽眾 Plum Duffer 的提問源自 10-29 那集已提過的全域 skills 之痛，兩集連續出現。

> [!NOTE]
> 本專案痛點敘述嚴格以以上已核實原文為準，不編造 Syntax 1058 未提及的數字、案例或引言。

---

## 誠實邊界（Honest Boundaries）

1. **CLI 規則與版本變動**：skill 格式與各家 CLI 的全域／專案層路徑會隨改版更新；本專案僅依查核日（`2026-11-30`）已確認的範圍與版本標註（例如本機實測 `codex-cli 0.164.0-alpha.9`、本機內建 Antigravity `agy-customizations` 規範），未本機實測或未涵蓋的 CLI 皆清楚註記，不假裝全包。
2. **主觀判斷與非零失誤保證**：「哪個 skill 該留哪一層」帶有專案主觀判斷；本專案是**稽核框架＋配置建議**，不保證套用後 agent 在所有情況下 100% 不會挑錯工具。
3. **示範案例標註**：63 個 skill 清理範例與無外部出處的衝突組合均為**示範性質（合成假資料）**，非真實用戶設定。

---

## 倉庫目錄結構

```text
skill-audit-configurator/
├── LICENSE                         # MIT 開源授權條款
├── README.md                       # 專案介紹、痛點來源、使用方式與誠實邊界
├── SKILL.md                        # Agent 可直接載入之 Skill 主檔
├── 稽核檢查清單與衝突對照表.md        # 三類檢查清單、衝突對照表（依據 vs 示範）、清理 SOP
├── 按專案配置模板.md                 # 空白模板、填好示範、各家 CLI 路徑版本對照表
├── 範例-63個Skill清理實測.md         # 63 個示範 skill 清理實跑說明與實測輸出
├── scripts/
│   ├── audit_skills.py             # 0 依賴 Python 3 掃描／備份／套用／驗證／復原工具
│   └── generate_demo_63.py         # 可重現產生 63 個示範假 skill 夾具的腳本
├── examples/
│   └── 63-skills-demo/             # 63 個示範假 skill + 2 個示範專案 + E2E 實跑測試
│       ├── README.md
│       ├── cleanup-plan.json
│       ├── sample-audit-report.md
│       ├── test_audit_e2e.py
│       ├── global-skills/          # 63 個合成假 SKILL.md
│       └── projects/
└── skills/
    └── skill-audit-configurator/
        └── SKILL.md                # 遵循 Agent Skills 規範放置位
```

---

## 怎麼用？（Quick Start）

### 方式 1：作為 AI Agent Skill 載入
將倉庫內的 `skills/skill-audit-configurator/` 複製到你使用的工具目錄（請依實際工具選擇對應路徑）：
```bash
# 例如 Codex CLI
cp -r skills/skill-audit-configurator ~/.codex/skills/

# 或 Claude Code
cp -r skills/skill-audit-configurator ~/.claude/skills/

# 或放進單一專案的 .agents/skills/
mkdir -p .agents/skills && cp -r skills/skill-audit-configurator .agents/skills/
```
也可直接將根目錄的 `SKILL.md` 貼入任何支援 Custom Instructions 的 LLM 工具中。

### 方式 2：直接執行 0 依賴 Python 3 稽核工具（含 63 個 Skill 示範實跑）

```bash
# 1. 掃描示範的 63 個全域 skills 與 2 個專案，產出稽核報告
python3 scripts/audit_skills.py scan \
  --global-dir examples/63-skills-demo/global-skills \
  --project project-a-web-app=examples/63-skills-demo/projects/project-a-web-app/.agents/skills \
  --project project-b-python-api=examples/63-skills-demo/projects/project-b-python-api/.agents/skills

# 2. 執行端到端實跑測試（於系統暫存目錄驗證：備份 → 遷移/封存 → 清理後驗證 → 單一復原）
python3 examples/63-skills-demo/test_audit_e2e.py
```

---

## 授權條款（License）

本專案採用 [MIT License](LICENSE) 開源授權，完全免費、開源。
