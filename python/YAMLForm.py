## python YAMLForm.py data/events > data/events.yaml
import datetime, re, sys, warnings
import DateParse, Event, EventList, IndentForm, VersionedEvent
import yaml

########################################################################

datetime_re = ur'''
    [0-9]+ - [0-9][0-9]? - [0-9][0-9]?
    (?:
      (?:[Tt]|\s+)
      [0-9][0-9]? : [0-9][0-9] : [0-9][0-9] (?: \.[0-9]*)?
      (?: [ \t]* (?: Z | [-+][0-9][0-9]? (?: :[0-9][0-9])? ))?
    )?
'''
daterange_re = ur'^(%s) \s* -- \s* (%s)$' % (datetime_re, datetime_re)
daterange_rec = re.compile (daterange_re, re.VERBOSE)

class Resolver (yaml.resolver.Resolver):
  pass
Resolver.add_implicit_resolver (
  u'tag:demaine.org,2006:timerange', daterange_rec, list (u'0123456789'))

class SafeConstructor (yaml.constructor.SafeConstructor):
  def construct_yaml_timerange (self, node):
    value = self.construct_scalar (node)
    match = daterange_rec.search (value)
    return DateParse.DateRange (
      self.construct_yaml_timestamp (
        yaml.ScalarNode (u'tag:yaml.org,2002:timestamp', match.group (1))),
      self.construct_yaml_timestamp (
        yaml.ScalarNode (u'tag:yaml.org,2002:timestamp', match.group (2))))

SafeConstructor.add_constructor (
  u'tag:demaine.org,2006:timerange',
  SafeConstructor.construct_yaml_timerange)

if hasattr (yaml, 'cyaml') and False:
  class Loader (yaml.cyaml.CParser, SafeConstructor, Resolver):
    def __init__ (self, stream):
      yaml.cyaml.CParser.__init__ (self, stream)
      SafeConstructor.__init__ (self)
      Resolver.__init__ (self)
else:
  class Loader (yaml.reader.Reader, yaml.scanner.Scanner, yaml.parser.Parser,
                yaml.composer.Composer, SafeConstructor, Resolver):
    def __init__ (self, stream):
      yaml.reader.Reader.__init__ (self, stream)
      yaml.scanner.Scanner.__init__ (self)
      yaml.parser.Parser.__init__ (self)
      yaml.composer.Composer.__init__ (self)
      SafeConstructor.__init__ (self)
      Resolver.__init__ (self)

class SafeRepresenter (yaml.representer.SafeRepresenter):
  def represent_daterange (self, data):
    if hasattr (data, 'text') and data.text:
      return self.represent_dict ({'from': data.a, 'to': data.b, 'text': data.text})
    else:
      return self.represent_dict ({'from': data.a, 'to': data.b})
    if isinstance (data.a, datetime.date):
      value = data.a.isoformat ()
    elif isinstance (data.a, datetime.datetime):
      value = data.a.isoformat (' ')
    else:
      raise ValueError ('non-date/time %r' % data.a)
    if data.a == data.b or data.b is None:
      if isinstance (data.a, datetime.date):
        return self.represent_date (data.a)
      elif isinstance (data.a, datetime.datetime):
        return self.represent_datetime (data.a)
    value += ' -- '
    if isinstance (data.b, datetime.date):
      value += data.b.isoformat ()
    elif isinstance (data.b, datetime.datetime):
      value += data.b.isoformat (' ')
    else:
      raise ValueError ('non-date/time %r' % data.b)
    return self.represent_scalar (u'tag:demaine.org,2006:timerange', value)

SafeRepresenter.add_representer (
  DateParse.DateRange, SafeRepresenter.represent_daterange)

class EventOrderedDict:
  """An iterable object for an event's key-value pairs.

  This object exploits that pyyaml iterates over a dictionary-like object
  if it has no ``items`` method.  (When it has an ``items`` method, it calls
  that and sorts the resulting list.)
  """
  def __init__ (self, event):
    self.event = event
  def __iter__ (self):
    for key in Event.all_fields:
      if key in self.event:
        yield key, self.event[key]

