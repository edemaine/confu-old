import re

TYPE_DATE = 1
TYPE_TEXT = 2
TYPE_URL = 3
TYPE_LIST = 4
TYPE_INT = 5
TYPE_INT_LIST = 6
TYPE_LINK = 7
TYPE_LOCATION = 8
types = [TYPE_DATE, TYPE_TEXT, TYPE_URL, TYPE_LIST, TYPE_INT, TYPE_INT_LIST,
         TYPE_LINK, TYPE_LOCATION]

field_type = {
  'version':        TYPE_INT,
  'acronym':        TYPE_TEXT,
  'title':          TYPE_TEXT,

  'due':            TYPE_DATE,
  'when':           TYPE_DATE,
  'accept':         TYPE_DATE,
  'final':          TYPE_DATE,
  'register':       TYPE_DATE,
  'hotel':          TYPE_DATE,
  'where':          TYPE_LOCATION,
  'url':            TYPE_URL,
  'info':           TYPE_TEXT,
  'note':           TYPE_TEXT,
  'tag':            TYPE_LIST,
  'topic':          TYPE_LIST,
  'category':       TYPE_LIST,

  'parent':         TYPE_LINK,
  'child':          TYPE_LINK,
  'sibling':        TYPE_LINK,
  'predecessor':    TYPE_LINK,
  'successor':      TYPE_LINK,
  'during':         TYPE_LINK,  ## other events at same time
  'before':         TYPE_LINK,  ## events just before this one
  'after':          TYPE_LINK,  ## events just after this one

  'special issue':  TYPE_TEXT,
  'pc':             TYPE_LIST,  ## Program Committee
  'vc':             TYPE_LIST,  ## Video Committee
  'oc':             TYPE_LIST,  ## Organizing Committee
  'sc':             TYPE_LIST,  ## Steering Committee
  'plenary':        TYPE_LIST,
  'paper count':    TYPE_INT_LIST,
  'video count':    TYPE_INT_LIST,
  'register count': TYPE_INT_LIST,
  'fee':            TYPE_LIST,

  ## Just used in EventDir index:
  'new versions':  TYPE_INT,
}

field_pluralize = set ([
  'tag', 'topic', 'category',  ## TYPE_LIST
  'parent', 'child', 'sibling', 'predecessor', 'successor',  ## TYPE_LINK
])

nontitle_fields = [
  'due', 'when', 'where', 'accept', 'final', 'register',
  'hotel', 'url', 'note', 'info', 'topic', 'tag',
  'parent', 'child', 'sibling', 'predecessor', 'successor',
  'during', 'before', 'after',
  'special issue', 'pc', 'vc', 'oc', 'plenary',
  'paper count', 'video count', 'register count', 'fee',
]
data_cache_fields = ['new versions']
all_fields = ['version', 'acronym', 'title', 'category'] + \
             nontitle_fields + data_cache_fields
#assert sorted (all_fields) == sorted (field_type.keys ())

fields_by_type = {}
for value in types:
  fields_by_type[value] = [key for key in all_fields if field_type[key] == value]

def pluralize (word, maybe = False):
  if word.lower () == 'child':
    suffix = 'ren'
  else:
    suffix = 's'
  if maybe:
    return '%s(%s)' % (word, suffix)
  else:
    return word + suffix

def depluralize (word):
  if word.lower () == 'children':
    return 'child'
  elif word.endswith ('s'):
    return word[:-1]
  else:
    return word

def field_native (field, value = None):
  if field in field_pluralize:
    if value is None:
      return pluralize (field, True)
    elif len (value) == 1:
      return field
    else:
      return pluralize (field)
  else:
    return field

def field_pretty (field, value = None):
  field = field_native (field, value)
  if field in ['url', 'pc', 'oc', 'vc']:
    return field.upper ()
  else:
    return field.capitalize ()

def acronym_split (acronym):
  parts = acronym.rsplit (None, 1)
  if len (parts) == 2:
    try:
      return parts[0], int (parts[1])
    except ValueError:
      pass
  return acronym, None

def acronym_base (acronym):
  return acronym_split (acronym) [0]

def acronym_year (acronym):
  return acronym_split (acronym) [1]

def acronym_join (base, year):
  if year is None:
    return base
  else:
    return '%s %d' % (base, year)

acronym_unapproved_year = '???'

def cmp(x, y):
  if x < y:
    return -1
  elif x == y:
    return 0
  else:
    return +1

def cmp_acronym (a1, a2):
  """Note this is case sensitive.
  Turn arguments to lower case first if you prefer otherwise.
  """
  return cmp(acronym_split(a1), acronym_split(a2))

def total_int_list (list):
  if len (list) <= 1:
    return [], None, {}
  relative = {}
  totals = {}
  totals_list = []
  for value, paren in list:
    if ' ' not in paren: continue
    space = paren.rindex (' ')
    lastword = paren[space+1:]
    if lastword in totals:
      if lastword not in totals_list:
        totals_list.append (lastword)
    else:
      totals[lastword] = 0
    totals[lastword] += value
    prefix = paren[:space]
    if lastword in ['total', 'submitted']:
      relative[prefix] = value
  alltotals = [(totals[lastword], 'total ' + lastword)
               for lastword in totals_list]
  for value, paren in list:
    if paren.lower () in ['total', 'submitted', 'total submitted']:
      total = value
      break
  else:
    if 'submitted' in totals:  ## happens if only one 'submitted' subcat
      total = totals['submitted']
    else:
      total = sum (i for i, paren in list
                     if not paren.startswith ('total '))
      alltotals.append ((total, 'total'))
  return alltotals, total, relative

