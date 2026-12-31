# DD01 纸燕 840 · 中文 FS-i6X 调舵

[手机跟做](https://nju-felix.github.io/father-son-rc/guide/servo-cn/) · [A4 图解与记录表](DD01-FSi6X-CN.pdf) · [反重力装机第 9 步](https://nju-felix.github.io/father-son-rc/guide/#step-9)

第 6 页可点按四向动作，第 7 页按接线与观察判断，第 8 页模拟按键，第 14 页记录实测、计算左右行程差与导出文本。浏览器本地保存，不向服务器发送测量值。导出文件含通道、微调、限位、原始高度、比较结果和检查项。

只适用于固定翼升降副翼混控和独立双舵机直连的地面检查。先拔主电池、拆桨、隔离电机三相，按第 1–6 页准备。照片示意、出厂示例与个人设置分开记录。无首飞配平及舵量结论。

## 生成与检查

在本目录运行，依赖 Python 3、Playwright、Chromium、PyMuPDF 和思源黑体或 Noto Sans CJK SC。改动后将网页与 PDF 同步至同一目录。整机入口在上一级的 `src/guide.js`，入口改动后需在上一级运行 `node src/bundle.mjs`。

```sh
python src/build.py --pdf --check
python src/check.py
```

图示在 `src/figures.py`，网页与 PDF 共用 `src/build.py` 的文案，交互实现见 `src/ui.js`。检查在本地执行，覆盖宽度 320、390、1280 的页面、方向判断、按键、记录导出、第 9 步入口和 PDF 结构。实机接线、舵量和失控保护须另测。
