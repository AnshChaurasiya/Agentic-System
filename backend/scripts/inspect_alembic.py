from alembic.config import Config
from alembic.script import ScriptDirectory
cfg = Config('alembic.ini')
sd = ScriptDirectory.from_config(cfg)
print('sd object repr:', sd)
print('revisions via walk_revisions:')
for rev in sd.walk_revisions():
    print('-', rev.revision, repr(rev.doc)[:80])
try:
    r = sd.get_revision('001_initial_users')
    print('get_revision returned:', r)
except Exception as e:
    print('get_revision error:', e)

# show files in versions directory
import os
curdir = os.path.join(os.path.dirname(__file__), '..', 'alembic', 'versions')
print('versions dir:', os.path.abspath(curdir))
print('files:', os.listdir(os.path.abspath(curdir)))
