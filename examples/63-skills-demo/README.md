# 63 個 Skill 示範清理案例（0 依賴可實跑）

> **示範聲明**：本目錄內的所有 skill 檔案皆為**示範性質的合成假資料（Synthetic Demo Fixtures）**，非真實用戶電腦上的設定；名稱數量（63 個）致敬 Syntax 1058（2026-11-25）Wes Bos 提到的 `"I have 63 skills."` 規模，用來實際驗證整套稽核、備份、分類配置與清理後驗收流程。

## 目錄內容

- `global-skills/`：模擬清理前的全域 skills 目錄（共 63 個資料夾，各含 `SKILL.md`）
- `projects/project-a-web-app/.agents/skills/`：示範 Web 前端專案（清理前為空）
- `projects/project-b-python-api/.agents/skills/`：示範 Python API 專案（內含 1 個故意與全域撞名的 `deploy-helper` 以示範 Name Shadowing 偵測）
- `cleanup-plan.json`：對應 63 個 skill 的示範處置計畫（留全域 8 個、下放專案層 19 個、移入封存區 36 個）
- `test_audit_e2e.py`：端到端實跑測試（自動複製到暫存目錄執行掃描 → 備份 → 清理 → 驗收 → 單一復原，不污染原始夾具）

## 本機實跑指令

在專案根目錄執行：

```bash
# 1. 掃描 63 個假 skill 並印出 Markdown 稽核報告
python3 scripts/audit_skills.py scan \
  --global-dir examples/63-skills-demo/global-skills \
  --project project-a-web-app=examples/63-skills-demo/projects/project-a-web-app/.agents/skills \
  --project project-b-python-api=examples/63-skills-demo/projects/project-b-python-api/.agents/skills

# 2. 執行端到端測試（會在暫存目錄跑完備份、清理、驗收與單一復原）
python3 examples/63-skills-demo/test_audit_e2e.py
```
