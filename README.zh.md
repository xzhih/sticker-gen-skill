![创建贴纸包海报](assets/sticker-pack-skill-poster-zh.png)

# 创建贴纸包

[English](README.md) | **简体中文**

一个用于创建一致性栅格贴纸包的 Codex skill。它将图像生成与确定性的色键抠图、规格统一、打包和质量检查结合起来，最终交付独立的透明 PNG 文件，而不是一张不透明拼图。

## 可以创建什么

- 手绘角色与物件贴纸包
- 吉祥物和参考图衍生的贴纸系列
- 留白一致的透明正方形 PNG 素材
- 包含名称、尺寸、风格信息和校验值的 manifest
- 棋盘格总览图与结构化 QA 报告

skill 会分别选择 **模板** 和 **finish**。模板定义视觉家族，内置模板为 `orbit-task-crew`、`colorful-hand-drawn`、`monochrome-doodle`、`retro-print` 和 `soft-crayon`；`reference-derived` 使用用户提供的参考图。finish 只定义表面处理：`clean-flat`（默认）、`marker-grain`、`ink-doodle`、`retro-screen-print` 和 `soft-crayon`。

## 本地安装

在 GitHub 仓库地址确定之前，可将 skill 复制到 Codex 的 skills 目录：

```bash
mkdir -p "${CODEX_HOME:-$HOME/.codex}/skills/creating-sticker-packs"
cp -R skills/creating-sticker-packs/. "${CODEX_HOME:-$HOME/.codex}/skills/creating-sticker-packs/"
```

仓库发布后，这里会补上最终的 `npx skills` 安装命令。

## 快速开始

向 Codex 提供贴纸主题、风格和输出位置：

```text
使用 $creating-sticker-packs 的 colorful-hand-drawn 模板和 clean-flat finish，创建六个效率工具吉祥物，分别交付为 512×512 透明 PNG。

使用 $creating-sticker-packs 把这些参考图扩展成一套风格一致的贴纸，保留线条粗细、配色和白边处理。

使用 $creating-sticker-packs 的 monochrome-doodle 模板和 ink-doodle finish，为演示文稿制作一组贴纸：灵感、调研、草稿、评审、发布和庆祝。

使用 $creating-sticker-packs 的 orbit-task-crew 模板和 clean-flat finish，制作三个多彩内容工作角色，以及六个天体与工作物件贴纸。
```

## 输入

可以提供以下任意信息：

- 贴纸名称或主题列表
- 角色、物件或混合贴纸包方向
- 模板、finish 或参考图片
- 配色、画布尺寸和输出位置
- 数量，以及必须保留或避免的特征

只有当缺失信息会明显改变视觉方向或交付格式时，技能才会追问。

## 输出

一次完成的运行会保留：

```text
run/
├── sticker_request.json
├── final/
│   ├── <sticker>.png
│   └── manifest.json
└── qa/
    ├── contact-sheet.png
    └── qa-report.json
```

每张通过检查的贴纸都是带透明角、留白一致的正方形 RGBA PNG。只要主体数量、裁切、请求数据或源图检查不通过，处理器就不会生成最终 manifest。

## 验证优先的工作流

工作流先建立一个规范视觉锚点，再在固定色键背景上生成分组源图，最后只由内置处理器执行一次权威清理。处理器会：

- 抑制色键边缘溢色；
- 根据真实空白间隔拆分主体；
- 保持宽高比并统一留白；
- 拦截裁切和数量不匹配的分组；
- 在 manifest 中写入 SHA-256 校验值；
- 生成棋盘格总览图和机器可读的 QA 报告。

多张源图组成一个贴纸包时，后续分组会持续参考规范视觉锚点。失败的分组可以单独重新生成，已经通过的分组会被保留。

## 模板与 Finish

模板定义线条、配色角色、轮廓、脸部和道具语言、白边与构图；finish 是独立的可选表面处理。`clean-flat` 为默认值：平滑不透明色块，不带可见颗粒、排线、半色调、蜡笔纹理、纸张纹理或 3D 光照。

| 预览 | 模板 | 默认 finish | 可选纹理 finish | 适合场景 |
| --- | --- | --- | --- | --- |
| <img src="assets/templates-gallery/orbit-task-crew__TopicScout.png" width="96" alt="orbit-task-crew 模板预览"> | `orbit-task-crew` | `clean-flat` | `marker-grain`、`ink-doodle`、`retro-screen-print` 或 `soft-crayon` | 产品引导、任务角色、工作流空状态、趣味欢迎页面，以及角色与物件配套的视觉系统 |
| <img src="assets/templates-gallery/colorful-hand-drawn__PandaPlanner.png" width="96" alt="colorful-hand-drawn 模板预览"> | `colorful-hand-drawn` | `clean-flat` | `marker-grain` | 友好吉祥物、效率角色、富有表现力的道具和轻松的社交贴纸 |
| <img src="assets/templates-gallery/monochrome-doodle__CoffeeCup.png" width="96" alt="monochrome-doodle 模板预览"> | `monochrome-doodle` | `clean-flat` | `ink-doodle` | 编辑批注、演示文稿、笔记和简洁的低色工具贴纸 |
| <img src="assets/templates-gallery/retro-print__CassettePlayer.png" width="96" alt="retro-print 模板预览"> | `retro-print` | `clean-flat` | `retro-screen-print` | 音乐、本地文化、美食、创客项目、纪念品和强烈海报感的系列 |
| <img src="assets/templates-gallery/soft-crayon__Cloud.png" width="96" alt="soft-crayon 模板预览"> | `soft-crayon` | `clean-flat` | `soft-crayon` | 儿童、疗愈、手帐、睡前和温暖俏皮的贴纸系列 |

后四行预览图刻意展示各自的可选纹理 finish，不代表新建贴纸包的默认渲染方式。

## 运行要求

视觉生成依赖 Codex 的 `$imagegen` skill。动态 Codex 宠物和精灵图集应改用 `$hatch-pet`。

内置处理器需要 Python 3，并依赖：

- Pillow
- NumPy

在 Codex 工作流中，skill 会通过 `load_workspace_dependencies` 获取内置 Python 运行环境。

## 测试

在仓库根目录运行：

```bash
python3 -m unittest discover -s tests/creating-sticker-packs -p 'test_*.py' -v
```

## 仓库结构

- `skills/creating-sticker-packs/` — 可安装的 Codex skill
- `skills/creating-sticker-packs/scripts/` — 确定性的抠图与打包处理器
- `skills/creating-sticker-packs/references/` — 风格预设和工作流约定
- `tests/creating-sticker-packs/` — 处理器单元测试
- `assets/` — 中英文海报、模板预览和通过验证的示例贴纸包
- `assets/templates-gallery/` — 五种内置预设的 README 预览图
- `assets/examples/` — 每个示例贴纸包的最终 PNG、manifest、QA 报告和总览图
