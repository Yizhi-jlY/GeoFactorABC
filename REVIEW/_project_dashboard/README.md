# 项目长期本地看板
用 Python 标准库，无外部 CDN、无数据库、无写入或运行功能。项目根目录执行 python REVIEW/_project_dashboard/start_dashboard.py，访问 http://127.0.0.1:8765/，Ctrl+C 停止；端口冲突用 --port 8766。首页扫描 REVIEW/*/review_manifest.json 与 results/*/run.json，重新加载即可刷新。不创建缓存；Markdown 用原始文本阅读，源文件链接可追溯。文件路径必须在项目内，拒绝路径逃逸。仅监听 localhost；不开放远程端口，不使用 --share。原始句柄/日志仍是真相。
