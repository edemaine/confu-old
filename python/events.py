#!/usr/bin/python3
import datetime, sys, urllib.parse
from pyweb import CGI, HTML
import DateParse, Event, EventList, HTMLFormatter, ICalendar, IndentForm

#print("Content-type: text/plain\n")

maintainer_url = 'http://erikdemaine.org/'
maintainer_name = 'Erik Demaine'

def change_url (cgi, **changes):
  """``path = blah`` is special"""
  path = cgi.path_info ()
  if 'path' in changes:
    if changes['path'] is None:
      path = ''
    else:
      path = changes['path']
  if path != '/calendar':
    changes['month'] = None
    changes['year'] = None
  options = dict ((key, cgi.fields.getfirst (key))
                  for key in cgi.fields.keys ())
  options.update (changes)
  if 'path' in changes: del options['path']
  for key, value in list(options.items ()):
    if value is None:
      del options[key]
  url = cgi.unindex_self_url ()
  if url.endswith ('/') and path.startswith ('/'): path = path[1:]
  url += urllib.parse.quote (path)
  if options: url += '?' + urllib.parse.urlencode (options)
  return url

def calendar_form (cgi):
  now = datetime.date.today ()
  form = HTML.Form (action = change_url (cgi, path = '/calendar'),
                    method = 'GET')
  if 'month' in cgi.fields:
    month = cgi.fields.getfirst ('month')
  else:
    month = DateParse.month_array[now.month]
  if 'year' in cgi.fields:
    year = int (cgi.fields.getfirst ('year'))
  else:
    year = now.year
  month_index = DateParse.parse_month (month)
  form.append (
    "Calendar for ",
    HTML.Select (
      [HTML.Option (m) for m in DateParse.month_array[1:month_index]] + 
      [HTML.Option (month, selected = True)] +
      [HTML.Option (m) for m in DateParse.month_array[month_index+1:]],
      name = 'month'
    ),
    HTML.Select (list(map (HTML.Option, range (year - 5, year))) + 
                 [HTML.Option (year, selected = True)] +
                 list(map (HTML.Option, range (year + 1, year + 6))),
                 name = 'year'),
    " &nbsp;&nbsp;&nbsp; ",
    HTML.Input (type = 'submit', value = 'Generate'),
    HTML.Input (type = 'reset'))
  form.submit = ''
  return form

def search_form (cgi):
  form = HTML.Form (action = cgi.unindex_self_url (), method = "GET")
  form.append (
    "Search for keywords ",
    HTML.Input (type = 'text', name = 'keywords'),
    " in ",
    HTML.Select (
      [HTML.Option (option)
       for option in ['any field', #'due', 'when',
                      'where',
                      #'accept', 'final', #'hotel', 'register',
                      'title', 'URL', 'note',
                      #'tags',
                     ]],
      name = 'where'),
    " sorted by ",
    HTML.Select (
      [HTML.Option (option) for option in
        ['acronym', 'title', 'due', 'when', 'accept', 'final', 'hotel',
         'register', 'topic']],
      name = 'sortby'),
    " &nbsp;&nbsp;&nbsp; ")
  if 'search' in cgi.fields:
    form.append (HTML.Input (type = 'submit',
                             name = 'search', value = 'New Search'))
  else:
    form.append (HTML.Input (type = 'submit',
                             name = 'search', value = 'Fetch'))
  form.append (HTML.Input (type = 'reset'))
  form.append (HTML.BR (),
    "&nbsp;" * 10,
    HTML.Em ("Note: Searching for nothing will return all events, sorted as you like."))
  form.append (HTML.BR (),
    ##HTML.Input (type = 'checkbox', name = 'past_filter', value = '1'),
    "Filter for events with dates no earlier than",
    HTML.Input (type = 'text', name = 'past_day', size = 3),
    "days,",
    HTML.Input (type = 'text', name = 'past_month', size = 3),
    "months, and",
    HTML.Input (type = 'text', name = 'past_year', size = 3),
    "years in the past.")
  form.append (HTML.BR (),
    ##HTML.Input (type = 'checkbox', name = 'future_filter', value = '1'),
    "Filter for events with dates no later than",
    HTML.Input (type = 'text', name = 'future_day', size = 3),
    "days,",
    HTML.Input (type = 'text', name = 'future_month', size = 3),
    "months, and",
    HTML.Input (type = 'text', name = 'future_year', size = 3),
    "years in the future.")
  form.append (HTML.BR (),
    HTML.Input (type = 'checkbox', name = 'subfilter', value = '1'),
    "Subfilter: include entries that match filters, not whole events.")
  form.append (HTML.BR (),
    HTML.Input (type = 'checkbox', name = 'ical', value = '1'),
    "Generate iCalendar")
  form.submit = ''
  return form

