"""Export indexed Genshin Impact PCK voices as FLAC + UTF-8 LAB pairs."""

import argparse
import html
import json
import logging
import re
import struct
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from functools import partial
from multiprocessing import Pool
from os import cpu_count
from pathlib import Path

from tqdm import tqdm

from libs import sorted_index
from libs.index_xlsx import read_voices

logger = logging.getLogger(__name__)
progress = partial(tqdm, file=sys.stdout, dynamic_ncols=True)
ROOT = Path(__file__).resolve().parent
TOOLS = ROOT / "tools"
LANG = {
    "CHS": "中文 - Chinese",
    "EN": "英语 - English",
    "JP": "日语 - Japanese",
    "KR": "韩语 - Korean",
}
ALIASES = {
    "CHS": ("chs", "chinese", "chinese(prc)", "chinese (prc)"),
    "EN": ("en", "english", "english(us)", "english (us)"),
    "JP": ("jp", "japanese"),
    "KR": ("kr", "korean"),
}
BATTLE = "战斗语音 - Battle"
OTHERS = "其它语音 - Others"
TOGETHER = "众人对话 - Together"
CONVERSATION = "多人对话 - Conversation"
PLACEHOLDER = "带变量语音 - Placeholder"
MONSTER = "怪物语音 - Monster"
BATCH = 256
VARIABLE = re.compile(r"\{[^{}]+\}|%(?:\d+\$)?[sdif]|\$[A-Za-z_]\w*")
MARKUP = re.compile(
    r"</?(?:color|size|ruby|rt|i|b|u|s|strong|em|span|font|unbreak)(?:[=\s][^>]*)?/?>",
    re.IGNORECASE,
)
BREAK = re.compile(r"<br\s*/?>", re.IGNORECASE)
RUBY = re.compile(r"<ruby(?:\s[^>]*)?>(.*?)</ruby\s*>", re.IGNORECASE | re.DOTALL)
ANNOTATION = re.compile(r"<(rt|rp)(?:\s[^>]*)?>.*?</\1\s*>", re.IGNORECASE | re.DOTALL)


def clean_text(text):
    text = html.unescape(text)
    if text.startswith("#") and "{" in text:
        text = text[1:]
    text = re.sub(r"\{RUBY#[^{}]*\}", "", text)
    text = text.replace("{NON_BREAK_SPACE}", " ")
    text = text.replace("\\n", "\n")
    text = RUBY.sub(lambda match: ANNOTATION.sub("", match[1]).strip(), text)
    text = ANNOTATION.sub("", text)
    return MARKUP.sub("", BREAK.sub("\n", text))


BATTLE_TOKEN = re.compile(r"(?:^|_)(?:battle|life)(?:_|$)", re.IGNORECASE)


def destination(row, routes, key=None):
    path = Path(row["path"].replace("\\", "/"))
    stem = sorted_index.routed_stem(safe_name(path.stem), key, routes)
    corrected, _, manual = (
        routes.get(stem + ".lab", "").replace("\\", "/").partition("/")
    )
    speaker = clean_text(row["name"]).strip()
    speaker = safe_name(
        sorted_index.canonical_speaker(corrected or speaker or "#Unknown")
    )
    label = clean_text(row["text"])
    name = stem.casefold()
    if not any(ch.isalnum() for ch in label):
        group = OTHERS
    elif manual in {TOGETHER, CONVERSATION, MONSTER, BATTLE}:
        group = manual
    elif "together" in name:
        group = TOGETHER
    elif "fetter" in name or speaker + "：" in label or speaker + ":" in label:
        group = CONVERSATION
    elif VARIABLE.search(label):
        group = PLACEHOLDER
    elif "monster" in name or "VO_monster" in path.parts:
        group = MONSTER
    elif "VO_gameplay" in path.parts and BATTLE_TOKEN.search(stem):
        group = BATTLE
    else:
        group = ""
    return Path(speaker) / group / (stem + ".wem")


