# 试字与安装

## 不安装即可比较

地区压缩包只含对应地区的 TTF 和配套文档。要打开试字页，请使用单文件样张或解压完整包。完整包中打开 `index.html`，保留旁边的 `web/`。单文件 `Formicand-Fonts.html` 也可独立复制到另一台电脑。轻量单文件 `Formicand-Fonts-Lite.html` 内置简繁常用字和演示文本用到的字形，自由输入区发现包外字符时会提醒。三种样张都不访问网络，也不会保存或上传试字内容。

1. 进入「对话排版」，切到深色，打开「与原版并排」。左侧会使用和 Studio 相同的 Inter 文件及本机系统字体设置，右侧是新的字体与排版。原版字号 15 px。想隔离字号对比时把右侧也调到 15 px。
2. 切换常规和半粗，观察中文笔画的空隙和标点位置。关掉「说明用正文」后，纯文字的代码块也使用等宽。SQL 保持等宽。
3. 进入「等宽校样」。将 C 切成 A 或 B，比较 `iiiiii`、`WWWWWW`、`ABC123` 和「中文字」的宽度。「表格数字」只影响下方的数字列。
4. 「字体样张」里点字形查看控制点和字宽，在自由试字区输入自己的文本。试字区可单独切换简中、台繁、港繁、日本或韩国字形。多语言页使用逐段标注的地区和书写方向。

## 选择字体文件

单地区包内含三款字体各两个字重。完整包另附西文字体和 Web 资源。常用简体中文可以直接选择 `desktop/SC/`。文件夹名中的地区后缀决定同码汉字的默认字形。

| 目录 | 界面体 | 正文体 | 等宽体 |
| --- | --- | --- | --- |
| SC · 简体中文 | Formicand Sans SC | Formicand Text SC | Formicand Mono SC |
| TC · 台湾繁体 | Formicand Sans TC | Formicand Text TC | Formicand Mono TC |
| HK · 香港繁体 | Formicand Sans HK | Formicand Text HK | Formicand Mono HK |
| JP · 日文 | Formicand Sans JP | Formicand Text JP | Formicand Mono JP |
| KR · 韩文 | Formicand Sans KR | Formicand Text KR | Formicand Mono KR |
| Latin · 西文 | Formicand Sans | Formicand Text | Formicand Mono |

- Windows 上选中需要的 TTF 文件，在右键菜单点击「安装」。重新打开使用字体的软件，在字号旁的字体菜单里选择对应名称。
- macOS 上双击需要的 TTF，在字体册里预览和安装。已装同名试字版时，先在字体册核对旧版，避免重复字体。
- `Regular` 为 400，`SemiBold` 为 600。使用旧版字体菜单的软件可能将 SemiBold 单列为一个家族。等宽编辑器优先选 `Formicand Mono SC`，配合 14–16 px 或相应的点数。
- 安装只会让这些字体出现在本机的字体菜单中。Formicand 应用目前仍按自身样式选择字体。
- 如需移除，在 Windows「设置 → 个性化 → 字体」或 macOS 字体册按上述完整名称移除对应字重即可。样张仍能离线运行。

## 试字范围

本版专注屏幕横排。中日韩按地区独立提供。字库未声明全量 GB 18030 或所有扩展区覆盖。数学、古文字、生僻字和 Emoji 仍可能由系统补充。韩文等宽以预组音节为重点，组合附标、双向文字与 Emoji 不适合按单个码点推断终端列数。

B 级文字在网页样张中使用独立扩展，不随地区 TTF 合并。详细分级见 [语言优先级](PRIORITIES.md)，来源与许可见 [SOURCES](SOURCES.md)。