SafeRepresenter.add_representer (
  EventOrderedDict, SafeRepresenter.represent_dict)

if hasattr (yaml, 'cyaml') and False:
  class SafeDumper (yaml.cyaml.CEmitter, yaml.serializer.Serializer,
                    SafeRepresenter, Resolver):
    def __init__ (self, stream,
                  default_style=None, default_flow_style=None,
                  canonical=None, indent=None, width=None,
                  allow_unicode=None, line_break=None,
                  encoding=None, explicit_start=None, explicit_end=None,
                  version=None, tags=None):
        yaml.cyaml.CEmitter.__init__ (self, stream,
          canonical=canonical, indent=indent, width=width,
          allow_unicode=allow_unicode, line_break=line_break)
        yaml.serializer.Serializer.__init__ (self,
          encoding=encoding, explicit_start=explicit_start,
          explicit_end=explicit_end, version=version, tags=tags)
        SafeRepresenter.__init__ (self,
          default_style=default_style, default_flow_style=default_flow_style)
        Resolver.__init__ (self)
else:
  class SafeDumper (yaml.emitter.Emitter, yaml.serializer.Serializer,
                    SafeRepresenter, Resolver):
    def __init__ (self, stream,
                  default_style=None, default_flow_style=None,
                  canonical=None, indent=None, width=None,
                  allow_unicode=None, line_break=None,
                  encoding=None, explicit_start=None, explicit_end=None,
                  version=None, tags=None):
        yaml.emitter.Emitter.__init__ (self, stream,
          canonical=canonical, indent=indent, width=width,
          allow_unicode=allow_unicode, line_break=line_break)
        yaml.serializer.Serializer.__init__ (self,
          encoding=encoding, explicit_start=explicit_start,
          explicit_end=explicit_end, version=version, tags=tags)
        SafeRepresenter.__init__ (self,
          default_style=default_style, default_flow_style=default_flow_style)
        Resolver.__init__ (self)

########################################################################

class Parser:
  event_class = Event.Event
  versionedevent_class = VersionedEvent.VersionedEvent
  eventlist_class = EventList.EventList
  def parse_event (self, y):
    if isinstance (y, str):
      y = y.decode ('utf8')
      y = yaml.load (y, Loader)
    if isinstance (y, list):
      return self.versionedevent_class (map (self.event_class, y))
    else:
      return self.event_class (y)
  def parse_eventlist (self, y):
    if isinstance (y, (str, file)):
      y = yaml.load_all (y, Loader)
    return self.eventlist_class ([self.parse_event (e) for e in y])
  def parse_file (self, f):
    if isinstance (f, str):
      f = open (f, 'rU')
    return self.parse_eventlist (f)

default_parser = Parser ()
parse_event = default_parser.parse_event
parse_eventlist = default_parser.parse_eventlist
parse_file = default_parser.parse_file

dump_options = {'Dumper': SafeDumper, 'allow_unicode': True,
                'default_flow_style': False, 'width': sys.maxint}
class Formatter:
  def translate_event (self, event):
    if isinstance (event, VersionedEvent.VersionedEvent):
      return [EventOrderedDict (version) for version in event]
    else:
      return EventOrderedDict (event)
  def format_event (self, event, stream = None):
    return yaml.dump_all ([self.translate_event (event)],
                          stream, **dump_options)
  def format_eventlist (self, eventlist, stream = None):
    return yaml.dump_all ([self.translate_event (event) for event in eventlist],
                          stream, **dump_options)

default_formatter = Formatter ()
format_event = default_formatter.format_event
format_eventlist = default_formatter.format_eventlist
encoding = 'utf8'

def decode (x):
  if x is None:
    return x
  else:
    return x.decode (encoding)

def convert_arg (arg):
  if arg:
    assert arg.startswith (' (') and arg.endswith (')')
    return decode (arg[2:-1])
  else:
    return None

time_re = r'^\s*(?P<hour>[0-9]+)(?::(?P<minute>[0-9]+))?(?P<ampm>[aApP][mM])?(?:\s+(?P<timezone>\w*))\s*$'
time_rec = re.compile (time_re)

