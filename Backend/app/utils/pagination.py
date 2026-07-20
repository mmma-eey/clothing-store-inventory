"""
分页辅助

用法:
    paginate(query, page=1, per_page=20) -> (items, meta)
"""

from typing import Tuple, List
from dataclasses import dataclass

DEFAULT_PAGE = 1
DEFAULT_PER_PAGE = 20
MAX_PER_PAGE = 100


@dataclass
class PaginationMeta:
    """分页元信息"""

    page: int
    per_page: int
    total: int
    total_pages: int
    has_prev: bool
    has_next: bool

    def to_dict(self) -> dict:
        return {
            "page": self.page,
            "per_page": self.per_page,
            "total": self.total,
            "total_pages": self.total_pages,
        }


def paginate(query, page: int = DEFAULT_PAGE, per_page: int = DEFAULT_PER_PAGE) -> Tuple[List, PaginationMeta]:
    """
    对 SQLAlchemy query 对象执行分页，返回 (items, meta)。
    """
    page = max(1, page)
    per_page = min(max(1, per_page), MAX_PER_PAGE)

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    meta = PaginationMeta(
        page=pagination.page,
        per_page=pagination.per_page,
        total=pagination.total,
        total_pages=pagination.pages,
        has_prev=pagination.has_prev,
        has_next=pagination.has_next,
    )

    return pagination.items, meta
