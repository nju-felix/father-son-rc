# DD01 · 纸燕 660

**从 [DD01 项目交接 PDF](DD01-Project.pdf) 开始。** 这份文件汇集对话纪要、两机分工、4 页设计手册和 1 页 A4 纸模。单独加到 ChatGPT 的 DD01 项目即可提供文本背景。可编辑版本见[交接文档](docs/continuity.md)。另附[适合粘贴进项目设置的说明](docs/project-instructions.txt)。

![纸燕 660](DD01-preview.png)

| 文件 | 用途 |
|---|---|
| [设计手册](DD01-design.pdf) | v0.1 的外形、排样、重量和试验顺序 |
| [折纸试验场](DD01-paper.pdf) | 纸模型，A4 横向打印两份 |
| [离线 3D 模型](DD01-3D.html) | 支持 WebGL 2 的浏览器打开，拖动滑块观察重心 |
| [质量与重心](DD01-balance.xlsx) | 蓝格填实测值，保留估算和称重记录 |
| [试验记录](docs/log.md) | 纸模对照、两秤称量、器材去向 |

## 单独重建

在本目录使用 Python 3.11+ 和 Node.js 20+。PDF 默认使用 Linux 版 Noto Sans CJK TTC。字体位置见 src/printutils.py。

```sh
python3 -m pip install -r requirements.txt
npm ci --prefix src
python3 check.py
python3 build.py
```

输出在 src/out。模型图变动时，用已安装的 Chromium 或先执行 `python3 -m playwright install chromium`，再执行 `python3 build.py --render`。该命令会更新 src 下的十张视图。执行 `python3 src/flat.py` 可复算平板模型。检查基线为 v0.1，改版时同步更新代码、手册、试算表、检查值和交接文档。交接 PDF 为本次归档快照。更新根目录两份 PDF 和 src/brief.py 后运行 `python3 src/brief.py` 重建快照。

本项目不依赖苏-27 仓库或其安装目录。源码只引用 DD01 内部文件及列出的第三方依赖。原始纸飞机照片未收录。