def safe_name(name):
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).rstrip(" .")
    if not name:
        raise ValueError("Empty or unsafe speaker name")
    if re.fullmatch(r"(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\..*)?", name, re.IGNORECASE):
        name = "_" + name
    return name


def read_exact(stream, size):
    data = stream.read(size)
    if len(data) != size:
        raise ValueError(f"Short read in {stream.name}")
    return data


def folder_language(value):
    for code, names in ALIASES.items():
        if value.casefold() in names:
            return code
    return value.upper()


def locations(pack):
    length = pack.stat().st_size
    with pack.open("rb") as stream:
        magic, size, version, langs, banks, media, external = struct.unpack(
            "<4s6I", read_exact(stream, 28)
        )
        if magic != b"AKPK" or version != 1 or size + 8 > length:
            raise ValueError(f"Unsupported Wwise PCK: {pack}")
        if 28 + langs + banks + media + external != size + 8:
            raise ValueError(f"Invalid header size in {pack}")
        if not external:
            return
        stream.seek(28 + langs + banks + media)
        (count,) = struct.unpack("<I", read_exact(stream, 4))
        if external != 4 + count * 24:
            raise ValueError(f"Invalid external WEM table in {pack}")
        for number, block, n, offset, _ in struct.iter_unpack(
            "<Q4I", read_exact(stream, count * 24)
        ):
            pos = (block or 1) * offset
            if pos + n > length:
                raise ValueError(f"Invalid WEM bounds in {pack}")
            yield f"{number:016x}", pos, n


def inputs(parser, folder, requested):
    packs = sorted(folder.rglob("*.pck"))
    if not packs:
        parser.error(f"目录下未找到 PCK：{folder}")
    grouped = defaultdict(list)
    for pack in packs:
        parts = [folder.name, *pack.relative_to(folder).parent.parts]
        code = next(
            (
                folder_language(part)
                for part in reversed(parts)
                if folder_language(part) in LANG
            ),
            None,
        )
        grouped[code].append(pack)
    selected = list(
        dict.fromkeys(requested or [code for code in LANG if code in grouped])
    )
    if not selected:
        parser.error("无法从目录名识别语言，请用 --lang 指定一种语言")
    if not any(code in grouped for code in LANG):
        if len(selected) != 1:
            parser.error("平铺目录只能指定一种语言")
        grouped[selected[0]] = grouped[None]
    for code in selected:
        if not grouped[code]:
            parser.error(f"未找到 {code} 语言目录或 PCK")
    return {code: grouped[code] for code in selected}


def plan(packs, records, lang):
    found = {}
    for pack in progress(packs, desc=f"{lang} 扫描 PCK", unit="包"):
        for key, pos, size in locations(pack):
            if key not in records:
                continue
            row = records[key]
            if not row["path"] or not row["text"].strip():
                logger.warning("%s %s 缺少路径或台本，跳过", lang, key)
                continue
            if key in found:
                previous, start, n = found[key]
                with previous.open("rb") as left, pack.open("rb") as right:
                    left.seek(start)
                    right.seek(pos)
                    if size != n or read_exact(left, n) != read_exact(right, size):
                        raise ValueError(
                            f"Conflicting WEM {key} in {previous} and {pack}"
                        )
            found[key] = pack, pos, size
    return found


def extract(task):
    pack, items, temp = task
    with pack.open("rb") as stream:
        for pos, size, key in sorted(items):
            stream.seek(pos)
            data = read_exact(stream, size)
            if (
                data[:4] != b"RIFF"
                or data[8:12] != b"WAVE"
                or int.from_bytes(data[4:8], "little") + 8 > size
            ):
                raise ValueError(f"Invalid WEM {key} in {pack}")
            (temp / (key + ".wem")).write_bytes(data)
    return len(items)


def run_tool(args, temp):
    result = subprocess.run(
        args, check=False, cwd=temp, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE
    )
    if result.returncode:
        raise RuntimeError(f"{args}: {result.stderr.decode(errors='replace')[-1000:]}")


