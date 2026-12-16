"""
Legacy Block Template Utils Stub (`ws_includes/block_template_utils.py`).
"""

from typing import Any, Optional


def get_block_template(template_id: str, template_type: str = "wp_template") -> Optional[dict[str, Any]]:
    return None


def get_block_templates(query: dict[str, Any] | None = None, template_type: str = "wp_template") -> list[dict[str, Any]]:
    return []
