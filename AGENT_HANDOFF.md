# 原神语音整理升级
## 索引路径统一 — COMPLETED
用户确认将四语 JSON 从 Indexs/all 移到 Indexs 并提交。已核对四份文件 Git 对象 ID 一致。main 分支，提交后核对远端。test_pck 样本不提交。
## 整理脚本 — IN_PROGRESS
统一入口 Voice_Sorting.py，参数与星铁保持一致，使用 CHS EN JP KR。验证四语真实 PCK 后移除旧 Sorting.py 和七个编号脚本。验证日志写入 build.log。
