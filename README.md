# KeyShot Studio 2026 Headless Batch Render Workflow (for Antigravity)

> **工业设计 AI 流水线 · 第 4 步（渲染下游）** — 配合 [**白模工坊 `QifUI/baimo-workshop`**](https://github.com/QifUI/baimo-workshop) 食用：
> `产品实拍图 → baimo-workshop（5 视图白模 + 1:1 毫米 CAD 底图）→ Rhino / Blender 建模 → 本仓库（KeyShot 2026 无头批量渲染）`
>
> **Industrial Design AI Pipeline · Step 4**: Headless MCP & JSON-manifest batch rendering workflow for **KeyShot Studio 2026** + **Antigravity**, designed as the downstream rendering stage for [`QifUI/baimo-workshop`](https://github.com/QifUI/baimo-workshop).

面向 **KeyShot Studio 2026** + **Antigravity（反重力）** 的后台无头批量出图工作流套件，支持两种互补方式：

1. **Antigravity MCP 智能体模式**：接入 [`truman-t3/keyshot-mcp`](https://github.com/truman-t3/keyshot-mcp) + 内置 `.agent/skills/keyshot-batch-render/SKILL.md`，用自然语言检查场景、预览审图、批量出图。
2. **JSON 清单离线批渲染模式**：通过 `scripts/run_batch.ps1` 直接调用本机 `keyshot_headless.exe` 执行多 `.bip` 场景、多相机无人值守出图。

## 1. 前置准备（官方 KeyShot Studio 2026）

本仓库不包含商业软件安装包。请从官方渠道下载并安装正版 KeyShot Studio 2026，同时安装 Node.js 20+：

- **KeyShot Studio 官网（中文）**：https://www.keyshot.com/zh/keyshot-studio/
- **KeyShot Studio 14 天官方免费试用**：https://trial.keyshot.com/
- **KeyShot Studio 2026 官方安装文档**：https://manuals.keyshot.com/kss2026/en-us/manual/install.html
- **Node.js 20+**：https://nodejs.org/

安装完成后，在仓库根目录运行环境体检脚本确认本机 `keyshot_headless.exe` 路径：

```powershell
.\scripts\check_env.ps1
```

## 2. 接入 Antigravity（反重力）

1. 用 Antigravity 打开本仓库目录（仓库内已包含 `.agent/skills/keyshot-batch-render/SKILL.md`，Antigravity 会自动识别该工作流 Skill）。
2. 打开 Antigravity 的 MCP 配置文件，将 `antigravity/mcp_config.example.json` 中的配置合并进去，并把 `KEYSHOT_HEADLESS_EXE` 替换成第 1 步体检输出的实际路径：

```json
{
  "mcpServers": {
    "keyshot": {
      "command": "npx",
      "args": ["-y", "keyshot-mcp@1.0.1"],
      "env": {
        "KEYSHOT_HEADLESS_EXE": "C:/Program Files/KeyShot Studio/bin/keyshot_headless.exe"
      }
    }
  }
}
```

3. 重启或重载 Antigravity MCP，在对话框里直接说：
   > “检查 KeyShot 状态，读取 `D:\Projects\demo.bip` 的所有相机，先出 32 采样预览图让我确认构图，确认后按 standard 档位批量出图。”

## 3. 离线 JSON 清单批渲染（不经过 MCP 也能直接跑）

当有大量 `.bip` 场景需要夜间挂机批量渲染时：

1. 复制任务模板：
   ```powershell
   Copy-Item .\configs\render_jobs.example.json .\configs\render_jobs.json
   ```
2. 编辑 `configs/render_jobs.json`，填入你的 `.bip` 场景路径、需要渲染的相机名（填 `["ALL"]` 表示渲染该场景内全部已保存相机）以及画质档位（`preview` / `standard` / `final`）。
3. 启动无头批量渲染：
   ```powershell
   .\scripts\run_batch.ps1 -Config .\configs\render_jobs.json
   ```
4. 出图完成后，所有图片与渲染耗时汇总 `batch_render_report.json` 会自动写入 `outputs/` 目录。

## 4. 目录结构

```text
keyshot-2026-render-workflow/
├── .agent/skills/keyshot-batch-render/SKILL.md  # Antigravity 工作流 Skill
├── antigravity/mcp_config.example.json          # Antigravity MCP 配置模板
├── configs/render_jobs.example.json             # 批量渲染任务清单模板
├── scripts/
│   ├── batch_render_headless.py                 # KeyShot 2026 无头批渲染脚本（基于 lux API）
│   ├── run_batch.ps1                            # Windows PowerShell 一键启动器
│   └── check_env.ps1                            # Node.js 与 KeyShot 2026 路径体检脚本
├── LICENSE
└── README.md
```

## 致谢与参考

- MCP 执行层基于开源项目 [truman-t3/keyshot-mcp](https://github.com/truman-t3/keyshot-mcp)（MIT）
- KeyShot Studio 2026 `lux` 无头 API 校验参考 [donaldtuttle/Unofficial_KeyShot_Python](https://github.com/donaldtuttle/Unofficial_KeyShot_Python)
