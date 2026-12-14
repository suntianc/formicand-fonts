# 0.1.1 试字版验证

在 macOS 上完成。使用固定的上游源文件和独立测试目录，无需向系统安装字体。

| 检查 | 结果 |
| --- | --- |
| 字体数据与排版 | 8 项通过。包括字体名称与字重、裁切范围、重叠轮廓标记、组合附标、核心和扩展字符集、OpenType 表格数字、ASCII 和全角字宽 |
| Mono 小字号 | 400 和 600 两档字重在 12、13、14、15、16、18 px 下，`iIl1`、`oO0`、`ce`、`frt` 各组内的字符均有不同的渲染结果。字高元数据与实际轮廓一致，组合重音在大写字母上方的位置已核对 |
| FreeType | 36 个 TTF 在 16 ppem 严格渲染检查中累计处理 729,702 条可见字符映射。统计跨地区、家族和字重，排除控制、空白、未分配和显式填充字符 |
| macOS CoreText | 36 个桌面字体在单一进程内注册、按 PostScript 名称读取并测量。Mono 在 20 pt 时半角为 10 pt，全角为 20 pt |
| Chromium | 11 项通过。36 个 TTF 和 38 个 WOFF2 均通过 OpenType 解析。检查了本地文件、无网络运行、20 组样文的实际字体、两档字重、三种用途、双向排版及窄屏布局 |
| 像素密度 | 模拟 1、1.25、1.5、1.75、2 倍密度的六格测量全部通过 |
| 重建 | 独立生成的两档西文 Mono TTF 和 WOFF2 与完整构建逐文件一致。与 0.1.0 比较，只有 Mono 的 12 个 TTF 和 2 个 WOFF2 发生变化，其他 60 个字体文件的 SHA-256 均保持不变 |
| 压缩包 | 5 个地区包加 1 个完整包的 ZIP 校验和各文件 SHA-256 通过。从完整包解压到新目录后实测四个样张视图 |
| Formicand 应用 | 主窗口与 Queen 的 14 个核心 WOFF2 均与字体工程一致，共 9,001,264 字节，比上一版增加 19,864 字节。在 Chromium 中核对了深浅主题的技能路径、代码块和窄屏布局 |

## 复查命令

在项目根目录运行。依赖和环境准备见 [README](../README.md)。

```sh
uv run --offline --locked python build.py --offline --jobs 3
uv run --locked python -m unittest discover -s tests -v
uv run --locked python tools/raster_audit.py
swift tests/coretext.swift
npm test
node tools/proofs.mjs
uv run --locked python package_fonts.py
(cd dist/packages && shasum -a 256 -c SHA256SUMS.txt)
```

样张实拍位于 `dist/proofs/`。截图中的原版一栏采用本机系统字体，Windows 上请打开同一试字页重新对照。构建和页面内嵌的上游资源已经锁定，最终产物清单与校验值在 `dist/manifest.json` 和 `dist/packages/SHA256SUMS.txt`。

## 待验收

- Windows 原生 DirectWrite、真实显示器的缩放与字体平滑效果。建议先比较深色模式的正文、行内代码、纯文字说明和 SQL，再核对浅色模式。
- 母语审读、复杂双向段落和罕见文字。验收顺序见 [语言优先级](PRIORITIES.md)。
- Formicand 桌面应用的首屏耗时与常驻资源测量。
