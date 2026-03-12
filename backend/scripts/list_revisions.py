from alembic.config import Config
from alembic.script import ScriptDirectory
cfg = Config('alembic.ini')
sd = ScriptDirectory.from_config(cfg)
print('script base:', sd)
print('revisions:')
for rev in sd.walk_revisions():
    print('-', rev.revision, rev.doc)
