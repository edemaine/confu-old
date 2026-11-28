import Event

class VersionedEvent (list):
  """An event with possibly several versions.

  The versions must form a consecutive interval.
  They are stored as a list in order by version.
  These invariants can be checked with the `check` method.
  """
  def __init__ (self, *args):
    list.__init__ (self, *args)
    self.check ()
    self.update_latest_version ()
  def __cmp__ (self, other):
    if not isinstance (other, VersionedEvent):
      raise ValueError (
        "comparison between VersionedEvent and non-VersionedEvent")
    ## Cheap case: sort the way we like: smart by acronym
    d = Event.cmp_acronym (self[0].acronym (), other[0].acronym ())
    if d != 0: return d
    ## Expensive case: compare lists (mainly for equality)
    return cmp (list (self), list (other))
  def __repr__ (self):
    return "VersionedEvent (%s)" % list.__repr__ (self)
  #def __add__ (self, other):
  #  return VersionedEvent (list.__add__ (self, other))

  #def acronym (self):
  #  return self[0]['acronym']
  #def acronym_base (self):
  #  return self[0].acronym_base ()
  #def acronym_year (self):
  #  return self[0].acronym_year ()
  #def acronym_split (self):
  #  return self[0].acronym_split ()
  def min_version (self):
    if self:
      return self[0]['version']
    else:
      return -1
  def max_version (self):
    if self:
      return self[-1]['version']
    else:
      return -1
  def check (self, i = None):
    #print 'Checking', self
    if i is None:
      for i, diff in enumerate (self):
        assert diff['version'] == self[0]['version'] + i
        #assert diff['acronym'] == self[0]['acronym']
    else:
      diff = self[i]
      if i < 0: i += len (self)
      assert diff['version'] == self[0]['version'] + i
      #assert diff['acronym'] == self[0]['acronym']

  def update_latest_version (self):
    if self:
      self.latest_version = self.version (self.max_version ())
    else:
      self.latest_version = None
  def single_diff (self, v):
    i = v - self[0]['version']
    if not (0 <= i < len (self)):
      raise "%r has no version %d in this VersionedEvent" % \
            (self.acronym (), v)
    assert self[i]['version'] == v
    return self[i]
  def drop_first_version (self):
    del self[0]
  def drop_last_version (self):
    del self[-1]
  def remove_version (self, v):
    i = v - self[0]['version']
    assert 0 <= i < len (self)
    for diff in self[i+1:]:
      diff['version'] -= 1
    del self[i]
    self.check ()
  def increment_versions (self, delta = 1):
    for diff in self:
      diff['version'] += delta
  def diff_versions (self, v1, v2):
    cumulative = Event.Event ()
    for v in range (v1+1, v2+1):
      cumulative.apply_diff (self.single_diff (v))
    return cumulative
  def version (self, v):
    e = Event.Event (self[0])
    for v2 in range (self.min_version ()+1, v+1):
      e.apply_diff (self.single_diff (v2))
    return e
  def append_diff (self, diff):
    self.append (diff)
    self.latest_version.apply_diff (diff)
    self.check (-1)
  def extend_diffs (self, diffs):
    for diff in diffs:
      self.append_diff (diff)
  def append_version (self, e):
    self.append (e.diff_from (self.latest_version))
    self.latest_version.apply_diff (self[-1])
    self.check (-1)
