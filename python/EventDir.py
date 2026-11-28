import os, re
import Event, EventList, VersionedEvent, YAMLForm
import pydb.locking, pydb.SimpleDataStore

default_dir = '/afs/csail.mit.edu/u/e/edemaine/Projects/Events/data/events.dir'

if not hasattr (__builtins__, 'any'):
  def any (L):
    for x in L:
      if x:
        return True
    return False

class SimultaneousEditException (Exception): pass
class ReadonlyException (Exception): pass

escape_filename_re = r'[/\%]'
escape_filename_rec = re.compile (escape_filename_re)
def escape_filename_sub (x):
  return '%%%02x' % ord (x.group ())
def escape_filename (x):
  return escape_filename_rec.sub (escape_filename_sub, x)

class EventDataStore (pydb.SimpleDataStore.YAMLDataStore):
  def default_initial_value (self):
    return EventList.EventList ()
  def _load (self):
    self.data = YAMLForm.parse_file (self.file)
  def _save (self):
    y = YAMLForm.format_eventlist (self.data)
    pydb.SimpleDataStore.safe_save (self.file, y)

class EventDir:
  dir_chmod = 0644
  index_filename = '00index'
  index_chmod = 0644
  old_extension = '.old'
  current_extension = '.cur'
  new_extension = '.new'
  subfile_chmod = 0644

  def __init__ (self, dir, readonly = True):
    self.dir = dir
    if not os.path.isdir (dir):
      os.mkdir (dir, self.dir_chmod)
    os.chmod (dir, self.dir_chmod)
    self.index = pydb.SimpleDataStore.YAMLDataStore (
      os.path.join (self.dir, self.index_filename), readonly, {},
      self.index_chmod)
  def close (self):
    self.index.close ()

  def filename_for_subfile (self, category, acronym_base, extension):
    category = escape_filename (category)
    acronym_base = escape_filename (acronym_base)
    return os.path.join (self.dir, category, acronym_base) + extension
  def open_subfile (self, category, acronym_base, extension, readonly):
    filename = self.filename_for_subfile (category, acronym_base, extension)
    return EventDataStore (filename, readonly, chmod = self.subfile_chmod)

  ## xxx add rebuild_current (which could be called before rebuild_index)
  def rebuild_index (self):
    assert self.index.readonly == False
    self.index.data = {}
    for category in os.listdir (self.dir):
      #if category == self.index_filename: continue
      catdir = os.path.join (self.dir, category)
      if not os.path.isdir (catdir): continue
      for base in os.listdir (catdir):
        curr = self.open_subfile (category, base, self.current_extension,
                                  readonly = True)
        info = {
          'acronym': curr.data[-1].get ('acronym'),
          'version': curr.data[-1].get ('version'),
          'title': curr.data[-1].get ('title'),
          'categories': curr.data[-1].categories (),
          'new versions': sum (event.get ('new versions', 0)
                               for event in curr.data)
        }
        for category in info['categories']:
          if category not in self.index.data:
            self.index.data[category] = {}
        base = Event.acronym_base (info['acronym'])
        self.index.data[info['categories'][0]][base] = info
        for category in info['categories'][1:]:
          self.index.data[category][base] = {'link': info['categories'][0]}
        curr.close ()
    self.index.save ()

  def index_lookup (self, category, acronym_base, default = None):
    return self.index.data.get (category, {}).get (acronym_base, default)
  def list_acronym_bases_with_primary_category (self):
    for category, events in self.index.data.items ():
      for base, event in events.items ():
        if 'link' not in event:
          yield category, base
  def list_acronym_bases_with_categories (self):
    for category, events in self.index.data.items ():
      for base, event in events.items ():
        if 'link' not in event:
          yield event['categories'], base

  def find_events_with_acronym_base (self, category, acronym_base, extension = None):
    if extension is None: extension = self.current_extension
    ds = self.open_subfile (category, acronym_base, extension, readonly = True)
    ds.close ()
    return ds.data
  def find_event_with_acronym (self, category, acronym, extension = None, default = None):
    if extension is None: extension = self.current_extension
    ds = self.open_subfile (category, acronym, extension, readonly = True)
    try:
      try:
        return ds.data.find_acronym (acronym).next ()
      except StopIteration:
        return default
    finally:
      ds.close ()

  def event_changed (self, acronym_base, curr, new, prev = None):
    assert self.index.readonly == False
    if prev is not None:
      for prevcategory in prev['categories']:
        del self.index[prevcategory][acronym_base]
    if curr.data:
      ## Assume last entry is the latest
      #assert curr == curr.sorted ()
      currversion = curr.data[-1]
      info = {
        'acronym': currversion.get ('acronym'),
        'version': currversion.get ('version'),
        'title': currversion.get ('title'),
        'categories': currversion.categories (),
        'new versions': new.total_number_of_versions (),
      }
      self.index.data.setdefault (info['categories'][0], {}) \
        [acronym_base] = info
      for othercat in info['categories'][1:]:
        self.index.data.setdefault (othercat, {}) \
          [acronym_base] = {'link': info['categories'][0]}
    else:
      info = {
        'acronym': Event.acronym_join (acronym_base,
                                       Event.acronym_unapproved_year),
        'version': -1,  ## no approved version
        'title': None,
        'categories': None,
        'new versions': new.total_number_of_versions (),
      }
      if info['new versions'] <= 0:
        curr.delete ()
        new.delete ()
      else:
        self.index.data.setdefault (xxxself.unapproved_category, {}) \
          [acronym_base]
    ## note: no save!

  def add_unapproved_version (self, event, prev = None):
    """Add an unapproved version for an event."""
    self.index.set_readonly (False)
    target = prev or event
    currversion = self.get_current_version (target)
    if currversion != prev:
      raise SimultaneousEditException ("Event changed since edit")
    new = self.open_subfile (target, self.new_extension,
                             readonly = False)
    xxxx
    try:
      if new.data.has_acronym (acronym):
        newversions = new.data.find_acronym (acronym)
        diff['version'] = newversions.max_version () + 1
        newversions.append_diff (diff)
      else:
        diff['version'] = currversion['version'] + 1
        newversions = VersionedEvent.VersionedEvent ([diff])
        new.data.append (newversions)
        new.data.sort ()
      new.save ()
    finally:
      new.close ()
    self.update_index (Event.acronym_base (acronym), curr.data, new.data)
    return diff

  def approve_version (self, diff):
    acronym = diff['acronym']
    self.index.set_readonly (False)
    curr, currversion = self.make_current_version (acronym)
    try:
      diff['version'] = currversion['version'] + 1
      new = self.open_subfile (acronym, self.new_extension, readonly = False)
      try:
        if not new.data.has_acronym (acronym):
          raise SimultaneousEditException (
            "Event %r does not have new versions to approve; "
            "cannot approve version %d" % (acronym, diff['version']))
        newversions = new.data.find_acronym (acronym)
        if diff != newversions.version (diff['version']):
          raise SimultaneousEditException (
            "Event %r version %d is not what it was; not approving" %
            (acronym, diff['version']))
        newversions.remove_version (diff['version'])
        newversions.increment_versions ()
        oldcurrversion = Event.Event (currversion)
        currversion.apply_diff (diff)
        currversion.clean_nones ()
        if newversions:
          assert currversion['version'] == newversions.min_version () - 1
        diff = currversion.diff_from (oldcurrversion)
        assert diff['version'] == currversion['version']
        if not any (key not in ['acronym', 'version']
                    for key in diff.keys ()):
          raise SimultaneousEditException (
            "No actual difference in event %r version %d" %
            (acronym, diff['version']))
        old = self.open_subfile (acronym, self.old_extension, readonly = False)
        try:
          if old.data.has_acronym (acronym):
            oldversions = old.data.find_acronym (acronym)
            oldversions.append_diff (diff)
          else:
            oldversions = VersionedEvent.VersionedEvent ([diff])
            old.data.append (oldversions)
            old.data.sort ()
          old.save ()
        finally:
          old.close ()
        new.save ()
      finally:
        new.close ()
      currversion['new versions'] = len (newversions)
      curr.save ()
    finally:
      curr.close ()
    self.update_index (Event.acronym_base (acronym), curr.data, new.data)

  def add_approved_version (self, diff, relative_to):
    acronym = diff['acronym']
    self.index.set_readonly (False)
    curr, currversion = self.make_current_version (acronym)
    try:
      if relative_to is None:
        relative_to = Event.Event ({
          'acronym': acronym,
          'version': -1,  ## no approved version
        })
      if relative_to != currversion:
        raise SimultaneousEditException (
          "Diff for %r relative to version %d but current version is %d; not "
          "adding" % (acronym, relative_to['version'], currversion['version']))
      diff['version'] = currversion['version'] + 1
      new = self.open_subfile (acronym, self.new_extension, readonly = False)
      try:
        if new.data.has_acronym (acronym):
          newversions = new.data.find_acronym (acronym)
          newversions.increment_versions ()
          if newversions:
            assert diff['version'] == newversions.min_version () - 1
        oldcurrversion = Event.Event (currversion)
        currversion.apply_diff (diff)
        currversion.clean_nones ()
        diff = currversion.diff_from (oldcurrversion)
        assert diff['version'] == currversion['version']
        if not any (key not in ['acronym', 'version']
                    for key in diff.keys ()):
          raise SimultaneousEditException (
            "No actual difference in event %r version %d" %
            (acronym, diff['version']))
        old = self.open_subfile (acronym, self.old_extension, readonly = False)
        try:
          if old.data.has_acronym (acronym):
            oldversions = old.data.find_acronym (acronym)
            print oldversions
            print diff
            oldversions.append_diff (diff)
          else:
            oldversions = VersionedEvent.VersionedEvent ([diff])
            old.data.append (oldversions)
            old.data.sort ()
          old.save ()
        finally:
          old.close ()
        new.save ()
      finally:
        new.close ()
      curr.save ()
    finally:
      curr.close ()
    self.update_index (Event.acronym_base (acronym), curr.data, new.data)

  #def add_approved_version (self, diff):
  #  diff = self.add_new_version (diff)
  #  self.approve_new_version (diff)

  def delete_unapproved_version (self, diff):
    acronym = diff['acronym']
    self.index.set_readonly (False)
    curr, currversion = self.make_current_version (acronym)
    try:
      new = self.open_subfile (acronym, self.new_extension, readonly = False)
      try:
        if not new.data.has_acronym (acronym):
          raise SimultaneousEditException (
            "Event %r does not have new versions to unapprove; "
            "cannot unapprove version %d" % (acronym, diff['version']))
        newversions = new.data.find_acronym (acronym)
        if diff != newversions.version (diff['version']):
          raise SimultaneousEditException (
            "Event %r version %d is not what it was; not unapproving" %
            (acronym, diff['version']))
        if len (newversions) == 1:
          new.data.remove (newversions)
        newversions.remove_version (diff['version'])
        new.save ()
      finally:
        new.close ()
      currversion['new versions'] = len (newversions)
      if not newversions and currversion['version'] < 0:
        curr.data.remove (currversion)
      curr.save ()
    finally:
      curr.close ()
    self.update_index (Event.acronym_base (acronym), curr.data, new.data)
    return diff

  ## xxx missing operations: deleting an event, renaming an event.
  ## Should event deletion be permanent, or move to an attic?
  ## What about deletion of an unapproved change?
  ## Should we keep records of the spam / reasons for unapproval
  ## in case an issue arises with an editor?

  def populate_from_eventlist (self, eventlist, approved = True):
    for event in eventlist:
      if 'version' not in event:
        event['version'] = 0
      if approved:
        self.add_approved_version (event, None)
      else:
        self.add_unapproved_version (event)
  def populate_from_yaml (self, y):
    self.populate_from_eventlist (YAMLForm.parse_eventlist (y))
  def populate_from_yaml_file (self, f):
    self.populate_from_eventlist (YAMLForm.parse_file (f))
  #def populate_from_indent_file (self, f):
  #  self.populate_from_eventlist (IndentForm.indent_parse_file (f))

def main ():
  import sys
  dir = EventDir (default_dir)
  dir.populate_from_yaml_file (sys.argv[1])
  dir.close ()

if __name__ == '__main__': main ()