def cgi_main (req = None):
  sys.stderr = sys.stdout
  cgi = CGI.CGI (req)
  cgi.cgitb ()

  all_events = \
    IndentForm.indent_cached_parse_file (IndentForm.default_indent_filename)
  formatter = HTMLFormatter.HTMLFormatter (
                lambda **args: change_url (cgi, **args), all_events)

  title = HTML.Title ("Erik Demaine's List of Events")
  head = HTML.Head (title, formatter.css_header ())
  body = HTML.Body (HTML.H1 (
    HTML.A (maintainer_name, href = maintainer_url) + "'s " +
    HTML.A ("List of Events", href = change_url (cgi, path = None))))
  page = HTML.HTML (head, body)

  buttons = HTML.TR ()
  buttons.append (HTML.TD (HTML.A ("Disclaimer", href = "disclaimer.html")))
  if 'help' in cgi.fields:
    buttons.append (HTML.TD (
      HTML.A ("Turn off help bubbles",
              href = change_url (cgi, help = None)),
      class_ = 'odd'))
  else:
    buttons.append (HTML.TD (
      HTML.A ("Turn on help bubbles",
              href = change_url (cgi, help = '1')),
      class_ = 'odd'))
  body.append (HTML.Table (buttons, class_ = 'buttons'), HTML.BR ())
  body.append (calendar_form (cgi))
  body.append (search_form (cgi))

  path = cgi.path_info ().lstrip ('/\\')
  if path in ['calendar', 'ical']:
    mode = path
  elif 'ical' in cgi.fields:
    mode = 'ical'
  else:
    mode = None

  ## Search criteria
  highlight = None
  if (path and mode != path) or 'acronymbase' in cgi.fields:
    if mode is None: mode = 'acronymbase'
    if 'acronymbase' in cgi.fields:
      base = cgi.fields.getfirst ('acronymbase')
      events = EventList.EventList (all_events.find_acronym_base (base))
    else:
      base = path
      events = EventList.EventList (all_events.find_acronym_base (base))
      if not events:
        base, year = Event.acronym_split (path)
        events = EventList.EventList (all_events.find_acronym_base (base))
        if events:
          return cgi.redirect (change_url (cgi,
            path = '/' + urllib.parse.quote (base) + '#' + urllib.parse.quote (path)))
    events.sort ()
    events.reverse ()
    title.body[0] += ': ' + base
  elif 'acronym' in cgi.fields:
    if mode is None: mode = 'acronym'
    try:
      events = EventList.EventList (
        all_events.find_acronym (cgi.fields.getfirst ('acronym')))
    except KeyError:
      events = EventList.EventList ()
    title.body[0] += ': ' + cgi.fields.getfirst ('acronym')
  elif 'search' in cgi.fields:
    if mode is None: mode = 'search'
    if 'where' not in cgi.fields or \
       cgi.fields.getfirst ('where') == 'any field':
      where = None
    else:
      where = cgi.fields.getfirst ('where')
    events = all_events
    if cgi.fields.getfirst ('keywords', '') != '':
      events = EventList.EventList (events.find_keywords (cgi.fields.getfirst ('keywords'), where))
      message = "%d event%s match &lsquo;%s&rsquo;" % \
                (len (events), 's' * (len (events) != 1),
                 cgi.fields.getfirst ('keywords'))
    else:
      message = "All %d events" % len (events)
    #events = events.split (cgi.fields.getfirst ('sortby'))
    events.sort (cgi.fields.getfirst ('sortby'))
    title.body[0] += ': Search Results'
  else:
    events = all_events

  if cgi.fields.getfirst ('past_year', '') or \
     cgi.fields.getfirst ('past_month', '') or \
     cgi.fields.getfirst ('past_day', '') or \
     cgi.fields.getfirst ('future_year', '') or \
     cgi.fields.getfirst ('future_month', '') or \
     cgi.fields.getfirst ('future_day', ''):
    now = datetime.date.today ()
    if cgi.fields.getfirst ('past_year', '') or \
       cgi.fields.getfirst ('past_month', '') or \
       cgi.fields.getfirst ('past_day', ''):
      if cgi.fields.getfirst ('past_year', ''):
        year = now.year - int (cgi.fields.getfirst ('past_year'))
      else:
        year = now.year
      if cgi.fields.getfirst ('past_month', ''):
        month = now.month - int (cgi.fields.getfirst ('past_month'))
      else:
        month = now.month
      year += (month-1) // 12
      month = (month-1) % 12 + 1
      a = now.replace (year = year, month = month)
      a -= datetime.timedelta (days = int (cgi.fields.getfirst ('past_day', 0)))
    else:
      a = datetime.date.min
    if cgi.fields.getfirst ('future_year', '') or \
       cgi.fields.getfirst ('future_month', '') or \
       cgi.fields.getfirst ('future_day', ''):
      if cgi.fields.getfirst ('future_year', ''):
        year = now.year + int (cgi.fields.getfirst ('future_year'))
      else:
        year = now.year
      if cgi.fields.getfirst ('future_month', ''):
        month = now.month + int (cgi.fields.getfirst ('future_month'))
      else:
        month = now.month
      year += (month-1) // 12
      month = (month-1) % 12 + 1
      b = now.replace (year = year, month = month)
      b += datetime.timedelta (days = int (cgi.fields.getfirst ('future_day', 0)))
    else:
      b = datetime.date.max
    daterange = DateParse.DateRange (a, b)
    events = events.find_overlapping_dates (daterange)
  else:
    daterange = None

  ## Rendering options
  if mode == 'ical':
    cgi.header (content_type = ICalendar.content_type)
    if 'subfilter' in cgi.fields:
      generator = \
        ICalendar.ICalendarGenerator (restricted_daterange = daterange)
    else:
      generator = ICalendar.ICalendarGenerator ()
    cgi.write (generator.format_eventlist (events))
    return
  elif mode == 'calendar':
    #body.append (EventCal.make (cgi.fields.getfirst ('month'), cgi.fields.getfirst ('year')).annotate (events).htmlgen ())
    body.append (formatter.format_month (
      int (cgi.fields.getfirst ('year')),
      DateParse.parse_month (cgi.fields.getfirst ('month')),
      'help' in cgi.fields))
  elif mode == 'acronymbase':
    head.append (formatter.highlight_javascript ())
    body.append (formatter.format_eventlist (events,
      base + " " +
      HTML.join (", ",
        [HTML.A (event.acronym_year (),
           href = "#" + HTMLFormatter.event_link_name (event['acronym']),
           onclick = "javascript:highlight ('%s')" % event['acronym'])
         for event in events]),
      plots = True))
  elif mode == 'acronym':
    body.append (formatter.format_event (events[0]))
  elif mode == 'search':
    #if len (ans) > 2:
    #  events.table_of_links ("Overview of %s sorted by `%s'" %
    #                         (message, cgi.fields.getfirst ('sortby')),
    #                         cgi.fields.getfirst ('sortby'))
    #  events.table_of_links ("Detailed view of %s sorted by `%s'" %
    #                         (message, cgi.fields.getfirst ('sortby')),
    #                         cgi.fields.getfirst ('sortby'))
    #else:
    body.append (formatter.format_eventlist (events, message))
  elif events is all_events:
    if 'help' in cgi.fields:
      body.append (formatter.format_acronym_bases (
        events.acronym_bases_with_latest ()))
    else:
      body.append (formatter.format_acronym_bases (events.acronym_bases ()))
  else:
    body.append (formatter.format_eventlist (events))

  cgi.header (content_type = 'text/html; charset=utf-8')
  cgi.write (page)

if __name__ == '__main__': cgi_main ()
