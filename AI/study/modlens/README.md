# ModLens 安装与配置 —— ✅ 已完成

## 最终状态（2026-08-31 确认完成）

ModLens 已作为 **dsh 原生插件**安装并配置好视觉引擎，达到官方 INSTALL.md 的健康标准。

### ✅ dsh 插件（在你自己终端完成）
- `@liustack/modlens@3.25.3` 已加入 `~/.dsh/profiles/web/package.json`（dependencies + bundles）
- `node_modules/@liustack/modlens/dist/main.js` 已就位（dsh bundle）
- 注册后会暴露 `modlens_read_image` 工具 + `(modlens vision)` 模型条目

### ✅ 引擎持久化（在你自己终端完成）
- `~/.modlens/config.json` 存在，权限 600
- `gemini-api.apiKey` → 已写入（`apiKey: file (1 key)`，与用户提供一致）
- `provider` → `gemini-api`（默认引擎）

### ✅ 体检（doctor）最终输出关键行
```
Providers
  [ok] gemini-api: apiKey: file (1 key)
Selected provider
  gemini-api
  reason: provider set in the config file
Config file
  [ok] exists, mode 600
```

---

## 最后一步：重启 dsh

**退出当前 `dsh web` 再重新启动**，然后：
1. 模型选择器里会出现带 `(modlens vision)` 后缀的条目
2. 选择该条目即可在纯文本模型下读图（图片变为文件路径触发）
3. 也可在 **Settings → Plugins → Plugin configuration** 卡片里查看/改引擎

## 常用命令（在你的终端）
```bash
npx -y @liustack/modlens doctor                       # 体检
npx -y @liustack/modlens -i <image> "描述"            # 读图
npx -y @liustack/modlens -p gemini-api -i <image>     # 指定引擎
```

## 项目内交付
- `modlens/modlens.sh`：便捷启动（自动 .env 加载 key + 本地缓存绕 npm 权限）
- `modlens/skill/`：官方 skills/modlens 副本
- `read_image.py`：DeepSeek/Gemini 直接读图脚本（早期工作）
- `.env`（gitignore）+ `.gitignore`

## 参考
- https://github.com/liustack/modlens/blob/main/INSTALL.md