timezone_db = {
  'PT': 'US/Pacific',
  'PST': 'Etc/GMT-8',
  'PDT': 'Etc/GMT-7',
  'MT': 'US/Mountain',
  'MST': 'Etc/GMT-7',
  'MDT': 'Etc/GMT-6',
  'CT': 'US/Central',
  'CST': 'Etc/GMT-6',
  'CDT': 'Etc/GMT-5',
  'ET': 'US/Eastern',
  'EST': 'Etc/GMT-5',
  'EDT': 'Etc/GMT-4',
  'CEST': 'Etc/GMT+2',
  'CEDT': 'Etc/GMT+2',
  'CET': 'Etc/GMT+1',
  'AoE': 'Etc/GMT-12',
  'JST': 'Japan'
}
def timezone (x):
  import pytz
  if x in timezone_db:
    x = timezone_db[x]
  return pytz.timezone (x)

def convert_event (old):
  new = Event.Event ()
  for key, value in old.items ():
    #if key == 'acronym':
    #  base, year = Event.acronym_split (value)
    #  new['acronym'] = base
    #  new['year'] = year
    #  continue
    if Event.field_type[key] == Event.TYPE_DATE:
      date = []
      for daterange in value:
        arg = convert_arg (daterange.arg)
        if arg is not None:
          arg = arg.split ('; ')
          args = []
          extended_from = None
          for subarg in arg:
            if subarg.startswith ('extended from '):
              extended_from, unmatched = DateParse.DateRange.parse (subarg[14:])
              if unmatched:
                warnings.warn ('Unmatched text %r in extended from' %
                  unmatched)
            elif subarg == 'extended':
              extended_from = True
            else:
              match = time_rec.search (subarg)
              if match and (match.group ('minute') or match.group ('ampm')):
                if isinstance (daterange.a, datetime.datetime):
                  warnings.warn ('Adding time %s to datetime %s' %
                    (subarg, daterange.a))
                hour = int (match.group ('hour'))
                minute = match.group ('minute')
                if minute is None:
                  minute = 0
                else:
                  minute = int (minute)
                if match.group ('ampm') is not None and \
                   match.group ('ampm').lower ().startswith ('p'):
                  hour += 12
                if (hour, minute) == (24, 0):
                  hour, minute = (23, 59)
                dt = datetime.datetime (year = daterange.a.year,
                       month = daterange.a.month, day = daterange.a.day,
                       hour = hour, minute = minute)
                if match.group ('timezone') is not None:
                  dt = timezone (match.group ('timezone')).localize (dt) \
                       .astimezone (timezone ('UTC')).replace (tzinfo = None)
                if daterange.a != daterange.b:
                  warnings.warn ('Adding time %s to multiday range %s' %
                    (subarg, daterange))
                  daterange.a = dt
                else:
                  daterange.a = daterange.b = dt
              else:
                args.append (subarg)
          if len (args) > 1:
            warnings.warn ("%d > 1 arguments in %s's %s: %r" %
              (len (args), old['acronym'], key, args))
          args = ', '.join (args)
          if extended_from is not None:
            if args: args = ' ' + args
            if extended_from is not True:
              extended_from.text = 'original' + args
              date.append (extended_from)
              #date.append ({'original' + args: extended_from})
            daterange.text = 'extended' + args
            #date.append ({'extended' + args: daterange})
            date.append (daterange)
          else:
            if not args: args = None
            daterange.text = args
            date.append (daterange)
            #date.append ({args: daterange})
        else:
          daterange.text = arg
          date.append (daterange)
          #date.append ({arg: daterange})
      value = date
    #elif Event.field_type[key] == Event.TYPE_LOCATION:
    #  value = [{decode (paren): ', '.join (map (decode, location))}
    #           for location, paren in value]
    elif Event.field_type[key] in [Event.TYPE_INT_LIST, Event.TYPE_LIST, Event.TYPE_LOCATION]:
      value = [{decode (paren): x} for x, paren in value]
      keys = [item.keys () [0] for item in value]
      if 'theory' in keys and 'applied' in keys:
        value = [x.items () [0] for x in value]
        def one (paren, x):
          if not paren: return x
          i = paren.find (' ')
          if i < 0: return x
          paren = paren[i+1:]
          if not paren: return x
          return {'count': x, 'text': paren}
          #return {paren: x}
        others = [one (paren, x) for paren, x in value
                                 if paren is None or
                                   (not paren.startswith ('theory')
                                    and not paren.startswith ('applied'))]
        value = [
          {'theory': [one (paren, x) for paren, x in value
                                     if paren is not None and
                                        paren.startswith ('theory')]},
          {'applied': [one (paren, x) for paren, x in value
                                      if paren is not None and
                                         paren.startswith ('applied')]},
        ]
        value.extend (others)
      elif value and Event.field_type[key] == Event.TYPE_INT_LIST:
        def one (x):
          for text, count in x.items ():
            if text:
              return {'count': count, 'text': text}
            else:
              return {'count': count}
        value = map (one, value)
    elif Event.field_type[key] == Event.TYPE_URL:
      value = map (decode, value)
      for i, url in enumerate (value):
        if 'springerlink' in url:
          value[i] = {'proceedings': value[i]}
    elif Event.field_type[key] == Event.TYPE_TEXT:
      value = decode (value)
    if isinstance (value, list):
      for i, d in enumerate (value):
        if isinstance (d, dict) and len (d) == 1 and d.keys () == [None]:
          value[i] = d.values () [0]
          if key in ['pc', 'vc', 'oc', 'sc', 'plenary']:
            value[i] = {'name': value[i]}
          elif key == 'fee':
            value[i] = {'cost': value[i]}
        elif isinstance (d, dict) and 'count' not in d:
          if key == 'fee':
            text, cost = d.items () [0]
            value[i] = {'cost': cost, 'text': text}
          else:
            affiliation, name = d.items () [0]
            match = re.search (r';?\s*(\w*chair);?\s*', affiliation, re.IGNORECASE)
            if match:
              chair = match.group (1)
              affiliation = affiliation[:match.start()] + ' ' + affiliation[match.end():]
              affiliation = affiliation.strip ()
            else:
              chair = None
            value[i] = {'name': name}
            if affiliation: value[i]['affiliation'] = affiliation
            if chair: value[i]['status'] = chair

    #if isinstance (value, list) and len (value) == 1 and \
    #   isinstance (value[0], dict) and len (value[0]) == 1:
    #  value = value[0]
    #  if value.keys () == [None]:
    #    value = value.values () [0]
    ## Singleton lists:
    #if isinstance (value, list) and len (value) == 1 \
    #   and not isinstance (value[0], dict):
    #  value = value[0]
    new[key] = value
  return new

