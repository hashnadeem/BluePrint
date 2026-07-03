from app.config import get_settings

settings = get_settings()


def paginate_query(query, page: int = 1, page_size: int = None):
    page = max(1, page or 1)
    page_size = page_size or settings.pagination_default_page_size
    page_size = max(1, min(page_size, settings.pagination_max_page_size))

    total = query.count()
    items = query.limit(page_size).offset((page - 1) * page_size).all()

    meta = {
        "page": page,
        "page_size": page_size,
        "total_items": total,
        "total_pages": (total + page_size - 1) // page_size if page_size else 0,
    }
    return items, meta
