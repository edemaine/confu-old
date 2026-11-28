import os
import cPickle as pickle
from bsddb3 import db
import IndentForm

db_extension = '.db'

class EventDB:
  def __init__ (self, source):
    self.source = source
    self.env = db.DBEnv ()
    if not os.path.isdir (self.source + db_extension):
      os.mkdir (self.source + db_extension)
    self.env.open (self.source + db_extension,
      db.DB_CREATE | db.DB_INIT_LOCK | db.DB_INIT_LOG | db.DB_INIT_MPOOL |
      db.DB_INIT_TXN | db.DB_RECOVER | db.DB_THREAD)
    self.by_acronym = db.DB (self.env)
    self.by_acronym.open ('by_acronym', None, db.DB_HASH,
                          db.DB_AUTO_COMMIT | db.DB_CREATE | db.DB_THREAD)
  def close (self):
    for database in [self.by_acronym]:
      database.close ()
    self.env.close ()

  def populate (self):
    txn = self.env.txn_begin ()
    for database in [self.by_acronym]:
      database.truncate (txn)
    events = IndentForm.indent_cached_parse_file (self.source)
    for event in events:
      self.by_acronym.put (event['acronym'], pickle.dumps (event), txn)
    txn.commit ()

  def find_acronym (self, acronym):
    return pickle.loads (self.by_acronym.get (acronym))

def main ():
  import time
  filename = IndentForm.default_indent_filename
  begin = time.time ()
  db = EventDB (filename)
  db.populate ()
  db.close ()
  end = time.time ()
  print 'populate', end - begin
  begin = time.time ()
  db = EventDB (filename)
  end = time.time ()
  print 'init', end - begin
  begin = time.time ()
  count = 0
  for acronym in [event['acronym'] for event in
                  IndentForm.indent_cached_parse_file (filename)]:
    db.find_acronym (acronym)
    count += 1
  end = time.time ()
  print 'read', (end - begin) / count

if __name__ == '__main__': main ()
