<h1 align="center">
  <img src="docs/assets/cover.svg" width="100%" alt="Formicand Fonts">
</h1>

<p align="center">为中西文混排设计的屏幕字体</p>

<p align="center">
  <a href="https://github.com/suntianc/formicand-fonts/releases/tag/v0.1.3"><strong>下载</strong></a> ·
  <a href="#开始试字">试字</a> ·
  <a href="#安装字体">安装</a> ·
  <a href="#从源文件构建">构建</a> ·
  <a href="docs/DESIGN.md">设计</a> ·
  <a href="docs/VALIDATION.md">验证</a>
</p>

## 选择字体

![Sans 的中英菜单、Text 的中文正文、Mono 与 Mono Code 的操作符对照，以及 Mono NF 的目录和 Git 分支提示符](docs/assets/families.svg)

**界面与阅读**　菜单和按钮用 **Sans**，简繁中文常规汉字宽 0.96 em，笔画略厚。长文和对话用 **Text**，常规汉字宽 1 em，字间留白更充足。两款都能在比例数字和表格等宽数字之间切换。

**代码与日志**　**Mono** 逐个显示操作符，**Mono Code** 支持编程连字。两款列宽相同，ASCII 字符占一格，全角文字占两格。

**终端与图标**　推荐在 Oh My Zsh、Powerlevel10k 和 Neovim 中使用 **[Mono NF](docs/INSTALL.md#给终端选择字体)**。它保留 Mono Code 的连字，从 Nerd Fonts v3 引入 10,610 个私用区码点，包含单格图标和 Powerline 分隔符。

## 开始试字

下载[轻量试字页](https://github.com/suntianc/formicand-fonts/releases/download/v0.1.3/Formicand-Fonts-Lite.html)，用浏览器打开即可离线试字，无需安装字体。需要生僻字或完整地区扩展时，选[完整试字页](https://github.com/suntianc/formicand-fonts/releases/download/v0.1.3/Formicand-Fonts.html)。

![Mono 常规的 0Oo、Mono 半粗的 1lI 和 Text 常规的带圈数字 ①⑳㊿](docs/assets/glyphs.svg)

- **辨认字符**　在「字体样张」里选 Mono，输入 `0Oo 1lI`。数字 0 中间有点，数字 1 有底脚。点选单字可查看轮廓和控制点。
- **对比正文**　在「对话排版」里切到深色，勾选「与原版并排」，比较中英混排和加粗效果。
- **试连字**　在「终端」里选 Mono Code 或 Mono NF，粘贴 `a => b`，切换「编程连字」。`=>` 连成双线箭头后仍占两格，复制出来仍是 `=>`。

## 安装字体

macOS、Windows 和 Linux 共用同一份 ZIP。解压后，在 `desktop/` 下选择[对应地区](docs/INSTALL.md#选择字体文件)，只安装需要的 `.ttf` 文件。每款字体都有 **Regular 400** 和 **SemiBold 600** 两个字重。

[简中全套](https://github.com/suntianc/formicand-fonts/releases/download/v0.1.3/Formicand-Fonts-0.1.3-SC.zip) · [简中 Mono NF](https://github.com/suntianc/formicand-fonts/releases/download/v0.1.3/Formicand-Fonts-0.1.3-MonoNF-SC.zip) · [简中 Mono Code](https://github.com/suntianc/formicand-fonts/releases/download/v0.1.3/Formicand-Fonts-0.1.3-MonoCode-SC.zip)

其他地区的字体和完整离线包见 [v0.1.3 下载页](https://github.com/suntianc/formicand-fonts/releases/tag/v0.1.3)。

### 在终端里使用简中版 Mono NF

1. 解压简中 Mono NF 包，在 `desktop/SC/` 中选中 `FormicandMonoNFSC-Regular.ttf` 和 `FormicandMonoNFSC-SemiBold.ttf`。
2. macOS 双击后在字体册中安装，Windows 右键选择「安装」。Linux 将文件复制到 `~/.local/share/fonts/`，运行 `fc-cache -f`。
3. 在终端设置中选择 **Formicand Mono NF SC**。如果有单独的非 ASCII 字体设置，也选同一款。打开新窗口查看效果。

图标显示为方框时，先核对当前窗口的字体。连字需要终端支持并启用 [OpenType `calt`](docs/DESIGN.md#编程连字与终端图标)。

[终端检查命令](docs/INSTALL.md#给终端选择字体) · [网页接入](docs/DESIGN.md#使用-web-字库) · [语言覆盖](docs/PRIORITIES.md)

## 从源文件构建

建议使用 Python 3.13 和 uv。在仓库根目录运行以下命令。构建过程不会安装系统字体或修改 Formicand 应用。

```sh
uv sync --locked
uv run --locked python build.py
```

构建完成后，打开 `dist/index.html` 即可试字。桌面字体在 `dist/desktop/`，网页字体在 `dist/web/`。

<details>
<summary><strong>离线重建与打包</strong></summary>

首次构建会下载 [sources.lock.json](sources.lock.json) 固定的公开资源，逐个校验 SHA-256。源文件缓存到 `.cache/sources/`，中间字体保存在 `.cache/instances/`。内存有限时，在构建命令末尾加 `--jobs 1`。

```sh
# 依赖和源文件已缓存时，完全离线重建
uv run --offline --locked python build.py --offline

# 完整构建后，只更新试字页
uv run --offline --locked python build.py --offline --specimen

# 生成地区包、等宽字体双字重包和完整离线包
uv run --locked python package_fonts.py
```

压缩包和校验清单在 `dist/packages/`。只需简中终端字体时，选择文件名以 `-MonoNF-SC.zip` 结尾的包。

</details>

<details>
<summary><strong>字体与浏览器验证</strong></summary>

完整构建后运行字体测试。浏览器检查另需 Node.js 22、npm 和 Chromium。

```sh
uv run --locked python -m unittest discover -s tests -v
npm ci
npx playwright install chromium
npm test
```

Playwright 离线加载 TTF 和 WOFF2，检查实际命中的字体、五档模拟像素密度与窄屏布局。macOS 还可运行 `swift tests/coretext.swift`，字体只在测试进程中注册。DirectWrite 显示效果需在 Windows 上确认。

</details>

## 目录

[字体源码](src/formicand_fonts/) · [试字页](specimen/) · [测试](tests/) · [校样工具](tools/)

## 开源许可

构建脚本、试字页代码、测试和原创文档采用 [MIT 许可证](LICENSE)。Formicand 字体采用 **SIL Open Font License 1.1**。

再分发字体时，请保留对应的[版权声明与许可文件](licenses/)，包括 Mono NF 的[图标来源与许可](licenses/NerdFonts-NOTICES.txt)。各字体的上游版本与修改记录见[来源与许可](docs/SOURCES.md)。
