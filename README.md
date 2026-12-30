# Web Info Extractor

Python 网页信息提取工具：读取网页标题，将相对超链接转换为绝对 HTTP(S)
地址，按首次出现顺序去重，输出链接数量。空标题返回空字符串；忽略空链接、
页内锚点和非 HTTP(S) 协议。链接中的 fragment 被移除。

## 安装与使用

需要 Python 3.12+ 和 uv。

```bash
uv sync --locked --no-editable
uv run --no-sync web-info-extractor https://example.com/
```

默认请求超时10秒；使用重定向后的地址解析相对链接；请求失败给出错误并返回1。
不执行 JavaScript，不遍历链接，不适用于需要登录或浏览器渲染的页面。

无需外网的解析示例：

```python
from web_info_extractor import parse_html

info = parse_html('<title>Demo</title><a href="/docs">Docs</a>', "https://example.com/")
assert info.title == "Demo"
assert info.links == ["https://example.com/docs"]
assert info.link_count == 1
```

## 开发与验证

```bash
uv run --no-sync pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
uv run --no-sync pre-commit install
uv run --no-sync pre-commit run --all-files
```

提交前先激活 `.venv`，并确保 uv 在 PATH。Windows Python 3.12 在中文路径中
可能无法读取 editable 安装的 UTF-8 .pth，故推荐使用上面的非 editable 安装。
更改源码后重新 `uv sync --reinstall-package web-info-extractor --no-editable`。

项目由 Codex 辅助开发、测试和整理；学生仍需阅读代码、测试与依赖分析，
能解释实现后再作为个人作业使用。项目使用 MIT 许可证。

## 打包和容器

```bash
uv build
docker build -t web-info-extractor:0.1.0 .
docker images web-info-extractor
docker run --rm web-info-extractor:0.1.0
```

容器默认执行全部 pytest 测试，不需要访问真实网站。失败时 pytest 返回非零状态。
CI 在 push/PR 时运行测试、Ruff、打包、独立 Wheel 安装、Docker 构建及容器测试，
并上传名为 python-distributions 的构建制品。
