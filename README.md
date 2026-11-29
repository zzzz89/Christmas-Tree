# 3D 旋转圣诞树（Pygame）

这是一个用 **Python + Pygame** 写的小动画：屏幕中间是一棵会旋转的 3D 圣诞树（螺旋灯带 + 填充粒子），带有地面光环、空中星点、树顶爱心，以及前景 2D 大雪花。

> 在 `tree.py` 顶部修改 `DISPLAY_NAME`，可以替换画面里的名字或祝福语。

---

## 1. 环境要求

- Python 3.x
- Pygame、NumPy 和 ModernGL

安装依赖：

```bash
python -m pip install -r requirements.txt
```

## 2. 在 Windows 的 VS Code 中运行

用 VS Code 打开 `Christmas-Tree` 文件夹。在项目目录的 PowerShell 中创建环境并安装依赖：

```powershell
py -3.13 -m venv ..\Christmas-Tree-venv
& ..\Christmas-Tree-venv\Scripts\python.exe -m pip install -r requirements.txt
```

按 **F5** 启动 **Run Christmas Tree**，也可以双击 `Start-Christmas-Tree.cmd`。
