# Formicand Fonts

为桌面界面、对话阅读、代码和终端制作的横排字体。当前是 **0.1.3 本地试字版**。字体工程与 Formicand 应用独立构建。

**用 Oh My Zsh 或 Powerlevel10k 时，选 Formicand Mono NF。** 它带有 Nerd Fonts v3 图标、Powerline 分隔符和编程连字。编辑器只需要连字时可选 Mono Code。原版 Mono 保留逐字符显示，三款可以并存。

打开试字页的「终端」，切换字体、字重和「编程连字」，也可以粘贴代码。比如 `a => b` 中的 `=>` 可以连成双线箭头，仍占两格，复制出的字符不变。

[语言优先级与验收标准](docs/PRIORITIES.md) · [试字与安装](docs/INSTALL.md) · [来源与许可](docs/SOURCES.md) · [设计与实现](docs/DESIGN.md) · [验证记录](docs/VALIDATION.md)

## 开始试字

首次克隆后，请先[从源文件构建](#从源文件构建)，生成下文用到的 `dist/` 目录。

- **本机预览**　打开 `dist/index.html`。它按需读取相邻的 `web/` 文件。
- **跨设备预览**　只复制 `dist/Formicand-Fonts-Lite.html` 就能试字。需要罕见字和完整地区扩展时，改用 `dist/Formicand-Fonts.html`。
- **安装到系统**　从 `dist/desktop/SC/` 或对应地区目录选择 TTF。分区压缩包和完整离线包都在 `dist/packages/`。

首次对比建议在 Windows 上打开「对话排版」，切到深色，勾选「与原版并排」。查看中英混排、代码、中文说明和加粗文字。字体菜单中的 A、B、C 对应三种使用场景，与语言分级相互独立。

| 家族 | 中文字面与间距 | 数字 | 推荐用途 |
| --- | --- | --- | --- |
| A · Formicand Sans | 中文常规汉字字宽 0.96 em，笔画略厚 | 比例数字，可选表格等宽 | 侧栏、模型菜单、按钮、设置路径与工具名 |
| B · Formicand Text | 常规汉字字宽 1 em，保留字间留白 | 比例数字，可选表格等宽 | 长回复、中文说明、交付物 |
| C · Formicand Mono | ASCII 一格，全角文字两格，组合标记可为零宽 | 固定字宽 | 代码、终端、日志、需对齐的文本 |
| Formicand Mono Code | 与 Mono 同列宽，支持编程连字 | 固定字宽 | 代码编辑器、代码审阅 |
| Formicand Mono NF | 在 Code 上加入 10,610 个私用区码点，图标占一格 | 固定字宽 | Oh My Zsh、Powerlevel10k、Neovim |

五套字体各有 400 常规、600 半粗两个静态字重。S 级以简体中文、台湾繁体、香港繁体和英语为先。A 级覆盖日语、韩语以及欧洲文字等，B 级使用原生文字扩展包。完整范围和优先级以 [PRIORITIES.md](docs/PRIORITIES.md) 为准。

## 从源文件构建

建议 Python 3.13 和 uv。进入项目目录后运行以下命令，路径有空格时用引号包住整个路径。

```sh
uv sync --locked
uv run --locked python build.py
uv run --locked python -m unittest discover -s tests -v
uv run --locked python package_fonts.py
```

第一次构建会获取 `sources.lock.json` 中固定的公开资源并逐个验证 SHA-256。源文件保存在 `.cache/sources/`，中间字体保存在 `.cache/instances/`。在依赖与源文件已准备好的机器上可用 `uv run --offline --locked python build.py --offline` 完全离线重建。内存紧张时追加 `--jobs 1`。只修改样张时，运行 `uv run --locked python build.py --offline --specimen`。

浏览器验收使用 Node 22、npm 和 Playwright。测试过程离线，在 Chromium 中逐一加载 TTF 与 WOFF2、核对实际命中的字体，并检查五档模拟像素密度和窄屏布局。

```sh
npm ci
npx playwright install chromium
npm test
```

在 macOS 上另可运行 `swift tests/coretext.swift`。它只在当前测试进程内注册并测量字体。Windows 的 DirectWrite 观感需要单独在 Windows 上确认。

## 目录

| 路径 | 内容 |
| --- | --- |
| `src/formicand_fonts/` | 字形绘制、字面校正、地区分包、TrueType 合并与样张生成 |
| `specimen/` | 离线页面、交互和 20 组语言样文 |
| `tests/` | 字体数据、HarfBuzz 排版、FreeType 光栅、浏览器与 CoreText 检查 |
| `licenses/` | 各个字体来源的版权与 OFL 1.1 许可 |
| `dist/` | 生成的字体、试字页面、发布包和哈希清单 |

本项目不会安装字体、改变系统设置或修改 Formicand 应用。

## 开源许可

本项目的构建脚本、试字页代码、测试和原创文档采用 [MIT 许可证](LICENSE)。

Formicand 字体采用 SIL Open Font License 1.1。再分发字体时请保留对应的[版权声明与许可文件](licenses/)，包括 Mono NF 的[图标来源与许可](licenses/NerdFonts-NOTICES.txt)。各字体的来源和修改记录见[来源与许可](docs/SOURCES.md)。