## Event class
class Event (dict):
  def __repr__ (self):
    return "%s (%s)" % (self.__class__.__name__, repr (dict (self)))
  __str__ = __repr__
  def __cmp__ (self, other):
    ## xxx why does this test fail sometimes?  different 'Event' classes...
    ##     (pickle issue?)
    #if not isinstance (other, Event):
    #  raise ValueError ("comparison between Event %r and non-Event %r" %
    #                    (self, other))
    ## Cheap case: sort the way we like: smart by acronym, then by version
    d = cmp_acronym (self['acronym'], other['acronym'])
    if d != 0: return d
    if self['version'] != other['version']:
      return cmp (self['version'], other['version'])
    else:
      ## Expensive case: compare dictionaries (mainly for equality)
      return cmp (dict (self), dict (other))
  def __lt__ (self, other):
    return self.__cmp__(other) < 0
  def __eq__ (self, other):
    return self.__cmp__(other) == 0
  def __gt__ (self, other):
    return self.__cmp__(other) > 0

  def does_overlap (self, daterange, fields = None):
    """`range` can be `DateParse.Date` or `DateParse.DateRange`.
    `fields` defaults to all date fields"""
    for field, date in self.iter_overlaps (daterange, fields):
      return True
    return False

  def iter_overlaps (self, daterange, fields = None):
    if fields is None: fields = fields_by_type[TYPE_DATE]
    return ((field, date) for field in fields if field in self
                          for date in self[field] if date.overlaps (daterange))

  def matches_keywords (self, keywords, where = None):
    if where is None:
      where = fields_by_type[TYPE_TEXT] + fields_by_type[TYPE_LIST] + \
              fields_by_type[TYPE_URL] + fields_by_type[TYPE_LOCATION]
    elif isinstance (where, str):
      where = [where]
    for match in re.finditer (r'"[^"]*("|$)|[^"\s]\S*', keywords):
      word = match.group (0)
      if word.startswith ('"'):
        word = word[1:]
        if word.endswith ('"'):
          word = word[:-1]
      caseless = (word == word.lower ())
      for field in where:
        if field in self:
          value = IndentForm.default_indent_formatter.format_field_value (
                    self, field)
          if caseless: value = value.lower ()
          if word in value: break
      else:
        return False
    return True

  ##def acronym (self):
  ##  """For compatibility with VersionedEvent"""
  ##  return self['acronym']
  def acronym_split (self):
    return acronym_split (self['acronym'])
  def acronym_base (self):
    return acronym_base (self['acronym'])
  def acronym_year (self):
    return acronym_year (self['acronym'])

  def categories (self):
    if 'categories' not in self: return []
    cats = self['categories']
    if isinstance (cats, list):
      return cats
    else:
      return [cats]
  def canonicalize (self):
    ## xxx presumably do this for more fields as well...
    if 'categories' in self and isinstance (self['categories'], list) and \
       len (self['categories']) == 1:
      self['categories'] = self['categories'][0]

  def apply_diff (self, diff):
    """Apply a single `diff` to this event."""
    assert self['acronym'] == diff['acronym']
    self.update (diff)
  def apply_diffs (self, diffs):
    """Apply a sequence of `diffs` to this event.

    The `diffs` may be a list of `Event` structures (or dictionaries),
    or an `EventList`, or (more likely) a `VersionedEvent` which maintains
    several versions of diffs.
    """
    for diff in diffs:
      self.apply_diff (diff)
  def diff_from (self, old):
    """Compute a diff from a given `old` event to the present (`self`).

    A diff is itself an `Event` structure, with three kinds of entries:
      - "acronym" is a special field just specifying the name of the event
        to which the diff applies.  Accordingly, both `self` and `old`
        must have the same acronym for this function to work.
      - Fields with a value of ``None`` represent deleted fields.
      - Fields with any other value represent new fields or changes to
        existing fields.
    Generally, the "version" field is also in a diff and thus of the last type.
    (It would not make much sense for `self` and `old` to have the same
    "version" field, unless for some reason they had none at all...)
    """
    assert self['acronym'] == old['acronym']
    diff = self.__class__ ()
    for field in all_fields:
      if field in data_cache_fields: continue
      if field in old and field not in self:
        diff[field] = None  ## deleted field
      elif field in self and (field not in old or old[field] != self[field]):
        diff[field] = self[field]  ## added/updated field
    diff['acronym'] = self['acronym']
    return diff
  def diff_to (self, new):
    """Compute a diff from the present (`self`) to a given `new` event.

    See `diff_from` for details about the diff representation.
    """
    return new.diff_from (self)
  def clean_nones (self):
    """Clean any ``None`` entries from event structure.

    Diffs use ``None`` entries to denote that entries have been removed.
    When applying such a diff to an event, the event will have a ``None``
    value.  This function effects the removal of such values.
    This function should *not* be applied to diffs (e.g., cumulative diffs),
    which is why it cannot be done automatically in `apply_diff`.
    """
    for key, value in self.items ():
      if value is None:
        del self[key]

  def total_int_list (self, field):
    return total_int_list (self[field])
  def int_list_with_totals (self, field):
    totallist, total = total_int_list (self[field])
    return self[field] + totallist

import IndentForm

## Don't run this as main module because of import restrictions:
#if __name__ == '__main__': _test ()
