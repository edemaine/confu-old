"""Parsers and formatters for Erik's "indented form" for events.

The parser and formatter preserve whitespace in the middle of field values.
They do, however, strip leading and trailing whitespace of field values.

"""

import pickle, os, re, string, textwrap, warnings
import DateParse, Event, EventList, VersionedEvent
try:
  import pydb.SimpleDataStore
  caching = True
except ImportError:
  warnings.warn ("pydb.SimpleDataStore could not be imported; caching disabled")
  caching = False

default_indent_filename = '/afs/csail.mit.edu/u/e/edemaine/Projects/Events/data/events'
pickle_cache_subdir = 'cache'
pickle_cache_ext = '.pickle'

## Wrapping

class PreservingTextWrapper (textwrap.TextWrapper):
  """Whitespace-preserving text wrapper.

  This version of `textwrap.TextWrapper` guarantees that any whitespace in
  the input text is preserved in the output text; only additional newlines
  are added.  Furthermore, there will be no whitespace at the beginning of
  a line except the first line.  Thus the original string can be recovered,
  assuming it has no newlines itself, even if the lines after the first have
  arbitrary leading indentation, simply by removing each newline and any
  subsequent whitespace.

  The ``break_long_words`` option does not apply to this wrapper;
  the option is forced to False.  Otherwise, whitespace might be forced
  to occupy a line by itself, which prevents the invariant mentioned above
  (and also prevents using `textwrap.TextWrapper` largely as a black box).
  """
  wordsep_re = re.compile (r'(\s+)')  ## turn off breaking at hyphens
  def _wrap_chunks (self, chunks):
    i = 1
    while i < len (chunks):
      if not chunks[i].strip ():
        chunks[i-1] += chunks[i]
        del chunks[i]
      else:
        i += 1
    if len (chunks) == 1:
      ## Handle one chunk specially, because it might all be whitespace,
      ## in which case `textwrap.TextWrapper` would kill the whitespace.
      return [self.initial_indent + chunks[0]]
    self.break_long_words = False
    return textwrap.TextWrapper._wrap_chunks (self, chunks)

def wrap (text, **keywords):
  return PreservingTextWrapper (**keywords).wrap (text)
def fill (text, **keywords):
  return PreservingTextWrapper (**keywords).fill (text)

def join_with_whitespace (lines, space = ' '):
  """Helper for joining lines back together with desired whitespace.

  The rules are as follows: If a line already ends in whitespace,
  that is the whitespace used to join to the next line; otherwise,
  the `space` string is used as filler between this line and the next.
  As a special case, the last line has no filler forced after it.

  These rules allow both the computer-written case (always end a line with
  the appropriate whitespace) as well as the human-written case (no trailing
  whitespace).
  """
  lines = list (lines)
  for i, line in enumerate (lines[:-1]):
    if line and line[-1] not in string.whitespace:
      lines[i] += space
  return ''.join (lines)

## Parsers

def parse_list (s, separators = ",;"):
  list = []
  begin = 0
  depth = 0
  for end in range (len (s)):
    symbol = s[end]
    if depth == 0 and symbol in separators:
      list.append (s[begin:end].strip ())
      begin = end + 1
    elif symbol == "(":  ## in "([{":
      depth += 1
    elif symbol == ")":  ## in ")]}":
      depth -= 1
      if depth < 0:
        warnings.warn (
          "Event parser warning: Too many right parentheses in %r" % s)
  list.append (s[begin:].strip ())
  return list

parse_daterange = DateParse.DateRangeWithArg.parse

def parse_date (s):
  return map (parse_daterange, parse_list (s, ";"))
  ## Must use semicolon separators for dates, because dates contain commas.

def parse_text (s):
  return s

parse_single_url = parse_text

def parse_url (s):
  return map (parse_single_url, parse_list (s))

def parse_int (s):
  return int (s)

