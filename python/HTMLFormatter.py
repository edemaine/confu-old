from __future__ import division
import calendar, functools, operator, re, urllib.parse
import pyweb.HTML as HTML
import Event, DateParse, Maps, Plots

wayback_url = r'http://web.archive.org/web/*/'

google_maps_url = r'http://maps.google.com/maps?oi=map&q=%s'

text_event_link_re = r'\[([^][]*)\]'
text_event_link_rec = re.compile (text_event_link_re)

def event_link_name (event):
  if not isinstance (event, str):
    event = event['acronym']
  #return urllib.parse.quote (event)
  return event

def oddeven (i):
  if i % 2 == 0:
    return 'even'
  else:
    return 'odd'

class HTMLFormatter:
  def __init__ (self, change_url, events = None):
    self.change_url = change_url
    self.events = events
  def css_header (self):
    return HTML.Style ("""\
      TABLE.buttons { border-collapse: collapse; }
      TABLE.buttons TD { border: ridge; padding: 0.3em;
                         background-color: rgb(80%,100%,100%); }
      TABLE.buttons TD.odd { background-color: rgb(80%,100%,80%); }
      A.datelink { color: black; }
      A.location { color: black; }
      TABLE.acronym-bases { border-spacing: 0ex 0.5ex;
                            border: solid; }
      TABLE.acronym-bases TH { text-align: center;
                               padding-left: 1em; padding-right: 1em; }
      TABLE.acronym-bases TD { padding-right: 1em; }
      TABLE.acronym-bases TR.odd { background-color: rgb(85%,85%,85%); }
      DIV.popup { display: none; position: fixed; top: 0px; right: 0px;
                  padding: 0.3em; width: 40%; z-index: 100;
                  border-left: ridge; border-bottom: ridge;
                  background-color: rgb(100%,100%,80%); }
      SPAN.parent:hover DIV.popup { display: block; }
      SPAN.wayback { font-size: small; }
      TABLE.breakdown { border-collapse: collapse; border: solid; }
      TABLE.breakdown TD { border-top: thin solid; border-bottom: thin solid;
                           padding-top: 0.3ex; padding-bottom: 0.3ex;
                           padding-left: 0.5em; padding-right: 0.5em;
                           text-align: right; }
      TABLE.calendar { border-collapse: collapse; }
      TABLE.calendar TD.odd,TD.even { border: ridge; }
      TABLE.calendar TD.odd { background-color: rgb(85%,85%,85%); }
      .highlight { border: solid; background-color: rgb(100%,100%,80%); }
      .paren { font-size: smaller; }

      SPAN.mapbyline { font-size: smaller; }
      SPAN.maperror { font-size: smaller; font-style: italic; }

      CAPTION.month-header { font-size: x-large; font-weight: bold;
                             color: white; background-color: black; }
      A.calbutton { vertical-align: center; color: yellow;
                    padding-left: 0.2em; padding-right: 0.2em;
                    text-decoration: none; background-color: #505050;
                    border-left: solid gray; border-right: solid gray; }
      A.calbutton:hover { background-color: purple; }
""")
      ## The following attempt at relative positioning (popup near source)
      ## failed because I couldn't get absolute x positioning, so the popup
      ## would often go outside the right margin.
      ##SPAN.parent { position: relative }
      ##DIV.popup { display: none; position: absolute; width: inherit; top: -5ex;
      ##            z-index: 100; border: ridge; background-color: silver }
  def highlight_javascript (self):
    return HTML.Script ("""\
      //<![CDATA[
      function decode (text) {
        while ((i = text.indexOf ('%20')) >= 0) {
          text = text.substring (0, i) + ' ' + text.substring (i+3);
        }
        return text;
      }
      function getDivById (id) {
        if (document.getElementById) {
          if (element = document.getElementById (id)) {
            if (element.tagName.toLowerCase () == 'div') {
              return element;
            }
            /* In IE, getElementById returns A with NAME match
             * instead of DIV with ID match.
             */
          } else {
            return null;
          }
        }
        elements = document.getElementsByTagName ('div');
        for (element in elements) {
          element = elements[element];
          if (element.id == id) {
            return element;
          }
        }
        return null;
      }
      highlighted = null;
      function highlight (which) {
        if (highlighted) {
          highlighted.className = '';
        }
        highlighted = getDivById (which);
        if (highlighted) {
          highlighted.className = 'highlight';
        } else {
          highlighted = getDivById (decode (which));
          if (highlighted) {
            highlighted.className = 'highlight';
          }
        }
      }
      function highlight_hash () {
        if (window.location.hash) {
          highlight (window.location.hash.substring (1));
        }
      }
      window.onload = highlight_hash;
      //]]>
""", type = 'text/javascript')
  def format_date1 (self, date):
    if date.a.month == date.b.month:
      if date.a.day == date.b.day:
        x = "%s %d, %d" % \
            (DateParse.month_array[date.a.month], date.a.day, date.a.year)
      else:
        x = "%s %d&ndash;%d, %d" % \
            (DateParse.month_array[date.a.month], date.a.day, date.b.day, date.a.year)
      x = HTML.A (x, href = self.change_url (path = '/calendar',
            month = DateParse.month_array[date.a.month], year = date.a.year),
                     class_ = "datelink")
    else:
      x = HTML.A ("%s %d" % (DateParse.month_array[date.a.month], date.a.day),
                  href = self.change_url (path = '/calendar',
            month = DateParse.month_array[date.a.month], year = date.a.year),
                     class_ = "datelink") + \
          " &ndash; " + \
          HTML.A ("%s %d, %d" % (DateParse.month_array[date.b.month],
                                 date.b.day, date.a.year),
                  href = self.change_url (path = '/calendar',
            month = DateParse.month_array[date.a.month], year = date.a.year),
                  class_ = "datelink")
    return str (x) + HTML.str2html (date.arg)
  def format_date (self, date):
    return "; ".join ([self.format_date1 (part) for part in date])
  def format_text (self, text):
    if self.events is not None:
      def expand_text_event_link (match):
        acronym = match.group (1)
        if self.events.has_acronym (acronym):
          return str (self.format_acronym_link (acronym))
        else:
          return match.group (0)
      text = text_event_link_rec.sub (expand_text_event_link, text)
    return text
  def format_url (self, url):
    return HTML.join ("; ", [
      HTML.A (HTML.str2html (part), href = part) + "&nbsp;" +
      HTML.SPAN ("[" +
        HTML.A (HTML.str2html ('Wayback'),
                href = wayback_url + urllib.parse.quote (part, '/:')) + "]",
        class_ = "wayback")
      for part in url])
  def format_list (self, list):
    def format_part (part):
      data, paren = part
      if paren is None:
        return str (data)
      else:
        return '%s <SPAN CLASS="paren">(%s)</SPAN>' % part
    return ", ".join ([format_part (part) for part in list])
  def format_int_list (self, list):
    totalslist, total, relative = Event.total_int_list (list)
    list = list + totalslist
    table = HTML.Table (class_ = 'breakdown')
    for value, paren in list:
      row = HTML.TR (HTML.TD (value))
      row.append (HTML.TD (paren))
      if total is not None:
        row.append (HTML.TD ('(%.1f%%)' % (100 * value / total)))
        if ' ' in paren:
          prefix = paren[:paren.rindex (' ')]
          while prefix:
            if prefix in relative:
              row.append (HTML.TD ('(%.1f%% relative)' %
                                   (100 * value / relative[prefix])))
              break
            space = prefix.find (' ')
            if space < 0: break
            prefix = prefix[space+1:]
      table.append (row)
    maxlen = max (len (row) for row in table)
    for row in table:
      while len (row) < maxlen:
        row.append (HTML.TD ())
    return table
  def format_link (self, link):
    if self.events is None:
      out = [str (self.format_acronym_link (acronym)) for acronym in link]
    else:
      def maybe_link (acronym):
        if self.events.has_acronym (acronym):
          return str (self.format_acronym_link (acronym))
        else:
          return acronym
      out = [maybe_link (acronym) for acronym in link]
    return ', '.join (out)
  def format_location (self, location):
    all = []
    for address, paren in location:
      address = [x.strip () for x in address.split (',')]
      address = \
        [HTML.A (part, href = google_maps_url % 
                         urllib.parse.quote_plus (', '.join (address[i:])),
                 class_ = 'location')
         for i, part in enumerate (address)]
      address = HTML.join (', ', address)
      if paren is not None:
        address += ' (%s)' % paren
      all.append (address)
    return HTML.join ('; ', all)
  def format_field (self, event, field, value = None):
    if value is None: value = event[field]
    field_type = Event.field_type[field]
    if field_type in self.formatters:
      return self.formatters[field_type] (self, value)
    else:
      return HTML.str2html (str (value))
  def format_field_name (self, event, field, value = None):
    if value is None: value = event[field]
    cell = Event.field_pretty (field, value) + ':'
    cell = cell.replace (' ', '<br>')
    return cell
  def format_event (self, event, map = True, link_up = True):
    if map:
      map = HTML.P (Maps.map_html (event['where']))
    else:
      map = ''
    acronym = event['acronym']
    if link_up:
      base, year = event.acronym_split ()
      if year is not None:
        acronym = self.format_event_acronym_link (base) + ' ' + year
    header = HTML.H3 (
      HTML.A (acronym + ': ' + event['title'],
              name = event_link_name (event)))
    table = HTML.Table ()
    for field in Event.nontitle_fields:
      value = None
      if field not in event:
        if self.events is not None and \
           field == 'sibling' and 'parent' in event:
          value = set ()
          for parent in event['parent']:
            if self.events.has_acronym (parent):
              parent, = self.events.find_acronym (parent)
              if 'child' in parent:
                value.update (parent['child'])
          if acronym in value: value.remove (acronym)
          if not value: continue
          value = sorted (value, key = lambda x: x.lower ())
        else:
          continue
      row = HTML.TR (HTML.TH (self.format_field_name (event, field, value)),
                     HTML.TD (self.format_field (event, field, value)))
      if ' ' in field:
        row['valign'] = 'center'
      else:
        row['valign'] = 'top'
      table.append (row)
    return HTML.Div (header, table, map, id = event['acronym'])
  def format_eventlist (self, eventlist, title = 'Full List', map = True,
                        plots = False):
    if map:
      map = Maps.map_html (
        functools.reduce (operator.concat,
          [event['where'] for event in eventlist if 'where' in event], []))
    else:
      map = ''
    if plots:
      #print 'Content-type: text/html\n'  ## to show font warnings
      Plots.init ()
      plots = Plots.plot_html (eventlist)
    else:
      plots = ''
    header = HTML.H2 (title)
    events = [self.format_event (event, map = False, link_up = False)
              for event in eventlist]
    return HTML.concat (header, map, plots, *events)
  def format_acronym_base (self, base):
    if type (base) == tuple:
      base, event = base
      return HTML.Span (
        HTML.DIV (event['acronym'] + ': ' + event['title'], class_ = 'popup'),
        self.format_acronym_link (base, base.replace (' ', '&nbsp;')),
                                        ## prevent linebreaks
        class_ = 'parent')
    else:
      return self.format_acronym_link (base, base.replace (' ', '&nbsp;'))
                                             ## prevent linebreaks
  def format_acronym_bases (self, bases, title = 'Quick Access'):
    def key (x):
      if type (x) == tuple:
        return x[0].lower ()
      else:
        return x.lower ()
    by_first_letter = {}
    for base in bases:
      if type (base) == tuple:
        first_letter = base[0][:1]
      else:
        first_letter = base[:1]
      if first_letter not in by_first_letter:
        by_first_letter[first_letter] = []
      by_first_letter[first_letter].append (base)
    header = HTML.H3 (title)
    table = HTML.Table (class_ = 'acronym-bases')
    parity = 'even'
    for letter, matching in sorted (by_first_letter.items ()):
      table.append (HTML.TR (
        HTML.TH (letter),
        HTML.TD (HTML.join (', ',
          [self.format_acronym_base (base)
           for base in sorted (matching, key = key)])),
        class_ = parity))
      if parity[0] == 'o':
        parity = 'even'
      else:
        parity = 'odd'
    return header + table

  def format_event_acronym_link (self, event, field, date, help = False):
    acronym = event['acronym']
    link = self.format_acronym_link (acronym)
    if field != 'when':
      link += ' ' + field
    if help:
      return HTML.Span (HTML.DIV (event['title'], class_ = 'popup'), link,
                        class_ = 'parent')
    else:
      return link

  def format_acronym_link (self, acronym, title = None):
    if title is None: title = acronym
    base, year = Event.acronym_split (acronym)
    url = self.change_url (path = '/' + urllib.parse.quote (base))
    if year is not None:
      url += '#' + event_link_name (acronym)
    return HTML.A (title, href = url)

  def format_month (self, year, month, help = False):
    def link (month_offset):
      newyear = year
      newmonth = month + month_offset
      while newmonth > 12:
        newmonth -= 12
        newyear += 1
      while newmonth <= 0:
        newmonth += 12
        newyear -= 1
      return self.change_url (path = '/calendar',
               month = calendar.month_name[newmonth], year = newyear)
    table = HTML.TABLE (class_ = 'calendar')
    table.append (HTML.Caption (
      HTML.A ('&laquo;', href = link (-12), Class = 'calbutton'), ' &nbsp; ',
      HTML.A ('&lsaquo;', href = link (-1), Class = 'calbutton'), ' &nbsp; ',
      ('%s %d' % (calendar.month_name[month], year)).upper (), ' &nbsp; ',
      HTML.A ('&rsaquo;', href = link (+1), Class = 'calbutton'), ' &nbsp; ',
      HTML.A ('&raquo;', href = link (+12), Class = 'calbutton'),
      align = 'top', cellpadding = 1, cellspacing = 1,
      Class = 'month-header'))
    if hasattr (calendar, 'c'):  ## Python 2.5 and above
      table.append (HTML.TR (
        HTML.TH (calendar.day_name[day]) for day in calendar.c.iterweekdays ()))
    else:  ## Python 2.4 and below
      table.append (HTML.TR (
        HTML.TH (calendar.day_name[day]) for day in (6,0,1,2,3,4,5)))
    monthrange = DateParse.DateRange.entire_month (year, month)
    monthevents = self.events.find_overlapping_dates (monthrange)
    day = dict ((day, HTML.TD (str (day) + HTML.BR (), class_ = oddeven (day)))
                for day in range (1, monthrange.b.day+1))
    day[0] = HTML.TD ()
    for event in monthevents:
      for field, date in event.iter_overlaps (monthrange):
        if date.a.month == month:
          a = date.a.day
        else:
          a = monthrange.a.day
        if date.b.month == month:
          b = date.b.day
        else:
          b = monthrange.b.day
        for i in range (a, b+1):
          day[i].append (
            self.format_event_acronym_link (event, field, date, help),
            HTML.BR ())
    for row in calendar.monthcalendar (year, month):
      table.append (HTML.TR ([day[i] for i in row], valign = 'top'))
    return table

  formatters = {
    Event.TYPE_LIST:     format_list,
    Event.TYPE_DATE:     format_date,
    Event.TYPE_TEXT:     format_text,
    Event.TYPE_URL:      format_url,
    #Event.TYPE_INT:      format_int,
    Event.TYPE_INT_LIST: format_int_list,
    Event.TYPE_LINK:     format_link,
    Event.TYPE_LOCATION: format_location,
  }
