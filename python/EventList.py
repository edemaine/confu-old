import operator
import Event, VersionedEvent

if not hasattr (__builtins__, 'any'):
  def any (L):
    for x in L:
      if x:
        return True
    return False

class EventList (list):
  def __init__ (self, *events):
    list.__init__ (self, *events)
  def __repr__ (self):
    return "EventList (%s)" % list.__repr__ (self)
  def copy (self):
    return self.__class__ (self)
  def sort (self, key = None):
    if not key or key == 'acronym':
      list.sort (self)
    else:
      list.sort (self, key = lambda event: event.get (key))
  def sorted (self, key = None):
    if not key or key == 'acronym':
      return self.__class__ (sorted (self))
    else:
      return self.__class__ (sorted (self, key = lambda event: event.get (key)))

  def acronym_bases (self):
    return set (event.acronym_base () for event in self)
  def acronym_bases_with_latest (self):
    latest_year = {}
    latest = {}
    for event in self:
      base, year = event.acronym_split ()
      if base not in latest or latest_year[base] < year:
        latest_year[base] = year
        latest[base] = event
    return latest.items ()

  def has_acronym_base (self, base):
    return any (event.acronym_base () == base for event in self)
  def has_acronym (self, acronym):
    return any (event['acronym'] == acronym for event in self)
  def find_acronym_base (self, base, category = None):
    return (event for event in self
            if event.acronym_base () == base and
               (category is None or category in event.categories ()))
  def find_acronym (self, acronym, category = None):
    return (event for event in self
            if event['acronym'] == acronym and
               (category is None or category in event.categories ()))
  #def find_acronym_prefix (self, prefix):
  #  ans = EventList ([event for event in self
  #                          if event['acronym'].startswith (prefix)])
  #  suffixes = [event['acronym'] [len (prefix):].strip () for event in ans]
  #  return ans, suffixes
  def find_overlapping_dates (self, range, fields = None):
    """`range` can be `DateParse.Date` or `DateParse.DateRange`.
    `fields` defaults to all date fields"""
    return (event for event in self if event.does_overlap (range, fields))
  def find_keywords (self, keywords, where = None):
    return (event for event in self
                  if event.matches_keywords (keywords, where))

  def total_number_of_versions (self):
    return sum (len (vevent) for vevent in self)

  #def coalesce_versions (self):
  #  """Combine various versions of same event acronym into `VersionedEvent`s.
  #
  #  This function assumes that the various versions of the same event are
  #  in fact *diffs* of that event, as when the events are from a ``.old`` file.
  #  """
  #  return EventList ([VersionedEvent.VersionedEvent (events)
  #                     for events in self.by_acronym.itervalues ()])

class VersionedEventList (EventList):
  def append (self, event):
    if isinstance (event, Event.Event):
      acronym_base, acronym_year = event.acronym_split ()
      if acronym_base in self.by_acronym and \
         acronym_year in self.by_acronym[acronym_base]:
        ## Assume a second occurrence is a diff relative to the previous.
        self.by_acronym[acronym_base][acronym_year].append_diff (event)
        self.by_acronym[acronym_base][acronym_year].check (-1)
        return
      else:
        event = VersionedEvent.VersionedEvent ([event])
    if isinstance (event, VersionedEvent.VersionedEvent):
      EventList.append (self, event)
    else:
      raise ValueError ("Attempt to append non-Event non-VersionedEvent")