def parse_list_with_parens (s, separators = ",;"):
  items = []
  for item in parse_list (s, separators):
    paren = None
    if not item:
      warnings.warn ("Empty list item in %r" % s)
    elif item[-1] == ')':
      lcount = 0
      rcount = 1
      lastpos = len (item) - 1
      pos = item.rfind ('(')
      while True:
        if pos < 0:
          warnings.warn (
            "Event parser warning: Missing open parenthesis in %r" % s)
          break
        lcount += 1
        rcount += item.count (')', pos, lastpos)
        if lcount == rcount:
          paren = item[pos+1:-1]
          item = item[:pos].rstrip ()
          break
        pos = item.rfind ('(', 0, pos)
    items.append ((item, paren))
  return items

def parse_int_list (s):
  return [(int (i), paren) for i, paren in parse_list_with_parens (s)]

parse_link = parse_list

#location_split_re = r'\s*,\s*'
#location_split_rec = re.compile (location_split_re)
#def parse_location (s):
#  return [(location_split_rec.split (address), paren)
#          for address, paren in parse_list_with_parens (s, ';')]

def parse_location (s):
  return parse_list_with_parens (s, ';')

class ParseError (Exception): pass

class IndentParser:
  """General parser for Erik's "indented form" for events."""
  event_class = Event.Event
  eventlist_class = EventList.EventList

  parsers = {
    Event.TYPE_LIST:     parse_list_with_parens,
    Event.TYPE_DATE:     parse_date,
    Event.TYPE_TEXT:     parse_text,
    Event.TYPE_URL:      parse_url,
    Event.TYPE_INT:      parse_int,
    Event.TYPE_INT_LIST: parse_int_list,
    Event.TYPE_LINK:     parse_link,
    Event.TYPE_LOCATION: parse_location,
  }

  def __init__ (self):
    self.cache = {}

  def parse_field (self, event, field, value):
    """Fill one `field` of given `event` structure by parsing `value`."""
    value = value.strip ()
    field = field.lower ()
    ## Check for plural form: tags, children, etc.
    if field not in Event.field_type:
      deplural = Event.depluralize (field)
      if deplural in Event.field_type:
        field = deplural
    if field in Event.field_type:
      type = Event.field_type[field]
    else:
      warnings.warn ("Unrecognized field %r; assuming text" % field)
      type = Event.TYPE_TEXT
    if type not in self.parsers:
      raise ParseError ("No parser for field %r of type %s" % (field, type))
    else:
      event[field] = self.parsers[type] (value)

  def parse_header (self, event, header):
    header = header.strip ()
    colon = header.find (':')
    if colon < 0:
      self.parse_field (event, 'acronym', header.strip ())
      self.parse_field (event, 'title', header.strip ())
    else:
      self.parse_field (event, 'acronym', header[:colon].strip ())
      self.parse_field (event, 'title', header[colon+1:].strip ())

  def parse_event (self, lines):
    if type (lines) == str:
      lines = lines.split ("\n")
    event = self.event_class ()
    header_lines = []
    entry_lines = []
    field = None
    inside = None
    for line in lines:
      line = line.rstrip ("\r\n")
      indent = len (line) - len (line.lstrip ())
      if indent == len (line): continue
      if indent == 0:
        header_lines.append (line)
      elif inside is not None and indent > inside:
        entry_lines.append (line.lstrip ())
      else:
        if field is not None:
          self.parse_field (event, field, join_with_whitespace (entry_lines))
        colon = line.find (":")
        if colon < 0:
          raise "Event parser: Bad entry (no colon): %r" % line
        field = line[:colon].strip ()
        ## Skip one space after the colon (computer-generated case).
        if colon+1 < len (line) and line[colon+1] == ' ':
          entry_lines = [line[colon+2:]]
        else:
          entry_lines = [line[colon+1:]]
        inside = indent
    if field is not None:
      self.parse_field (event, field, join_with_whitespace (entry_lines))
    self.parse_header (event, join_with_whitespace (header_lines))
    return event

  def parse_file (self, f):
    if type (f) == str: f = open (f, 'r', encoding='utf-8')
    events = self.eventlist_class ()
    lines = []
    at_header = False
    for line in f:
      line = line.rstrip ('\n')
      if not line.strip (): continue
      if line[0] in string.whitespace:
        lines.append (line)
        at_header = False
      elif at_header:
        lines.append (line)
      else:
        if lines:
          events.append (self.parse_event (lines))
        lines = [line]
        at_header = True
    if lines:
      events.append (self.parse_event (lines))
    return events

  if caching:
    def cached_parse_file (self, filename):
      write = False
      file_time = os.stat (filename).st_mtime
      cache_filename = os.path.join (
        os.path.dirname (filename), pickle_cache_subdir,
        os.path.basename (filename) + pickle_cache_ext)
      try:
        pickle_time = os.stat (cache_filename).st_mtime
        read = (file_time > pickle_time)
      except OSError:
        pickle_time = None
        read = True
      if not read:
        if filename in self.cache and self.cache[filename][0] == file_time:
          return self.cache[filename][1]
        try:
          store = pydb.SimpleDataStore.PickleDataStore (cache_filename,
                                                        readonly = True)
          events = store.data
          store.close ()
        except pydb.SimpleDataStore.DataStoreCorruption:
          read = True
      if read:
        events = self.parse_file (filename)
        try:
          os.unlink (cache_filename)
        except (IOError, OSError):
          pass
        store = pydb.SimpleDataStore.PickleDataStore (cache_filename,
                  readonly = False, initial_value = events)
        store.save ()
        store.close ()
      self.cache[filename] = (file_time, events)
      return events
  else:
    cached_parse_file = parse_file

