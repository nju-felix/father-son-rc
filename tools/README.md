# 工作簿生成

在仓库根目录，使用独立的 Python 3 环境执行以下命令。

```sh
python -m pip install XlsxWriter
python tools/plan.py
python tools/shopping.py
```

两张模板生成到被 Git 忽略的 build/。再次运行会覆盖该目录中的同名模板，不触碰 planning/ 中已有的填写记录。

- plan_data.py 存放阶段、周末和采购数据。表格按 6 个阶段、24 个周末和固定采购行数设计，调整行数时同步修改引用范围。
- plan.py 生成南京版含 9 个工作表的计划，shopping.py 生成静态试件采购表。
- 修改价格或参数后，请用 Excel 或 LibreOffice 打开并重算公式。无计算引擎的预览器可能显示旧的初始缓存值。实际报价需自行核实。
