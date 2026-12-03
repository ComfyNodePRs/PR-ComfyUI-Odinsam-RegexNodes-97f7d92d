"""正则节点：匹配 / 提取 / 替换共用一个节点，输出口类型随操作变化。"""

from __future__ import annotations

import re
from typing import Any

from .kit_bridge import embed_kit_config

OP_MATCH = "匹配"
OP_EXTRACT = "提取"
OP_REPLACE = "替换"
_OPERATIONS = [OP_MATCH, OP_EXTRACT, OP_REPLACE]

# 标签交给 KIT。替换框显隐也交给 KIT。
# 输出口类型切换不放进 KIT：countSync 只能增减同类型口，变不了 BOOLEAN / STRING / 列表。
_KIT_CONFIG: dict[str, Any] = {
    "version": 1,
    "labels": {
        "模式": "模式",
        "string": "字符串",
        "正则表达式": "正则表达式",
        "替换内容": "替换内容",
        "count": "替换次数",
        "case_insensitive": "忽略大小写",
        "多行模式": "多行模式",
        "点号匹配换行": "点号匹配换行",
        "result": "结果",
        "yes": "真",
        "no": "假",
        "text": "字符串",
        "texts": "字符串列表",
    },
    "sections": [],
    "visibility": [
        {
            "watch": "模式",
            "equals": [OP_REPLACE],
            "showWidgets": ["替换内容", "count"],
        }
    ],
}

_DESC_TEXT = (
    "正则：模式放在最上方，默认提取。"
    "匹配输出两个布尔口：真、假。命中时真为 true、假为 false；未命中时相反。"
    "提取把每一次整段匹配放进字符串列表。替换输出替换后的整段文本。"
    "只有选择替换时才显示替换内容和替换次数。"
    "提取不做「第一个 / 所有、匹配项 / 匹配组」四种模式，列表项是整段匹配（含括号外的文字）。"
    "非法正则不中断队列：真为 false、假为 true，提取为空列表，替换为空字符串。"
    "安装 OdinSamKit 后显示中文标签，并按模式隐藏替换框。"
)


def _flags(case_insensitive: bool, multiline: bool, dotall: bool) -> int:
    flags = 0
    if case_insensitive:
        flags |= re.IGNORECASE
    if multiline:
        flags |= re.MULTILINE
    if dotall:
        flags |= re.DOTALL
    return flags


def _full_matches(text: str, pattern: str, flags: int) -> list[str]:
    """每一次整段匹配（group 0）各占一项。"""
    return [match.group(0) for match in re.finditer(pattern, text, flags)]


class OdinSamRegex:
    """匹配、提取、替换三个动作合成一个节点。"""

    CATEGORY = "OdinSam/Regex"
    # 第一个口随模式变成布尔或字符串。第二个口只在匹配时露出，固定是布尔「假」。
    RETURN_TYPES = ("BOOLEAN,STRING", "BOOLEAN")
    RETURN_NAMES = ("result", "miss")
    # 默认都不是列表。提取时把第一个口改成列表，执行器会在函数返回后读取实例属性。
    OUTPUT_IS_LIST = (False, False)
    FUNCTION = "run"
    DESCRIPTION = embed_kit_config(_DESC_TEXT, _KIT_CONFIG)

    @classmethod
    def INPUT_TYPES(cls):
        return {
            "required": {
                "模式": (
                    _OPERATIONS,
                    {
                        "default": OP_EXTRACT,
                        "tooltip": "放在最上方。匹配输出真/假；提取输出字符串列表；替换输出字符串。",
                    },
                ),
                "string": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": True,
                        "tooltip": "要处理的文本。",
                    },
                ),
                "正则表达式": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": True,
                        "tooltip": "Python 正则表达式。匹配、提取、替换都用这一框。",
                    },
                ),
                "替换内容": (
                    "STRING",
                    {
                        "default": "",
                        "multiline": True,
                        "tooltip": "仅模式为替换时出现。用来替换匹配到的内容，支持 \\1 这类分组回引。",
                    },
                ),
                "count": (
                    "INT",
                    {
                        "default": 0,
                        "min": 0,
                        "max": 100,
                        "step": 1,
                        "tooltip": "仅替换时使用。0 表示全部替换，1 表示只替换第一处。",
                    },
                ),
                "case_insensitive": (
                    "BOOLEAN",
                    {
                        "default": True,
                        "advanced": True,
                        "tooltip": "忽略大小写。",
                    },
                ),
                "多行模式": (
                    "BOOLEAN",
                    {
                        "default": False,
                        "advanced": True,
                        "tooltip": "让 ^ 和 $ 匹配每一行的开头和结尾。",
                    },
                ),
                "点号匹配换行": (
                    "BOOLEAN",
                    {
                        "default": False,
                        "advanced": True,
                        "tooltip": "让点号 . 可以匹配换行。",
                    },
                ),
            }
        }

    def run(
        self,
        string: str,
        正则表达式: str,
        模式: str,
        替换内容: str = "",
        count: int = 0,
        case_insensitive: bool = True,
        多行模式: bool = False,
        点号匹配换行: bool = False,
    ):
        flags = _flags(case_insensitive, 多行模式, 点号匹配换行)
        text = "" if string is None else str(string)
        expr = "" if 正则表达式 is None else str(正则表达式)
        try:
            if 模式 == OP_EXTRACT:
                # execution.merge_result_data 在函数返回后读实例上的 OUTPUT_IS_LIST。
                self.OUTPUT_IS_LIST = (True, False)
                return (_full_matches(text, expr, flags), False)
            self.OUTPUT_IS_LIST = (False, False)
            if 模式 == OP_REPLACE:
                replaced = re.sub(
                    expr,
                    "" if 替换内容 is None else str(替换内容),
                    text,
                    count=max(0, int(count or 0)),
                    flags=flags,
                )
                return (replaced, False)
            matched = re.search(expr, text, flags) is not None
            return (matched, not matched)
        except re.error:
            if 模式 == OP_EXTRACT:
                self.OUTPUT_IS_LIST = (True, False)
                return ([], False)
            self.OUTPUT_IS_LIST = (False, False)
            if 模式 == OP_REPLACE:
                return ("", False)
            return (False, True)


NODE_CLASS_MAPPINGS = {
    "OdinSamRegex": OdinSamRegex,
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "OdinSamRegex": "正则表达式 (OdinSam)",
}
