"""One line per step of a review job, written to stdout so `docker logs` shows it.

Log only ids, counts, durations and status names here. Never log keys, manuscript
or reviewer text, model answers, names or emails.
"""
import logging
import sys
import time
from contextlib import contextmanager
from contextvars import ContextVar

from starlette.exceptions import HTTPException

LOG = logging.getLogger('app.review')
current_review = ContextVar('current_review', default='-')


def configure_logging():
    """Uvicorn sets up only its own loggers, so without this INFO lines from `app` are dropped."""
    logger = logging.getLogger('app')
    logger.setLevel(logging.INFO)
    if not logger.handlers:
        handler = logging.StreamHandler(sys.stdout)
        handler.setFormatter(logging.Formatter('%(asctime)s %(levelname)s %(name)s %(message)s'))
        logger.addHandler(handler)


def event(name, **fields):
    LOG.info('review=%s step=%s%s', current_review.get(), name,
             ''.join(f' {key}={value}' for key, value in fields.items()))


@contextmanager
def step(name, **fields):
    """Logs the start and the end, so a job that hangs or is killed still shows where it was."""
    event(name, state='start', **fields)
    started, found = time.monotonic(), {}
    try:
        yield found
    except Exception as exc:
        event(name, state='failed', seconds=f'{time.monotonic() - started:.1f}', error=type(exc).__name__, **found)
        raise
    event(name, state='done', seconds=f'{time.monotonic() - started:.1f}', **found)


@contextmanager
def log_rejection(**request):
    """A review refused before it starts leaves no job behind, so record why it was refused."""
    try:
        yield
    except HTTPException as exc:
        LOG.warning('Review request refused status=%s reason=%s%s', exc.status_code, exc.detail,
                    ''.join(f' {key}={value!r:.40}' for key, value in request.items()))
        raise