def convert_eventlist (eventlist):
  return EventList.EventList (convert_event (e) for e in eventlist)

def convert_file (infile, outfile):
  open_infile = isinstance (infile, str)
  if open_infile: infile = open (infile, 'r')
  eventlist = IndentForm.indent_parse_file (infile)
  if open_infile: infile.close ()
  eventlist = convert_eventlist (eventlist)
  open_outfile = isinstance (outfile, str)
  if open_outfile: outfile = open (outfile, 'w')
  format_eventlist (eventlist, stream = outfile)
  if open_outfile: outfile.close ()

def test ():
  import sys
  if len (sys.argv) > 2:
    before = datetime.datetime.now ()
    convert_file (sys.argv[1], sys.argv[2])
    after = datetime.datetime.now ()
    print 'Conversion time (including indent read):', after - before
    before = datetime.datetime.now ()
    IndentForm.indent_parse_file (sys.argv[1])
    after = datetime.datetime.now ()
    print 'Indent read time:', after - before
    before = datetime.datetime.now ()
    parse_file (sys.argv[2])
    after = datetime.datetime.now ()
    print 'YAML read time:', after - before
    import cPickle
    before = datetime.datetime.now ()
    cPickle.load (open (sys.argv[1] + '.pickle'))
    after = datetime.datetime.now ()
    print 'Pickle read time:', after - before
  else:
    convert_file (sys.argv[1], sys.stdout)

if __name__ == '__main__': test ()
