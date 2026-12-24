# 字体来源与修改

Formicand 字体使用 SIL Open Font License 1.1。上游字体和图标的署名与许可保存在 `licenses/`。字体源文件的完整下载地址、字节数和 SHA-256 见 `sources.lock.json`。本项目的修改字库采用 Formicand 命名，配套的开源基底保留各自署名。

| 上游 | 使用位置 | 具体处理 |
| --- | --- | --- |
| [Inter](https://github.com/rsms/inter) | Sans 与 Text 的拉丁、希腊、西里尔文字 | 从可变字体固定光学尺寸和字重，统一为 1000 UPM，改数字、标点、字母轮廓，处理重音锚点、等宽数字与提示指令 |
| [Iosevka Fixed 34.9.2](https://github.com/be5invis/Iosevka/releases/tag/v34.9.2) | Mono 西文及带圈符号 | 取非斜体 Regular 和 SemiBold 的未提示版本，限定字符集和 OpenType 功能，重画常用字母、易混字符、斜线与运算符，校正字面比例、圈号与重音锚点，重新提示 |
| [Iosevka Term 34.9.2](https://github.com/be5invis/Iosevka/releases/tag/v34.9.2) | Mono Code、Mono NF | 沿用 Mono 的字形校正和提示流程，保留 `calt` 连字及常用终端符号，将 14 个长箭头等符号调成一格 |
| [Nerd Fonts Symbols Only 3.5.1](https://github.com/ryanoasis/nerd-fonts/releases/tag/v3.5.1) | Mono NF | 取 `SymbolsNerdFontMono-Regular.ttf` 的补充图标，按单格重定位，分隔符按行框校正。原包的 MIT 声明及各图标集的作者、修改与许可见 [NerdFonts-NOTICES.txt](../licenses/NerdFonts-NOTICES.txt) |
| [Noto Sans CJK](https://github.com/notofonts/noto-cjk) | SC、TC、HK、JP、KR 及 Sans、Text 基础字体 | 使用 [Google Fonts](https://github.com/google/fonts/tree/97b86ff6f36da243cc5de16185f9e82eebec2970/ofl) 各地区 TTF。固定字重，校正字面与重心，中文调整折角并替换指定字形，Mono 另校正韩文等字宽。Sans 和 Text 的带圈符号取自 Noto Sans SC，分发西文 TTF 和核心 WOFF2 时一并保留 [Noto Sans SC 许可](../licenses/NotoSansSC-OFL.txt) |
| Noto Sans Arabic、Hebrew、Thai、Devanagari、Bengali | B 级独立 Web 文字包 | 由同一个 Google Fonts 快照转换为 WOFF2，保留原名字形、可变轴和本地排版特性 |
| [Inter 4.1](https://github.com/rsms/inter/releases/tag/v4.1) | 对话页的原版对照 | 原样使用 `docs/font-files/InterVariable.woff2`，与开发时的 Studio 内置文件字节一致 |

Google Fonts 的固定快照为 `97b86ff6f36da243cc5de16185f9e82eebec2970`。Inter 在该快照中的 OFL 文件和字体内署名使用不同年份，修改版的元数据中同时保留。Noto Sans 的中日韩资源沿用 Adobe 的原始版权声明和保留名称。字体工具及浏览器测试依赖由项目环境单独安装，不随字体包分发。

[OFL 1.1 原文](https://openfontlicense.org/open-font-license-official-text/)与[常见问题](https://openfontlicense.org/ofl-faq/)可用于核对后续再分发方式。
