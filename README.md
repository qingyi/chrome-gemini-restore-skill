# Chrome Gemini Restore Skill

## 中文

`chrome-gemini-restore` 是一个 Codex skill，用于恢复 macOS 版 Google Chrome 中升级后消失的 Gemini / Glic 入口。

它把一次手动修复流程封装成可复用的 skill 和脚本：在 Chrome 完全退出后，备份并更新 Chrome 的 `Local State` 文件，将 Gemini 相关的地区、资格和 `glic` 实验开关恢复到可用状态；随后检查新版 Chrome 独立的“在浏览器顶部显示 Gemini”偏好设置。

### 适用场景

- Chrome 升级后右上角或侧边栏的 Gemini 入口消失。
- `chrome://flags/#glic` 中能看到相关开关，但 Gemini 入口不可用。
- 需要复现 “修改 `variations_country`、`variations_permanent_consistency_country`、`is_glic_eligible`” 的本地恢复方法。

### 安全边界

- 只读取和修改 `~/Library/Application Support/Google/Chrome/Local State`。
- 不读取 Cookie、密码、历史记录、书签、缓存或账号令牌。
- Chrome 运行时脚本会拒绝写入，避免配置被覆盖。
- 每次写入前会生成时间戳备份文件。
- 这不是 Google 官方功能解锁方式；账号、地区、年龄、语言、Workspace 策略或服务端灰度仍可能限制 Gemini。

### 安装

```bash
git clone https://github.com/qingyi/chrome-gemini-restore-skill.git
mkdir -p ~/.codex/skills
cp -R chrome-gemini-restore-skill/chrome-gemini-restore ~/.codex/skills/
```

### 直接运行脚本

先完全退出 Chrome，然后运行：

```bash
cd chrome-gemini-restore-skill/chrome-gemini-restore
python3 scripts/restore_chrome_gemini.py --status
python3 scripts/restore_chrome_gemini.py
```

如果 macOS 提示无权限，请到：

`System Settings > Privacy & Security > Full Disk Access`

给 Terminal 或 Codex 打开完全磁盘访问权限，然后重试。

恢复后重新打开 Chrome，访问 `chrome://flags/#glic`，确认主 `Glic` 选项为 `Enabled`。如果页面提示 `Relaunch`，点击重启 Chrome。然后打开 `chrome://settings/ai/gemini`，确认“在浏览器顶部显示 Gemini”已开启。Chrome 升级后可能只重置这个显示开关，即使 `Glic` 实验项仍处于启用状态。

## English

`chrome-gemini-restore` is a Codex skill for restoring the missing Gemini / Glic entry point in Google Chrome on macOS after a Chrome upgrade or local eligibility reset.

It packages the manual workaround into a reusable skill and script: after Chrome is fully quit, it backs up Chrome's `Local State` file and updates the Gemini-related country, eligibility, and `glic` experiment flags. It then checks Chrome's separate **Show Gemini at the top of your browser** preference.

### When to use

- The Gemini toolbar or side-panel entry disappeared after a Chrome upgrade.
- `chrome://flags/#glic` exists, but the Gemini entry point is not available.
- You need to reproduce the local workaround involving `variations_country`, `variations_permanent_consistency_country`, and `is_glic_eligible`.

### Safety boundaries

- Reads and modifies only `~/Library/Application Support/Google/Chrome/Local State`.
- Does not read cookies, passwords, browsing history, bookmarks, cache, or account tokens.
- Refuses to write while Chrome is running.
- Creates a timestamped backup before every write.
- This is not an official Google unlock method; account, region, age, language, Workspace policy, or server-side rollout gating can still block Gemini.

### Install

```bash
git clone https://github.com/qingyi/chrome-gemini-restore-skill.git
mkdir -p ~/.codex/skills
cp -R chrome-gemini-restore-skill/chrome-gemini-restore ~/.codex/skills/
```

### Run the script directly

Quit Chrome completely, then run:

```bash
cd chrome-gemini-restore-skill/chrome-gemini-restore
python3 scripts/restore_chrome_gemini.py --status
python3 scripts/restore_chrome_gemini.py
```

If macOS denies access, open:

`System Settings > Privacy & Security > Full Disk Access`

Enable Full Disk Access for Terminal or Codex, then retry.

After the script completes, reopen Chrome and visit `chrome://flags/#glic`. Confirm the main `Glic` option is `Enabled`; if Chrome shows a `Relaunch` button, relaunch Chrome. Then open `chrome://settings/ai/gemini` and make sure **Show Gemini at the top of your browser** is enabled. A Chrome upgrade can reset only this visibility preference while leaving the `Glic` experiment enabled.
