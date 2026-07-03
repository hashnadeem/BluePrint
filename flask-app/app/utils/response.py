from flask import jsonify


def success_response(data=None, message="OK", status_code=200, meta=None):
    payload = {"success": True, "message": message, "data": data}
    if meta is not None:
        payload["meta"] = meta
    return jsonify(payload), status_code


def error_response(message, status_code=400, errors=None):
    payload = {"success": False, "message": message, "errors": errors}
    return jsonify(payload), status_code
