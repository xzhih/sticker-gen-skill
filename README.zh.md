![创建贴纸包海报](assets/sticker-pack-skill-poster-zh.png)

# 创建贴纸包

[English](README.md) | **简体中文**

根据需求、参考图或已有的色键背景源图制作栅格贴纸包。处理器执行色键抠图（chroma key）、规格归一化和 Alpha 通道检查，每张贴纸单独交付透明 RGBA PNG。

## 可以创建什么

- 手绘角色与物件贴纸包
- 以彩色底形作为轮廓的干净 UI 图标贴纸
- 带准确短文案的原创口号贴纸
- 吉祥物和参考图衍生的贴纸系列
- 留白一致的透明正方形 PNG 素材
- 包含名称、尺寸、风格信息和校验值的 manifest
- 棋盘格总览图与结构化 QA 报告

skill 会分别选择 **模板** 和 **finish**。模板定义视觉家族，内置模板为 `orbit-task-crew`、`pop-slogan-decals`、`colorful-hand-drawn`、`monochrome-doodle`、`retro-print`、`soft-crayon` 和 `soft-ui-glyphs`；`reference-derived` 使用用户提供的参考图。finish 只定义表面处理：`clean-flat`（默认）、`marker-grain`、`ink-doodle`、`retro-screen-print` 和 `soft-crayon`。

## 安装

```bash
npx skills@latest add xzhih/sticker-gen-skill --skill creating-sticker-packs
```

## 快速开始

告诉助手贴纸主题、风格和输出位置。工具不识别 `$creating-sticker-packs` 时，可以让它直接读 [SKILL.md](skills/creating-sticker-packs/SKILL.md)，保留配套脚本和参考资料。

