import urllib
import datetime
import Event, EventList, IndentForm

content_type = 'text/calendar; charset=utf-8'
linebreak = '\r\n'

def escape (x, newlines = True, backslashes = True):
  """Escape text for inclusion in an iCalendar file.

  This function escapes the given string in several ways:
    - Replace backslashes with double backslashes
      (unless otherwise specified with the `backslashes` argument).
    - Backslash the characters , and ;
    - Replace newlines with \\n
      (unless otherwise specified with the `newlines` argument).
  """
  if backslashes:
    x.replace ("\\", "\\\\")
  x = x.replace (",", "\\,").replace (";", "\\;")
  if newlines:
    x = x.replace ("\n", "\\n")
  return x

def escape_line (x, prefix = '', backslashes = True):
  """Escape a single line for inclusion in an iCalendar file.

  Uses `escape` and then splits the line into 75-character (plus newline)
  sublines as defined by the continuation format in RFC 2445.
  Terminates the line with a newline character.
  (The input should *not* be terminated with a newline character,
   unless you want a terminating \\n.)
  """
  more = prefix + escape (x, backslashes = backslashes)
  lines = [more[:75]]
  more = more[75:]
  while more:
    lines.append (" " + more[:74])
    more = more[74:]
  lines.append ("")
  return linebreak.join (lines)

class ICalendarGenerator:
  def __init__ (self, restricted_daterange = None):
    self.restricted_daterange = restricted_daterange
  def format_daterange (self, daterange):
    return "DTSTART;VALUE=DATE:%s" % daterange.a.strftime ("%04Y%02m%02d") \
         + linebreak \
         + "DTEND;VALUE=DATE:%s" % (
             (daterange.b + datetime.timedelta (days = 1)) \
             .strftime ("%04Y%02m%02d")) \
         + linebreak
  def format_event_key (self, event, key = 'when'):
    if Event.field_type[key] != Event.TYPE_DATE:
      raise "ICalendarGenerator.event_key should be given a date key"
    if key not in event:
      return ""
    ans = ""
    for i, value in enumerate (event[key]):
      if self.restricted_daterange is not None and \
         not value.overlaps (self.restricted_daterange):
        continue
      ans += "BEGIN:VEVENT" + linebreak \
          + escape_line ("DTSTAMP:" +
                         datetime.datetime.now ().strftime ("%Y%m%dT%H%M%SZ")) \
          + self.format_daterange (value) \
          + escape_line ("UID:%s-%s%d@edemaine.mit.edu" %
                         (urllib.quote (event['acronym']).replace ('%', 'x'),
                          key, i))
      if key == 'when':
        ans += escape_line ("SUMMARY:" + event['acronym'])
      else:
        ans += escape_line ("SUMMARY:%s %s" % (event['acronym'], key))
      description = event['title'] 
      if key != 'when' or value.arg:
        description += " - " 
        if key != 'when':
          description += key
        description += value.arg
      if 'note' in event:
        description += "\\n" + event['note']
      if 'url' in event:
        description += "\\nURLs: " + ", ".join (event['url'])
      ans += escape_line ("DESCRIPTION:" + description)
      if 'where' in event:
        ans += escape_line ("LOCATION:" +
          IndentForm.default_indent_formatter.format_field_value (
            event, 'where'))
      ##if 'url' in event:
      ##  ans += "URL:%s" % event['url'][0] + linebreak
      ##else:
      ## Apple ICal 2.0 gives the following optional argument for URL,
      ## although it seems redundant according to the standard.
      base, year = Event.acronym_split (event['acronym'])
      ans += escape_line (
               'http://confu.org/' + 
               urllib.quote (base) + '#' +
               urllib.quote (event['acronym']),
               prefix = "URL;VALUE=URI:")
      #ans += escape_line (
      #  "URL:http://theory.csail.mit.edu/~edemaine/events/?exact=" +
      #  urllib.quote (event['acronym']))
      ans += "END:VEVENT" + linebreak
    return ans

  def format_event (self, event):
    return "".join (
      [self.format_event_key (event, date_field)
       for date_field in Event.fields_by_type[Event.TYPE_DATE]])

  def format_eventlist (self, eventlist):
    ## xxx Should really understand (nonfree) ISO 9070 for PRODID
    return "BEGIN:VCALENDAR" + linebreak \
         + "VERSION:2.0" + linebreak \
         + "PRODID:-//Erik Demaine's List of Events//events.cgi ICalendar.py//EN" + linebreak \
         + "X-WR-CALNAME:Erik Demaine's List of Events" + linebreak \
         + "X-WR-CALDESC:Erik Demaine's List of Events" + linebreak \
         + "CALSCALE:GREGORIAN" + linebreak \
         + "".join ([self.format_event (event) for event in eventlist]) \
         + "END:VCALENDAR" + linebreak

default_generator = ICalendarGenerator ()
format_event_key = default_generator.format_event_key
format_event = default_generator.format_event
format_eventlist = default_generator.format_eventlist

def main ():
  print(format_eventlist (IndentForm.indent_parse_file (
                            IndentForm.default_indent_filename)))

if __name__ == '__main__': main ()
