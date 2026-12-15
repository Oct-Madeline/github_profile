<div align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:0e0c15,48:2e1065,100:8b5cf6&height=200&section=header&text=Obsidian%20GitHub%20Profile%20Template&fontSize=34&fontColor=f3e8ff&fontAlignY=38&desc=Obsidian%20Purple%20%C2%B7%20Animated%20Pixel%20Pet%20%C2%B7%203D%20Contribution%20Graph&descAlignY=62&descSize=15&animation=fadeIn" width="100%" alt="Header" />
</div>

<div align="center">
  <img src="https://img.shields.io/badge/Theme-Obsidian_Purple-7c3aed?style=for-the-badge&labelColor=13111c" alt="Theme" />
  <img src="https://img.shields.io/badge/Pet-Animated_SVG-a855f7?style=for-the-badge&labelColor=13111c" alt="Pet" />
  <img src="https://img.shields.io/badge/Actions-Zero_Config-8b5cf6?style=for-the-badge&labelColor=13111c" alt="Actions" />
  <img src="https://img.shields.io/badge/License-MIT-6d28d9?style=for-the-badge&labelColor=13111c" alt="License" />
</div>

<br/>

一套 **Obsidian 黑曜石紫** 风格的 GitHub 个人主页开箱即用模板，内置**像素星芒电子宠物养成卡片（极其猫）**与 **3D 立体动态贡献图**，全部通过 GitHub Actions 全自动更新。

> 实景演示：[github.com/Oct-Madeline](https://github.com/Oct-Madeline)

---

## ✨ 实时效果预览 / Live Preview

### 1. 像素星芒电子宠物卡片（`assets/gemini-pet.svg`）
> 纯原生 CSS 动画 SVG（永不裂图）：呼吸、眨眼、摇尾巴、肉垫敲击、悬浮星芒 + **每 5 秒自动轮播 6 句台词** + **每 4 小时自动洗牌与同步等级/EXP/心情**。

<div align="center">
  <img src="./assets/gemini-pet.svg" alt="极其猫 电子宠物预览" width="90%" />
</div>

### 2. Obsidian 黑曜石紫 3D 立体动态贡献图（示例预览）
> 实际使用模板部署到你的主页后，将由 `.github/workflows/profile-3d-contrib.yml` 每日自动拉取你的真实贡献数据生成，带 3D 生长动画、五维贡献雷达图与多语言占比环。

<div align="center">
  <img src="./assets/demo-3d-contrib-obsidian-purple.svg" alt="Obsidian Purple 3D Contribution Graph Demo" width="94%" />
</div>

---

## 📁 模板结构 / Structure

```text
github_profile/
├── README.md                                  # 模板说明文档（本页）
├── templates/
│   └── PROFILE_README.md                      # 个人主页 README 模板（含占位符）
├── pet.config.json                            # 宠物配置文件（改名字、配色、32 句台词）
├── scripts/
│   └── generate_pet.py                        # 零依赖 Python 宠物 SVG 生成器
├── assets/
│   ├── gemini-pet.svg                         # 自动生成的电子宠物 SVG
│   └── demo-3d-contrib-obsidian-purple.svg    # 模板首页展示用 3D 贡献图饱满示例
├── profile-3d-contrib/
│   └── profile-obsidian-purple-animate.svg    # 自动生成的 3D 贡献图
└── .github/
    ├── profile-3d-contrib-settings.json       # 3D 贡献图黑曜石紫配色配置
    └── workflows/
        ├── gemini-pet.yml                     # 每 4 小时自动洗牌台词 & 更新宠物
        └── profile-3d-contrib.yml             # 每日自动更新 3D 立体贡献图
```

---

## 🚀 3 步快速复用 / Quick Start

### Step 1 · 使用本模板创建同名仓库
1. 点击本仓库右上角的 **`Use this template` → `Create a new repository`**。
2. **Repository name** 填写为你自己的 **GitHub 用户名**（例如 `your-name`），Visibility 设为 **Public**。

### Step 2 · 替换主页 README 与宠物配置
1. 将 `templates/PROFILE_README.md` 的内容覆盖到仓库根目录的 `README.md`，把其中的 `YOUR_USERNAME` 和 `YOUR_NAME` 替换为你的 GitHub 用户名与昵称。
2. 编辑根目录的 **`pet.config.json`**（无需修改 Python 代码）：
   - `pet_name` / `os_title` / `companion_subtitle`：自定义宠物名称与称号
   - `owner_nickname`：自定义宠物对你的称呼
   - `theme`：修改黑曜石紫或其他任意配色色板
   - `moods.*.dialogues`：自由增删 4 种心情下的二次元/个性轮播台词

### Step 3 · 开启 GitHub Actions 写入权限
1. 打开你的仓库 **Settings → Actions → General → Workflow permissions**，确认勾选 **Read and write permissions**。
2. 打开 **Actions** 标签页，手动运行一次 `Generate Gemini Pet` 和 `GitHub Profile 3D Contrib`（之后均会自动定时运行）。
3. 刷新 `https://github.com/<你的用户名>` 即可看到完整主页！

---

## 🎨 自定义 3D 贡献图配色
编辑 `.github/profile-3d-contrib-settings.json` 中的 `backgroundColor`、`radarColor` 与 `contribColors` 即可切换为任意色系（例如赛博青、极简黑白、樱花粉等）。

---

## 📄 License
[MIT](./LICENSE) — 欢迎自由 Fork、定制与分享！