def convert(task):
    key, temp = task
    wem = key + ".wem"
    wav = key + ".wav"
    flac = key + ".flac"
    run_tool([TOOLS / "vgmstream-cli.exe", "-i", "-o", wav, wem], temp)
    run_tool(
        [
            TOOLS / "ffmpeg.exe",
            "-nostdin",
            "-v",
            "error",
            "-i",
            wav,
            "-c:a",
            "flac",
            "-compression_level",
            "12",
            "-threads",
            "1",
            flac,
        ],
        temp,
    )
    with (temp / flac).open("rb") as stream:
        if read_exact(stream, 4) != b"fLaC" or (temp / flac).stat().st_size <= 42:
            raise ValueError(f"Invalid FLAC for {key}")
    (temp / wem).unlink()
    (temp / wav).unlink()
    return key


def write_lab(key, original, target, temp):
    text = clean_text(original)
    lab = target.with_suffix(".lab")
    staged = temp / (key + ".lab")
    staged.write_bytes(text.encode("utf-8"))
    staged.replace(lab)
    if text != original:
        logger.info(
            "清理标签 ID=%s 文件=%s 原文=%r 清理后=%r", key, lab, original, text
        )


def organize(key, text, target, temp):
    flac = key + ".flac"
    target.parent.mkdir(parents=True, exist_ok=True)
    (temp / flac).replace(target.with_suffix(".flac"))
    write_lab(key, text, target, temp)


def export(found, output, records, pool, lang, temp, routes):
    missing = sorted(records.keys() - found.keys())
    report = output / f"{lang}_missing.json"
    report.write_text(json.dumps(missing, indent=2) + "\n", encoding="utf8")
    jobs = []
    counts = Counter()
    updated = 0
    used = set()
    for key in progress(sorted(found), desc=f"{lang} 核对输出", unit="条"):
        row = records[key]
        relative = destination(row, routes, key)
        target = output / LANG[lang] / relative
        counts[relative.parent.name if len(relative.parts) == 3 else "普通语音"] += 1
        if target in used:
            target = target.with_stem(f"{target.stem}__{key}")
            if target in used:
                raise ValueError(f"Duplicate output name: {target}")
        used.add(target)
        flac = target.with_suffix(".flac")
        lab = target.with_suffix(".lab")
        if flac.is_file() and flac.stat().st_size > 42 and lab.is_file():
            with flac.open("rb") as stream:
                if stream.read(4) == b"fLaC":
                    existing = lab.read_bytes()
                    if existing == clean_text(row["text"]).encode("utf8"):
                        continue
                    if existing == row["text"].encode("utf8"):
                        write_lab(key, row["text"], target, temp)
                        updated += 1
                        continue
        jobs.append((key, row["text"], target))
    summary = (
        f"{lang} 匹配 {len(found)}，缺失 {len(missing)}，跳过 {len(found) - len(jobs) - updated}，"
        f"仅更新台本 {updated}，待转码 {len(jobs)}，{dict(counts)}"
    )
    print(summary, flush=True)
    logger.info(summary)
    if not jobs:
        return len(missing)
    options = {"total": len(jobs), "unit": "条"}
    with (
        progress(desc=f"{lang} 解包 WEM", **options) as extracted,
        progress(desc=f"{lang} 转码 FLAC", **options) as encoded,
        progress(desc=f"{lang} 整理 FLAC + LAB", **options) as sorted_files,
    ):
        for first in range(0, len(jobs), BATCH):
            batch = jobs[first : first + BATCH]
            groups = defaultdict(list)
            for key, _, _ in batch:
                pack, pos, size = found[key]
                groups[pack].append((pos, size, key))
            tasks = (
                (p, items[i : i + 16], temp)
                for p, items in groups.items()
                for i in range(0, len(items), 16)
            )
            for n in pool.imap_unordered(extract, tasks):
                extracted.update(n)
            pending = {key: (text, target) for key, text, target in batch}
            for key in pool.imap_unordered(convert, ((k, temp) for k in pending)):
                encoded.update()
                organize(key, *pending[key], temp)
                sorted_files.update()
            logger.info(
                "%s 解包、转码、整理完成 %d/%d", lang, first + len(batch), len(jobs)
            )
    return len(missing)


