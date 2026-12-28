"""Turn AI job failures into a safe user message plus one useful log line."""
import json
import re
import traceback

from app.ai_features import normalize_usage
from app.review_log import step

USER_MESSAGES = {
    'key': 'Gemini không chấp nhận API key đang dùng (key sai, bị khóa hoặc thiếu quyền). Hãy thay key rồi chạy lại.',
    'quota': 'Gemini báo hết hạn mức hoặc hết số dư của API key. Kiểm tra billing/quota trong Google AI Studio.',
    'model': 'Model Gemini đang cấu hình không tồn tại hoặc key không được dùng. Quản trị viên cần kiểm tra tên model.',
    'request': 'Gemini từ chối yêu cầu review (400). Quản trị viên xem log máy chủ để biết chi tiết.',
    'timeout': 'Gemini trả lời quá thời gian cho phép. Hãy thử lại.',
    'service': 'Không kết nối được Gemini hoặc dịch vụ đang quá tải. Hãy thử lại sau ít phút.',
    'output': 'Gemini trả về kết quả không đúng cấu trúc phiếu review. Hãy thử lại.',
    'file': 'Không đọc được file PDF của bài báo. Hãy kiểm tra hoặc upload lại file.',
    'internal': 'Máy chủ gặp lỗi khi xử lý review. Quản trị viên xem log máy chủ để biết chi tiết.',
}
KEY_PATTERN = re.compile(r'AIza[\w-]{10,}|AQ\.[\w.-]{10,}')


class AIRequestError(RuntimeError):
    """A failed Gemini call. `detail` is for the server log only, never for users."""

    def __init__(self, code, status, detail):
        super().__init__(f'Gemini request failed: {code}')
        self.code, self.status, self.detail = code, status, detail


class AIOutputError(ValueError):
    """Gemini answered, but not with a usable review."""


def call_gemini(client, **request):
    schema = (request.get('response_format') or {}).get('schema')
    sizes = dict(model=request.get('model'), input_chars=len(request.get('input') or ''),
                 instruction_chars=len(request.get('system_instruction') or ''),
                 schema_chars=len(json.dumps(schema)) if schema else 0)
    with step('gemini', **sizes) as found:
        interaction = _create(client, request, found)
        found.update(status=getattr(interaction, 'status', None), served_by=getattr(interaction, 'model', None),
                     **normalize_usage(getattr(interaction, 'usage', None)))
        return interaction


def _create(client, request, found):
    try:
        return client.interactions.create(**request)
    except Exception as exc:
        status = getattr(exc, 'status_code', None)
        message = str(exc)
        if status in {401, 403} or 'api key' in message.lower() or 'api_key' in message.lower():
            code = 'key'
        elif status in {402, 429}:
            code = 'quota'
        elif status == 404:
            code = 'model'
        elif isinstance(status, int) and 400 <= status < 500 and status != 408:
            code = 'request'
        elif status == 408 or 'timeout' in type(exc).__name__.lower():
            code = 'timeout'
        elif isinstance(status, int) or 'connect' in type(exc).__name__.lower():
            code = 'service'
        else:
            raise  # A bug on our side, not a Gemini answer: keep its own type.
        found.update(code=code, http=status)
        # Without an HTTP error the message may quote the answer itself, so keep only its type.
        quotable = not isinstance(status, int) or status >= 400
        raise AIRequestError(code, status, type(exc).__name__ + (f': {message}' if quotable else '')) from exc


def error_code(exc):
    if isinstance(exc, AIRequestError):
        return exc.code
    if isinstance(exc, AIOutputError):
        return 'output'
    if type(exc).__module__.startswith('pypdf') or getattr(exc, 'status_code', None) == 404:
        return 'file'
    return 'internal'


def user_message(exc):
    code = error_code(exc)
    return f'{USER_MESSAGES[code]} Credit đã được hoàn. [{code}]'


def log_detail(exc, *secrets):
    """Only Gemini's own error text is logged; other messages may quote user data."""
    if isinstance(exc, AIRequestError):
        text = f'status={exc.status} {exc.detail}'
        for secret in secrets:
            if secret:
                text = text.replace(secret, '[key]')
        return KEY_PATTERN.sub('[key]', text)[:600]
    frames = traceback.extract_tb(exc.__traceback__)
    where = next((f for f in reversed(frames) if '/app/' in f.filename.replace('\\', '/')), frames[-1] if frames else None)
    reason = f': {exc}' if isinstance(exc, AIOutputError) else ''
    return f'{type(exc).__name__}{reason}' + (f' at {where.name}:{where.lineno}' if where else '')
