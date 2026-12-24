# 试字与安装

## 安装桌面字体

从 [GitHub Releases](https://github.com/suntianc/formicand-fonts/releases/latest) 下载所需地区的 ZIP 并解压。三个系统共用同一份包。打开 `desktop/` 下的[地区目录](#选择字体文件)，只需安装所选字体的 `.ttf` 文件。`web/` 里的 WOFF2 供网页使用。

- **macOS**　双击 TTF，在字体册中安装。已装同名试字版时，先核对旧版，避免重复字体。
- **Windows**　选中需要的 TTF，右键选择「安装」。
- **Linux**　使用 Fontconfig 时，将 TTF 复制到 `~/.local/share/fonts/`，目录不存在时先创建，再运行 `fc-cache -f`。可用 `fc-list | grep Formicand` 查看已识别的字体。

重新打开使用字体的软件，在字体菜单中选择对应名称。要移除字体，请使用 macOS 字体册、Windows「设置 → 个性化 → 字体」，或在 Linux 下移除自己复制的 TTF 后重新运行 `fc-cache -f`。试字页仍能离线使用。

## 不安装即可比较

地区压缩包只含对应地区的 TTF 和配套文档。要打开试字页，请使用单文件样张或解压完整包。完整包中打开 `index.html`，保留旁边的 `web/`。单文件 `Formicand-Fonts.html` 也可独立复制到另一台电脑。轻量单文件 `Formicand-Fonts-Lite.html` 内置简繁常用字和演示文本用到的字形，自由输入区发现包外字符时会提醒。三种样张都不访问网络，也不会保存或上传试字内容。

1. 进入「对话排版」，切到深色，打开「与原版并排」。左侧会使用和 Studio 相同的 Inter 文件及本机系统字体设置，右侧是新的字体与排版。原版字号 15 px。想隔离字号对比时把右侧也调到 15 px。
2. 切换常规和半粗，观察中文笔画的空隙和标点位置。关掉「说明用正文」后，纯文字的代码块也使用等宽。SQL 保持等宽。
3. 进入「等宽校样」。将 C 切成 A 或 B，比较 `iiiiii`、`WWWWWW`、`ABC123` 和「中文字」的宽度。「表格数字」只影响下方的数字列。
4. 「字体样张」里点字形查看控制点和字宽，在自由试字区输入自己的文本。试字区可单独切换简中、台繁、港繁、日本或韩国字形。多语言页使用逐段标注的地区和书写方向。
5. 进入「终端」，切换 Mono NF、Mono Code 和原版 Mono。前两款可以切换「编程连字」。粘贴的代码只用于排版，点「还原示例」恢复初始文本。提示符、颜色和文件列表是离线样例。

## 给终端选择字体

1. 解压文件名以 `-MonoNF-SC.zip` 结尾的包。在 `desktop/SC/` 里安装 `FormicandMonoNFSC-Regular.ttf` 和 `FormicandMonoNFSC-SemiBold.ttf`。其他地区可用对应后缀。
2. 在终端使用的配置文件中选择 **Formicand Mono NF SC**。macOS「终端」可在「设置 → 描述文件 → 文本 → 字体」中选。若有独立的非 ASCII 字体，也选同一字体。打开使用该配置的新窗口。
3. 使用 Powerlevel10k 时，已选 `nerdfont-v3` 可保留原配置。运行下方 Zsh 命令，第一行应能看到分支图标、两个实心分隔符、文件夹和 Git 图标。第二行可检查代码连字。

```zsh
print -r -- $'\uF126 main  \uE0B0 \uE0B2  \uF07C  \U000F02A2  ❯'
print -r -- '->  =>  !=  ===  !==  <=  >=  中文'
```

**图标和连字分别生效。** 如果图标显示为方框，先核对当前窗口的实际字体和字重。连字需要终端或编辑器对整段文字排版，并允许 OpenType 的 `calt`。逐格绘制的终端可以显示图标，操作符仍会分开。可用离线试字页对照。

只需要连字时，选 `-MonoCode-SC.zip` 并指定 **Formicand Mono Code SC**。希望始终看清每个原始字符时，可关闭连字或选 **Formicand Mono SC**。

## 选择字体文件

普通地区包内含五款字体各两个字重。Mono NF 和 Mono Code 另有按地区拆分的双字重包。完整包另附西文字体和 Web 资源。常用简体中文可以直接选择 `desktop/SC/`。下表列出基础家族，两个新版本在 `Mono` 与地区后缀之间加 `NF` 或 `Code`。

| 目录 | 界面体 | 正文体 | 等宽体 |
| --- | --- | --- | --- |
| SC · 简体中文 | Formicand Sans SC | Formicand Text SC | Formicand Mono SC |
| TC · 台湾繁体 | Formicand Sans TC | Formicand Text TC | Formicand Mono TC |
| HK · 香港繁体 | Formicand Sans HK | Formicand Text HK | Formicand Mono HK |
| JP · 日文 | Formicand Sans JP | Formicand Text JP | Formicand Mono JP |
| KR · 韩文 | Formicand Sans KR | Formicand Text KR | Formicand Mono KR |
| Latin · 西文 | Formicand Sans | Formicand Text | Formicand Mono |

- `Regular` 为 400，`SemiBold` 为 600。使用旧版字体菜单的软件可能将 SemiBold 单列为一个家族。代码和终端字体可先试 14–16 px 或相应的点数。
- 安装只会让这些字体出现在本机的字体菜单中。Formicand 应用目前仍按自身样式选择字体。

## 试字范围

本版专注屏幕横排。中日韩按地区独立提供。字库未声明全量 GB 18030 或所有扩展区覆盖。数学、古文字、生僻字和 Emoji 仍可能由系统补充。韩文等宽以预组音节为重点，组合附标、双向文字与 Emoji 不适合按单个码点推断终端列数。

B 级文字在网页样张中使用独立扩展，不随地区 TTF 合并。详细分级见 [语言优先级](PRIORITIES.md)，来源与许可见 [SOURCES](SOURCES.md)。
