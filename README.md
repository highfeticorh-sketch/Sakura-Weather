# Sakura Weather 🌸

桜の天気 · 天气与你

一个用 Python 标准库制作的 Windows 桌面天气小组件。东京、大阪、京都三城即点即查；黑紫色与樱花粉主题，展示温度、体感、湿度、风速、未来 6 小时和未来 3 天。使用 Open-Meteo 的天气模型数据（非实况站点观测）。

## 运行方法

1. 解压项目，用 VS Code 打开 `SakuraWeather` 文件夹。
2. 打开 `sakura_weather.py`。
3. 在 VS Code 终端运行：

   ```powershell
   python sakura_weather.py
   ```

   如果电脑使用 Windows Python Launcher，也可使用 `py sakura_weather.py`。

需要 Python 3.10+、Tkinter（官方 Windows Python 安装器通常自带）和可访问 Open-Meteo 的网络。不需要安装第三方库或申请 API Key。可用 `python -m tkinter` 检查 Tkinter。网络失败时界面会提示；不会伪造天气。点击刷新可重试。

## 代码学习路线

- `weather.py`：字典保存城市与经纬度；函数将天气代码转换成文本；使用网络请求获取 JSON 数据。
- `sakura_weather.py`：负责窗口、绘制、城市切换，使用后台线程执行网络查询，避免阻塞界面。
- `test_weather.py`：使用模拟天气数据测试数据解析和 URL 构造（不是实时天气）。

第一课：在 `weather.py` 找到 `CITIES` 字典，理解键和值；尝试学会添加城市。
第二课：阅读 `condition()`，练习 if/elif 的逻辑。
第三课：阅读 `get_weather()`，学习 HTTP、JSON 与字典。
第四课：理解界面按钮如何调用函数，最后将作品上传到独立 GitHub 仓库。

```powershell
python -m unittest -v
```

## 数据来源

[Open-Meteo](https://open-meteo.com/) · [API 文档](https://open-meteo.com/en/docs) · 非商业个人学习用途。
天气值来自模型估算；更新时间标为日本当地时间。

## v1.1 高清版

Windows 启动时请求 DPI 感知，按物理像素绘制文字和画布，天气图标采用 4×4 子像素抗锯齿渲染。根据屏幕工作区限制组件尺寸，降低底部被遮挡的概率。窗口按启动时显示 DPI 布局；若切换到另一块不同缩放比例的显示器，建议重新启动组件。

该版本尚未在 Windows 高 DPI 真机上验证；在开发环境完成数据测试、缩放计算、PNG 图标结构测试。
