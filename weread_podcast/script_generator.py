"""Generate podcast scripts from highlights."""
from datetime import datetime
from .highlight_manager import Highlight


def generate_script(highlights: list[Highlight], group_name: str = "") -> str:
    """Generate a podcast-style script from highlights."""
    lines = []
    title = group_name or "微信读书笔记"
    date_str = datetime.now().strftime("%Y年%m月%d日")

    lines.append(f"欢迎收听今日读书笔记。今天是{date_str}，")
    if group_name:
        lines.append(f"今天整理了《{title}》的精彩划线。")
    else:
        lines.append(f"今天共整理了{len(highlights)}条精彩划线。")
    lines.append("")

    # Group by book if mixed
    books: dict[str, list[Highlight]] = {}
    for h in highlights:
        books.setdefault(h.book_title, []).append(h)

    for book_title, book_highlights in books.items():
        if len(books) > 1:
            lines.append(f"接下来是《{book_title}》中的划线。")
            lines.append("")
        for i, h in enumerate(book_highlights, 1):
            lines.append(f"第{i}条。")
            lines.append(h.text)
            if h.type == "review":
                lines.append("这是当时写下的思考。")
            lines.append("")

    lines.append("今天的读书笔记就到这里。")
    lines.append("如果你也有在微信读书做笔记的习惯，不妨试试把这些划线转换成音频，")
    lines.append("在通勤或散步时回顾，会有不一样的收获。明天见！")

    return "\n".join(lines)
