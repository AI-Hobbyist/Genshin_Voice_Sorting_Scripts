"""Record manual speaker choices and classify already exported audio pairs."""

from pathlib import Path

from tqdm import tqdm

from . import index_xlsx

ROUTES = Path(__file__).resolve().parents[1] / "Data" / "Sorted.xlsx"


def add_commands(parser, languages, normalize=None):
    commands = parser.add_subparsers(dest="command")
    for name, help_text in (
        ("classify", "按规则将角色目录中的音频与台本分到子目录"),
        ("index", "记录当前语言下的角色和子目录，保留未扫描到的旧记录"),
    ):
        command = commands.add_parser(name, help=help_text, description=help_text)
        command.add_argument("--root", type=Path, required=True, help="导出根目录")
        command.add_argument("--lang", type=normalize, choices=languages, required=True)


def read_routes():
    return index_xlsx.read_routes(ROUTES) if ROUTES.exists() else {}


ALIASES = {"公子", "「公子」"}


def canonical_speaker(name):
    return "达达利亚" if name in ALIASES else name


def record(folder, *, initial=False, routes=None):
    """Only an explicit index command can revise previously saved choices."""
    marker = folder / ".sorted-indexed"
    if initial and (marker.exists() or not folder.is_dir()):
        return
    found = {}
    conflicts = set()
    for lab in folder.glob("*/**/*.lab"):
        if not lab.is_file():
            continue
        relative = lab.parent.relative_to(folder)
        route = Path(
            canonical_speaker(relative.parts[0]), *relative.parts[1:]
        ).as_posix()
        if lab.name in found and found[lab.name] != route:
            conflicts.add(lab.name)
        found[lab.name] = route
    if not found:
        if initial:
            return
        raise ValueError(f"未找到角色目录下的 LAB 文件 {folder}")
    if routes is None:
        routes = read_routes()
    added = updated = 0
    for name, route in sorted(found.items()):
        if name in conflicts:
            print(f"跳过目录冲突的同名台本 {name}")
            continue
        if name not in routes:
            added += 1
        elif initial or routes[name] == route:
            continue
        else:
            updated += 1
        routes[name] = route
    if added or updated:
        index_xlsx.write_routes(ROUTES, routes)
    marker.touch()
    print(
        f"{folder.name} 整理索引新增 {added}，更新 {updated}，重名跳过 {len(conflicts)}，共 {len(routes)} 条，保存到 {ROUTES}"
    )


def routed_stem(stem, key, routes):
    """Keep the exported disambiguation suffix after a manual speaker change."""
    if key and f"{stem}__{key}.lab" in routes:
        return f"{stem}__{key}"
    return stem


def classify(folder, group_for):
    """Classify loose pairs and consolidate existing Tartaglia folders."""
    labs = set(folder.glob("*/*.lab"))
    for alias in ALIASES:
        labs.update((folder / alias).rglob("*.lab"))
    moved = skipped = 0
    for lab in tqdm(sorted(labs), desc="按规则分子目录", unit="条"):
        relative = lab.parent.relative_to(folder)
        speaker = canonical_speaker(relative.parts[0])
        if len(relative.parts) == 1:
            dest = folder / speaker / group_for(lab)
        else:
            dest = folder / speaker / Path(*relative.parts[1:])
        if dest == lab.parent:
            continue
        audio = [lab.with_suffix(ext) for ext in (".flac", ".wav")]
        sources = [path for path in audio if path.is_file()]
        if len(sources) != 1 or any((dest / p.name).exists() for p in [lab, *audio]):
            tqdm.write(f"跳过缺少唯一音频或目标已存在的台本 {lab}")
            skipped += 1
            continue
        dest.mkdir(parents=True, exist_ok=True)
        sound = sources[0]
        target = sound.rename(dest / sound.name)
        try:
            lab.rename(dest / lab.name)
        except OSError:
            target.rename(sound)
            raise
        moved += 1
    print(f"{folder.name} 扫描 {len(labs)}，移动 {moved} 对，异常跳过 {skipped} 对")