```text
使用 $creating-sticker-packs 的 colorful-hand-drawn 模板和 clean-flat finish，创建六个效率工具吉祥物，分别交付为 512×512 透明 PNG。

使用 $creating-sticker-packs 把这些参考图扩展成一套风格一致的贴纸，保留线条粗细、配色和白边处理。

使用 $creating-sticker-packs 的 monochrome-doodle 模板和 ink-doodle finish，为演示文稿制作一组贴纸：灵感、调研、草稿、评审、发布和庆祝。

使用 $creating-sticker-packs 的 orbit-task-crew 模板和 clean-flat finish，制作三个多彩内容工作角色，以及六个天体与工作物件贴纸。

使用 $creating-sticker-packs 的 pop-slogan-decals 模板和 retro-screen-print finish，制作六张原创行动口号贴纸：MAKE WAVES、STAY CURIOUS、GO CREATE、KEEP MOMENTUM、BRIGHT IDEA 和 PLAY MORE。

使用 $creating-sticker-packs 的 soft-ui-glyphs 模板和 clean-flat finish，制作六张产品操作图标贴纸：专注模式、快速笔记、上传、链接、搜索和调节。使用有分量的圆角单线图形、充足舒展的内部留白和克制的哑光彩色底形；彩色底形直接作为贴纸轮廓，不要外部刀模边或阴影。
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

每张通过检查的贴纸都是带透明角、留白一致的正方形 RGBA PNG。manifest 与 QA 报告会分别记录 `template` 和 `finish`，同时保留兼容字段 `style`。只要主体数量、裁切、请求数据或源图检查不通过，处理器就不会生成最终 manifest。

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
| <img src="assets/templates-gallery/pop-slogan-decals__MakeWaves.png" width="96" alt="pop-slogan-decals 模板预览"> | `pop-slogan-decals` | `clean-flat` | `retro-screen-print` | 原创行动口号、活动图形、编辑装饰、包装贴纸和高能量社交内容 |
| <img src="assets/templates-gallery/colorful-hand-drawn__PandaPlanner.png" width="96" alt="colorful-hand-drawn 模板预览"> | `colorful-hand-drawn` | `clean-flat` | `marker-grain` | 友好吉祥物、效率角色、富有表现力的道具和轻松的社交贴纸 |
| <img src="assets/templates-gallery/monochrome-doodle__CoffeeCup.png" width="96" alt="monochrome-doodle 模板预览"> | `monochrome-doodle` | `clean-flat` | `ink-doodle` | 编辑批注、演示文稿、笔记和简洁的低色工具贴纸 |
| <img src="assets/templates-gallery/retro-print__CassettePlayer.png" width="96" alt="retro-print 模板预览"> | `retro-print` | `clean-flat` | `retro-screen-print` | 音乐、本地文化、美食、创客项目、纪念品和强烈海报感的系列 |
| <img src="assets/templates-gallery/soft-crayon__Cloud.png" width="96" alt="soft-crayon 模板预览"> | `soft-crayon` | `clean-flat` | `soft-crayon` | 儿童、疗愈、手帐、睡前和温暖俏皮的贴纸系列 |
| <img src="assets/templates-gallery/soft-ui-glyphs__UploadReady.png" width="96" alt="soft-ui-glyphs 模板预览"> | `soft-ui-glyphs` | `clean-flat` | 不建议添加纹理 | 产品引导、设置、快捷操作、开发者工具、文档和功能说明 |

部分模板预览图刻意展示其可选纹理 finish，不代表新建贴纸包的默认渲染方式。

### 同一贴纸的 Finish 对照

下面固定同一个 `colorful-hand-drawn` 星星角色、配色和构图，只改变 finish。由左到右可以直接比较平滑纯色、彩铅手绘、墨线排线、复古油墨刻印和纸面蜡笔。

| `clean-flat`（默认） | `marker-grain` | `ink-doodle` | `retro-screen-print` | `soft-crayon` |
| --- | --- | --- | --- | --- |
| <img src="assets/finish-comparison/clean-flat.png" width="132" alt="clean-flat：平滑纯色星星贴纸"> | <img src="assets/finish-comparison/marker-grain.png" width="132" alt="marker-grain：带明显彩铅笔触的星星贴纸"> | <img src="assets/finish-comparison/ink-doodle.png" width="132" alt="ink-doodle：带受控墨线排线的星星贴纸"> | <img src="assets/finish-comparison/retro-screen-print.png" width="132" alt="retro-screen-print：带复古油墨刻印的星星贴纸"> | <img src="assets/finish-comparison/soft-crayon.png" width="132" alt="soft-crayon：带纸面蜡笔纹理的星星贴纸"> |
| 平滑不透明色块，无可见材质纹理 | 分层彩铅笔触、手填密度变化与不规则线压 | 稀疏排线与少量手绘墨迹 | 边缘点描、旧式油墨颗粒、暖白纸边与轻微套色感 | 断续蜡笔笔触、纸张齿纹留白与深灰蜡质轮廓 |

## 运行要求

新图可用当前环境的图片生成工具。已有符合要求的色键背景源图可直接[处理](skills/creating-sticker-packs/references/workflow-contract.md#deterministic-processing)。处理器需要 Python 3.10 及以上版本、Pillow 和 NumPy。请使用独立的运行目录，处理器会重建其中的 `work/` 和 `final/`。

## 测试

在仓库根目录运行：

```bash
python3 -m unittest discover -s tests/creating-sticker-packs -p 'test_*.py' -v
```

## 仓库结构

- `skills/creating-sticker-packs/` — 可安装的 skill
- `skills/creating-sticker-packs/scripts/` — 确定性的抠图与打包处理器
- `skills/creating-sticker-packs/references/` — 风格预设和工作流约定
- `tests/creating-sticker-packs/` — 处理器单元测试
- `assets/` — 中英文海报、模板预览和通过验证的示例贴纸包
- `assets/templates-gallery/` — 七种内置预设的 README 预览图
- `assets/examples/` — 每个示例贴纸包的最终 PNG、manifest、QA 报告和总览图