default_indent_parser = IndentParser ()
indent_parse_field = default_indent_parser.parse_field
indent_parse_event = default_indent_parser.parse_event
indent_parse_file = default_indent_parser.parse_file
indent_cached_parse_file = default_indent_parser.cached_parse_file

## Formatters

def format_list (value, separator = "; "):
  return separator.join (value)

def format_daterange (value):
  return value.american ()

def format_date (value):
  return format_list (map (format_daterange, value))

def format_text (value):
  return value

format_single_url = format_text

def format_url (value):
  return format_list (map (format_single_url, value))

def format_int (value):
  return str (value)

def format_object_with_paren (value):
  object, paren = value
  if paren is None:
    return str (object)
  else:
    return '%s (%s)' % (object, paren)

def format_int_list (value, separator = ", "):
  return format_list (map (format_object_with_paren, value), separator)

def format_link (value, separator = ", "):
  return format_list (value, separator)

#def format_location (value):
#  return '; '.join (format_object_with_paren (
#                      (', '.join (part for part in address), paren))
#                    for address, paren in value)

def format_location (value, separator = '; '):
  return format_list (map (format_object_with_paren, value), separator)

def format_list_with_parens (value, separator = "; "):
  return separator.join (map (format_object_with_paren, value))

class FormatError (Exception): pass

class IndentFormatter:
  """General formatter for Erik's "indented form" for events."""
  indent = 2
  linewidth = 78

  formatters = {
    Event.TYPE_LIST:     format_list_with_parens,
    Event.TYPE_DATE:     format_date,
    Event.TYPE_TEXT:     format_text,
    Event.TYPE_URL:      format_url,
    Event.TYPE_INT:      format_int,
    Event.TYPE_INT_LIST: format_int_list,
    Event.TYPE_LINK:     format_link,
    Event.TYPE_LOCATION: format_location,
  }

  def format_field_value (self, event, field):
    if field in Event.field_type:
      type = Event.field_type[field]
    else:
      warnings.warn ("Unrecognized field %r; assuming text" % field)
      type = Event.TYPE_TEXT
    if type not in self.formatters:
      raise FormatError ("No formatter for field %r of type %s" %
                         (field, type))
    else:
      return self.formatters[type] (event[field])

  def format_field (self, event, field):
    return fill (Event.field_native (field, event[field]) + ": " +
                 self.format_field_value (event, field).strip (),
                 width = self.linewidth,
                 initial_indent = " " * self.indent,
                 subsequent_indent = " " * (2*self.indent))

  def format_header (self, event):
    if ':' in event['acronym']:
      raise FormatError (
        "Acronym contains colon; cannot format in parsable form")
    if event['acronym'] == event['title']:
      return event['acronym']
    else:
      return event['acronym'] + ": " + event['title']

  def format_event (self, event, ignore_fields = set (['acronym', 'title'])):
    if 'acronym' not in event:
      raise FormatError ("Event lacks acronym")
    return "\n".join (
      wrap (self.format_header (event), width = self.linewidth) +
      [self.format_field (event, f) for f in Event.all_fields
       if f not in ignore_fields and f in event] +
      [""])

  def format_eventlist (self, eventlist):
    return "\n".join ([self.format_event (event) for event in eventlist])

