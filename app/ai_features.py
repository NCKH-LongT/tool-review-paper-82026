"""AI task policy and provider-reported usage, retained after manuscript deletion."""
import json
from datetime import timedelta

PRICE_DEFAULTS = {
    'system_review_cost': 10, 'personal_review_cost': 3,
    'system_improve_cost': 10, 'personal_improve_cost': 3,
    'system_response_cost': 10, 'personal_response_cost': 3,
}
AI_DEFAULTS = {**PRICE_DEFAULTS, 'assistance_context_mode': 'full'}
TASKS = {
    'improve': ('Gợi ý cải tiến bản thảo',
        'Suggest prioritized, evidence-grounded revisions to this manuscript. Include weaknesses, '
        'concrete before/after passage suggestions, methodological improvements, and a revision checklist. '
        'Distinguish edits that can be made now from experiments or verification still required.'),
    'response': ('Phân tích ý kiến reviewer',
        'Analyze each supplied reviewer comment against manuscript evidence. Explain which concerns are '
        'supported, uncertain, or misunderstandings; propose specific manuscript changes and draft a '
        'respectful point-by-point response. Never claim that experiments or revisions have already been done.'),
}
USAGE_FIELDS = ('input_tokens', 'output_tokens', 'thought_tokens', 'cached_tokens', 'tool_tokens', 'total_tokens')


def normalize_usage(usage):
    """Unknown counts stay NULL; cached tokens are a subset, not an additive total."""
    def get(name):
        value = usage.get(name) if isinstance(usage, dict) else getattr(usage, name, None)
        return value if type(value) is int and value >= 0 else None
    return {key: get('total_' + ('tool_use_tokens' if key == 'tool_tokens' else key))
            if key != 'total_tokens' else get('total_tokens') for key in USAGE_FIELDS}


class AIFeaturesMixin:
    def initialize_ai_features(self):
        with self.connect() as c:
            columns = {r['name'] for r in c.execute('PRAGMA table_info(reviews)')}
            for key, definition in {
                'task_kind': "TEXT NOT NULL DEFAULT 'review'",
                'user_input': "TEXT NOT NULL DEFAULT ''",
                'context_mode': "TEXT NOT NULL DEFAULT 'full'",
            }.items():
                if key not in columns:
                    c.execute(f'ALTER TABLE reviews ADD COLUMN {key} {definition}')
            if 'topic' not in {r['name'] for r in c.execute('PRAGMA table_info(papers)')}:
                c.execute("ALTER TABLE papers ADD COLUMN topic TEXT NOT NULL DEFAULT ''")
            # IDs intentionally have no cascading foreign keys: usage survives hard deletion.
            c.executescript('''CREATE TABLE IF NOT EXISTS ai_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT, review_id INTEGER NOT NULL,
                paper_id INTEGER NOT NULL, user_id INTEGER, task_kind TEXT NOT NULL,
                model TEXT NOT NULL, billing_mode TEXT NOT NULL, call_index INTEGER NOT NULL,
                input_tokens INTEGER, output_tokens INTEGER, thought_tokens INTEGER,
                cached_tokens INTEGER, tool_tokens INTEGER, total_tokens INTEGER,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(review_id,call_index));
                CREATE INDEX IF NOT EXISTS idx_ai_usage_user ON ai_usage(user_id);
                CREATE INDEX IF NOT EXISTS idx_ai_usage_paper ON ai_usage(paper_id);''')

    def ai_policy(self, c):
        values = dict(AI_DEFAULTS)
        for r in c.execute('SELECT key,value FROM settings'):
            if r['key'] in values:
                values[r['key']] = json.loads(r['value'])
        return values

    def record_ai_usage(self, review_id, call_index, usage):
        values = normalize_usage(usage)
        with self.connect() as c:
            job = c.execute('SELECT * FROM reviews WHERE id=?', (review_id,)).fetchone()
            if not job:
                raise LookupError('Không tìm thấy tác vụ để ghi token')
            c.execute('''INSERT INTO ai_usage(review_id,paper_id,user_id,task_kind,model,billing_mode,call_index,
                input_tokens,output_tokens,thought_tokens,cached_tokens,tool_tokens,total_tokens)
                VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?) ON CONFLICT(review_id,call_index) DO NOTHING''',
                (review_id, job['paper_id'], job['billing_user_id'], job['task_kind'], job['model'],
                 job['billing_mode'], call_index, *(values[k] for k in USAGE_FIELDS)))

    def ai_usage_report(self, user_id=None, paper_id=None, start=None, end=None, page=1, limit=25):
        terms, args = ['1'], []
        for key, value in (('user_id', user_id), ('paper_id', paper_id)):
            if value is not None:
                terms.append(f'a.{key}=?'); args.append(value)
        if start:
            terms += ['datetime(a.created_at)>=?', 'datetime(a.created_at)<?']
            args += [str(start), str(end + timedelta(days=1))]
        clause = ' AND '.join(terms)
        sums = ','.join(f'COALESCE(SUM(a.{k}),0) {k}' for k in USAGE_FIELDS)
        with self.connect() as c:
            c.execute('BEGIN')
            summary = dict(c.execute(f'''SELECT COUNT(*) calls,
                COALESCE(SUM(a.total_tokens IS NULL),0) unknown_calls,{sums}
                FROM ai_usage a WHERE {clause}''', args).fetchone())
            items = [dict(r) for r in c.execute(f'''SELECT a.*,u.email,p.title FROM ai_usage a
                LEFT JOIN users u ON u.id=a.user_id LEFT JOIN papers p ON p.id=a.paper_id
                WHERE {clause} ORDER BY a.id DESC LIMIT ? OFFSET ?''', [*args, limit, (page-1)*limit])]
            # Includes legacy jobs that have no provider telemetry, never fabricated as zero usage.
            job_terms, job_args = ['1'], []
            for key, value in (('billing_user_id', user_id), ('paper_id', paper_id)):
                if value is not None:
                    job_terms.append(f'r.{key}=?'); job_args.append(value)
            if start:
                job_terms += ['datetime(r.created_at)>=?', 'datetime(r.created_at)<?']
                job_args += [str(start), str(end + timedelta(days=1))]
            summary['jobs_without_usage'] = c.execute(f'''SELECT COUNT(*) FROM reviews r WHERE
                {' AND '.join(job_terms)} AND NOT EXISTS(SELECT 1 FROM ai_usage a WHERE a.review_id=r.id)''', job_args).fetchone()[0]
        return {'summary': summary, 'items': items, 'total': summary['calls'], 'page': page, 'limit': limit}
