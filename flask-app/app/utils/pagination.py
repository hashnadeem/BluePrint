from flask import current_app


def paginate_query(query, request_args):
    """Applies pagination to a SQLAlchemy query based on ?page and ?page_size query params.

    Returns (items, meta_dict).
    """
    default_size = current_app.config["PAGINATION_DEFAULT_PAGE_SIZE"]
    max_size = current_app.config["PAGINATION_MAX_PAGE_SIZE"]

    try:
        page = max(1, int(request_args.get("page", 1)))
    except ValueError:
        page = 1
    try:
        page_size = int(request_args.get("page_size", default_size))
    except ValueError:
        page_size = default_size
    page_size = max(1, min(page_size, max_size))

    total = query.count()
    items = query.limit(page_size).offset((page - 1) * page_size).all()

    meta = {
        "page": page,
        "page_size": page_size,
        "total_items": total,
        "total_pages": (total + page_size - 1) // page_size if page_size else 0,
    }
    return items, meta
