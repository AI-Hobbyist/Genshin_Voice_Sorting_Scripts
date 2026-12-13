# 原神语音整理升级
## 索引路径统一 — COMPLETED
用户确认将四语 JSON 从 Indexs/all 移到 Indexs 并提交。已核对四份文件 Git 对象 ID 一致。main 分支，提交后核对远端。test_pck 样本不提交。
## 整理脚本 — IN_PROGRESS
统一入口 Voice_Sorting.py，参数与星铁保持一致，使用 CHS EN JP KR。验证四语真实 PCK 后移除旧 Sorting.py 和七个编号脚本。验证日志写入 build.log。

## 新版整理脚本 — COMPLETED
main，索引迁移 f96cd98 已核对远端。新增 Voice_Sorting.py 和 requirements.txt，更新 README.md。PASS Ruff、832700 条分类检查、10476 对实包输出核对与续跑、12 条 PCM 对照及本机中文七类实际导出。31 条索引缺路径或正文，遇到时跳过。脚本运行日志在 build.log，核对日志在同级 Game_Voice_Index_Creator/Index_Creator/ZenlessZeroZone/build.log。提交推送后按用户要求移除旧入口和编号脚本。test_pck/ 和 build.log 不提交。

## 旧脚本移除 — COMPLETED
新版 fae3164 已推送验证。按用户要求删除 Sorting.py 及 1 至 7 号旧脚本（含旧 WAV 统计脚本），保留模板。PASS 根目录仅 Voice_Sorting.py，语法检查通过。main 提交后核对远端。仅保留未跟踪的 test_pck/ 与 build.log。MANUAL/PENDING 用户使用 --pck-dir .\test_pck --lang CHS --output .\Data\acceptance_CHS -j 16 验收，预期 2619 对。