def read_index(path):
    return read_voices(path)


def classify_existing(folder, lang):
    records = read_index(ROOT / "Indexs" / f"{lang}.xlsx")
    by_stem = {}
    for key in sorted(records):
        row = records[key]
        if row["path"]:
            by_stem.setdefault(
                safe_name(Path(row["path"].replace("\\", "/")).stem), row
            )

    def group_for(lab):
        stem, separator, key = lab.stem.rpartition("__")
        row = records.get(key) if separator else None
        if (
            not row
            or not row["path"]
            or safe_name(Path(row["path"].replace("\\", "/")).stem) != stem
        ):
            row = by_stem.get(lab.stem, {"path": lab.name})
        current = dict(
            row, name=lab.parent.name, text=lab.read_text(encoding="utf-8-sig")
        )
        relative = destination(current, {})
        return relative.parts[1] if len(relative.parts) == 3 else ""

    sorted_index.classify(folder, group_for)


def main():
    parser = argparse.ArgumentParser(description="原神 PCK 语音整理，导出 FLAC 和 LAB")
    parser.add_argument(
        "--pck-dir",
        "--audio",
        type=Path,
        help="PCK 文件夹或包含语言子目录的根目录",
    )
    parser.add_argument("--output", "-o", type=Path, help="PCK 导出目录")
    parser.add_argument(
        "--lang",
        nargs="+",
        choices=LANG,
        help="CHS EN JP KR，省略时根据输入目录自动识别",
    )
    parser.add_argument(
        "--jobs",
        "-j",
        type=int,
        default=cpu_count() or 1,
        help="并行进程数，默认 CPU 逻辑核心数",
    )
    sorted_index.add_commands(parser, LANG)
    args = parser.parse_args()
    if args.command:
        folder = args.root.resolve() / LANG[args.lang]
        if not folder.is_dir():
            parser.error(f"找不到对应的语言目录 {folder}")
        if args.command == "index":
            sorted_index.record(folder, args.lang)
        else:
            classify_existing(folder, args.lang)
        return
    if args.pck_dir is None or args.output is None:
        parser.error("导出语音需要 --pck-dir 和 --output")
    if args.jobs < 1:
        parser.error("-j 必须为正整数")
    folder = args.pck_dir.resolve()
    folders = inputs(parser, folder, args.lang)
    output = args.output.resolve()
    for tool in ("vgmstream-cli.exe", "ffmpeg.exe"):
        if not (TOOLS / tool).is_file():
            parser.error(f"Missing {TOOLS / tool}")
    output.mkdir(parents=True, exist_ok=True)
    logfile = output / "sort.log"
    logging.basicConfig(
        filename=logfile,
        encoding="utf-8",
        level=logging.INFO,
        format="%(asctime)s %(levelname)s %(message)s",
    )
    print(f"进程 {args.jobs}，FLAC 12，日志 {logfile}", flush=True)
    logger.info(
        "开始 语言=%s 进程=%d 输入=%s FLAC=12", list(folders), args.jobs, folder
    )
    missing = 0
    with (
        tempfile.TemporaryDirectory(dir=output, prefix=".wem-") as work,
        Pool(args.jobs) as pool,
    ):
        for lang, packs in folders.items():
            routes = sorted_index.read_routes(lang)
            try:
                records = read_index(ROOT / "Indexs" / f"{lang}.xlsx")
                found = plan(packs, records, lang)
                missing += export(
                    found, output, records, pool, lang, Path(work), routes
                )
                sorted_index.record(output / LANG[lang], lang, initial=True)
            except Exception:
                logger.exception("%s 整理失败", lang)
                raise
    logger.info("完成，未匹配 %d 条", missing)
    print(f"完成，未匹配 {missing} 条，详见 *_missing.json。")


if __name__ == "__main__":
    main()
