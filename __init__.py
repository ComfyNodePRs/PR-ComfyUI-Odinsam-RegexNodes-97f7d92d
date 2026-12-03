"""ComfyUI RegexNodes — 匹配 / 提取 / 替换合一。"""

from .nodes import NODE_CLASS_MAPPINGS, NODE_DISPLAY_NAME_MAPPINGS

# 输出口类型随操作切换：web/regex_node.js
# 替换框显隐与中文标签：DESCRIPTION 内的 OdinSamKit 配置
WEB_DIRECTORY = "./web"

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
