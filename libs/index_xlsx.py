"""Read and write the single-sheet XLSX files shared by the voice tools."""

from pathlib import Path
from tempfile import NamedTemporaryFile

from openpyxl import Workbook, load_workbook
from openpyxl.cell import WriteOnlyCell
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

VOICE_HEADER = ("语音键", "角色", "语音路径", "语音文本")
BATTLE_HEADER = (*VOICE_HEADER, "是否为战斗语音")
ROUTE_HEADER = ("台本文件名", "相对目录")


def _validate(row, header, location):
    if len(row) != len(header) or not row[0]:
        raise ValueError(f"{location} 缺少主键或列数不符")
    if header == BATTLE_HEADER and not isinstance(row[-1], bool):
        raise ValueError(f"{location} 战斗标记必须为布尔值")
    if header == ROUTE_HEADER and not row[1]:
        raise ValueError(f"{location} 相对目录不能为空")
    for value in row[:-1] if header == BATTLE_HEADER else row:
        if not isinstance(value, str) or len(value) > 32767:
            raise ValueError(f"{location} 必须是长度不超过 32767 的文本")


def _read(path, header):
    book = load_workbook(path, read_only=True, keep_links=False)
    try:
        if len(book.worksheets) != 1:
            raise ValueError(f"{path} 应只包含一张索引表")
        rows = iter(book.worksheets[0].rows)
        if tuple(cell.value for cell in next(rows, ())) != header:
            raise ValueError(f"{path} 表头应为 {header}")
        seen = set()
        for number, cells in enumerate(rows, 2):
            if any(cell.data_type in {"f", "e"} for cell in cells):
                raise ValueError(f"{path} 第 {number} 行含公式或错误值")
            row = tuple(cell.value if cell.value is not None else "" for cell in cells)
            _validate(row, header, f"{path} 第 {number} 行")
            if row[0] in seen:
                raise ValueError(f"{path} 第 {number} 行主键重复 {row[0]}")
            seen.add(row[0])
            yield row
    finally:
        book.close()


def read_voices(path, *, battle=False):
    header = BATTLE_HEADER if battle else VOICE_HEADER
    fields = ("name", "path", "text", "battle") if battle else ("name", "path", "text")
    return {row[0]: dict(zip(fields, row[1:])) for row in _read(path, header)}


def read_routes(path):
    return dict(_read(path, ROUTE_HEADER))


def _write(path, header, rows, *, expected_mtime=None):
    path = Path(path)
    if path.suffix.lower() != ".xlsx":
        raise ValueError(f"索引文件必须为 XLSX {path}")
    path.parent.mkdir(parents=True, exist_ok=True)
    book = Workbook(write_only=True)
    is_route = header == ROUTE_HEADER
    sheet = book.create_sheet("整理索引" if is_route else "语音索引")
    sheet.freeze_panes = "A2"
    sheet.sheet_view.showGridLines = False
    widths = (
        (86, 50)
        if is_route
        else (44 if header == BATTLE_HEADER else 24, 24, 70, 96, 22)
    )
    labels = []
    for i, title in enumerate(header, 1):
        sheet.column_dimensions[get_column_letter(i)].width = widths[i - 1]
        cell = WriteOnlyCell(sheet, title)
        cell.font = Font(name="Helvetica Neue", size=10, bold=True, color="233B50")
        cell.fill = PatternFill("solid", fgColor="F2F2F2")
        cell.alignment = Alignment(horizontal="center", vertical="center")
        labels.append(cell)
    sheet.append(labels)
    last = 1
    for last, row in enumerate(rows, 2):
        _validate(row, header, f"{path} 第 {last} 行")
        values = []
        for value in row:
            cell = WriteOnlyCell(sheet, value)
            if isinstance(value, str):
                # IDs, leading zeroes and lines beginning with '=' are literal text.
                cell.data_type = "s"
            values.append(cell)
        sheet.append(values)
    sheet.auto_filter.ref = f"A1:{get_column_letter(len(header))}{last}"
    with NamedTemporaryFile(dir=path.parent, suffix=".xlsx", delete=False) as tmp:
        staged = Path(tmp.name)
    try:
        book.save(staged)
        if expected_mtime is not None:
            if path.stat().st_mtime_ns != expected_mtime:
                raise ValueError(f"整理索引已被修改，请重新执行 index {path}")
            staged.replace(path)
        elif header == ROUTE_HEADER:
            # Publish atomically without replacing another language's workbook.
            path.hardlink_to(staged)
        else:
            staged.replace(path)
    finally:
        staged.unlink(missing_ok=True)


def write_voices(path, records, *, battle=False):
    fields = ("name", "path", "text", "battle") if battle else ("name", "path", "text")
    rows = ((key, *(row[field] for field in fields)) for key, row in records.items())
    _write(path, BATTLE_HEADER if battle else VOICE_HEADER, rows)


def write_routes(path, routes, *, expected_mtime=None):
    _write(path, ROUTE_HEADER, routes.items(), expected_mtime=expected_mtime)