default_indent_formatter = IndentFormatter ()
indent_format_field = default_indent_formatter.format_field
indent_format_event = default_indent_formatter.format_event
indent_format_eventlist = default_indent_formatter.format_eventlist

## New versioned (diff) format:

class VersionedIndentParser (IndentParser):
  """New versioned (diff) format

 - in ISAAC.old:
     ISAAC 2004 [v0]
       mod-who: edemaine
       mod-when: <UTC date and time>
       mod-what: Initial version
       title: 15th Annual International Symposium on Algorithms and Computation
       etc. [the original version, as usual]
     ...
     ISAAC 2004 [v11]
       mod-who: edemaine
       mod-when: <UTC date and time>
       mod-what: Add due date
       due: September 2, 2004
 - in ISAAC: [just a cache of the final versions as determined by ISAAC.old]
     ISAAC 2004 [v11]
       mod-who: edemaine
       mod-when: <UTC date and time>
       mod-what: Add due date
       title: 15th Annual International Symposium on Algorithms and Computation
       due: September 2, 2004
       etc. [as usual]
 - in ISAAC.new: [updates since ISAAC version, not yet approved]
     ISAAC 2004 [v12]
       mod-who: slef
       mod-when: <UTC date and time>
       mod-what: Deadline extended
       due: September 9, 2004 (extended from September 2, 2004)
 - also, general information about conference like this: [not implemented]
     ISAAC [v0]
       url: http://www.isaac.org/
       topic: algorithms, complexity
"""
  eventlist_class = EventList.VersionedEventList

  def parse_header (self, event, header):
    header = header.strip ()
    bracket = header.find ('[')
    if bracket < 0 or header[-1] != ']' or header[bracket+1] != 'v':
      raise ParseError ("No/invalid version in brackets")
    event['version'] = int (header[bracket+2:-1])
    event['acronym'] = header[:bracket].rstrip ()

default_versioned_indent_parser = VersionedIndentParser ()
versioned_indent_parse_field = default_versioned_indent_parser.parse_field
versioned_indent_parse_event = default_versioned_indent_parser.parse_event
versioned_indent_parse_file = default_versioned_indent_parser.parse_file
versioned_indent_cached_parse_file = \
  default_versioned_indent_parser.cached_parse_file

class VersionedIndentFormatter (IndentFormatter):
  def format_header (self, event):
    if 'version' not in event:
      raise FormatError ("Event %r lacks version" % event['acronym'])
    return "%s [v%d]" % (event['acronym'], event['version'])

  def format_event (self, event, ignore_fields = set (['acronym', 'version'])):
    return IndentFormatter.format_event (self, event, ignore_fields)

  def format_versioned_event (self, vevent):
    return "\n".join ([self.format_event (diff) for diff in vevent])

  def format_versioned_eventlist (self, veventlist):
    return "\n".join ([self.format_versioned_event (vevent)
                       for vevent in veventlist])

default_versioned_indent_formatter = VersionedIndentFormatter ()
versioned_indent_format_field = default_versioned_indent_formatter.format_field
versioned_indent_format_event = default_versioned_indent_formatter.format_event
versioned_indent_format_versioned_event = \
  default_versioned_indent_formatter.format_versioned_event
versioned_indent_format_eventlist = \
  default_versioned_indent_formatter.format_eventlist
versioned_indent_format_versioned_eventlist = \
  default_versioned_indent_formatter.format_versioned_eventlist

## Drivers

def cat_indent (filename = None):
  if filename is None: filename = default_indent_filename
  events = IndentParser ().cached_parse_file (filename)
  print(indent_format_eventlist (events))

def versionify_indent (filename = None):
  if filename is None: filename = default_indent_filename
  events = IndentParser ().cached_parse_file (filename)
  for event in events:
    event['version'] = 0
  print(versioned_indent_format_eventlist (events))

if __name__ == '__main__':
  #cat_indent ()
  versionify_indent ()
