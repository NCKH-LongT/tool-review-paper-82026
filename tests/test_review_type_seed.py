"""Upgrade safety for the built-in applied-journal review."""
from app.db import Database
from app.reviewer import build_review_request


def test_seed_preserves_custom_ids_and_admin_changes(tmp_path):
    db = Database(tmp_path / 'review.db')
    # Simulate an older deployment with an administrator-owned ID 2.
    from app.db import SCHEMA
    from app.review_types import REVIEW_TYPES_SCHEMA
    with db.connect() as c:
        c.executescript(SCHEMA + REVIEW_TYPES_SCHEMA)
        c.execute("INSERT INTO review_types(id,name,instructions,output_format) VALUES(2,'Custom','Keep me','markdown')")
    db.initialize_accounts()
    db.initialize()
    types = db.list_review_types(admin=True)
    seeded = next(t for t in types if 'định hướng Q4' in t['name'])
    assert seeded['id'] != 2
    assert db.review_type(2)['instructions'] == 'Keep me'
    assert seeded['output_format'] == 'markdown'
    with db.connect() as c:
        c.execute('UPDATE review_types SET instructions=?,active=0,revision=2 WHERE id=?', ('Admin edited', seeded['id']))
    db.initialize()
    assert db.review_type(seeded['id'])['instructions'] == 'Admin edited'
    assert db.review_type(seeded['id'])['revision'] == 2
    assert seeded['id'] not in [t['id'] for t in db.list_review_types()]
    assert len(db.list_review_types(admin=True)) == len(types)


def test_builtin_instructions_reach_custom_review_request(tmp_path, monkeypatch):
    db = Database(tmp_path / 'review.db')
    db.initialize()
    template = next(t for t in db.list_review_types(admin=True) if t['output_format'] == 'markdown')
    monkeypatch.setattr('app.reviewer.extract_pdf', lambda _: ({'filename': 'paper.pdf'}, '[Page 1] Full evidence'))
    instructions, manuscript = build_review_request(tmp_path / 'paper.pdf', 'balanced', {
        'review_instructions': template['instructions'], 'output_format': template['output_format']})
    assert template['instructions'] in instructions
    assert 'P11' in instructions and 'R1' in instructions and 'A4' in instructions
    assert '101' in instructions and '/17' in instructions
    assert 'Do not impose conference scores' in instructions
    assert '[Page 1] Full evidence' in manuscript
