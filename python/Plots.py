"""

xxx Once revision control is in, should only update plots for events
that have updated since the PNG plot.

At some point considered using Google Chart API
(http://code.google.com/apis/chart/) but this seems like more effort than
it's worth (especially given limitations).
"""

from __future__ import division

import os
import Event, EventList
import pyweb.HTML as HTML

plot_cache = '/afs/csail.mit.edu/u/e/edemaine/public_html/confu/plots'
plot_url = 'plots/'

fontsize = 'large'

initialized = False
def init ():
  """Initialize matplotlib and pylab.

  This function is called automatically for you by `plot_event`,
  so you shouldn't have to worry about it.
  
  Note: Changes HOME environment variable to the plot_cache,
  because matplotlib requires HOME to be writable by the web server.
  """
  global initialized, matplotlib, pylab
  if initialized: return
  os.environ['HOME'] = plot_cache
  import matplotlib
  matplotlib.use ('Agg')
  #matplotlib.rc ('font', serif = 'Vera')  ## 'Arial'
  matplotlib.rc ('xtick', labelsize = fontsize)
  matplotlib.rc ('ytick', labelsize = fontsize)
  #matplotlib.rc ('axes.formatter', useoffset = False)
  #print 'Content-type: text/html\n'
  #print matplotlib.rcParams
  #matplotlib.rcParams['axes.formatter.useoffset'] = False
  import pylab
  initialized = True

def plot_event (events):
  init ()
  plots = []
  events = [(event.acronym_year (), event) for event in events]
  events.sort ()
  for field in Event.fields_by_type[Event.TYPE_INT_LIST]:
    filename = '%s_%s.png' % (events[0][1].acronym_base (),
                              field.replace (' ', '_'))
    relevant = [event for event in events if field in event[1]]
    if not relevant: continue
    years = [year for year, event in relevant]
    totallist = {}
    total = {}
    for year, event in relevant:
      totallist[year], total[year], relative = event.total_int_list (field)
    totalkeys = \
      set (key for tl in totallist.values () for value, key in tl)

    parens = set (paren or '' for year, event in relevant
                  for value, paren in event[field] + totallist[year])
    for paren in set (parens):
      if (not paren and 'total' in totalkeys) or \
         (paren and 'total ' + paren in totalkeys):
        parens.remove (paren)

    valuesdict = dict((paren or '', []) for paren in parens)
    percentdict = dict((paren or '', []) for paren in parens)
    for year, event in relevant:
      year = year or ''
      for paren in parens:
        valuesdict[paren].append('')
        percentdict[paren].append('')
      for value, paren in event[field] + totallist[year]:
        paren = paren or ''
        if paren not in parens:
          if paren:
            paren = 'total ' + paren
          else:
            paren = 'total'
          assert paren in parens
        valuesdict[paren][-1] = value
        if total[year]:
          percentdict[paren][-1] = 100.0 * value / total[year]
    valueslist = list(valuesdict.items())
    valueslist.sort()
    percentlist = list(percentdict.items())
    percentlist.sort()
    for relative in [False, True]:
      pylab.clf ()
      if relative: valueslist = percentlist
      for paren, values in valueslist:
        pylab.plot (years, values, 'o-', label = paren, linewidth = 2)
      #axes = pylab.Axes (pylab.gcf (), [0,0,0,0])
      #axes.autoscale_view ()
      #formatter = matplotlib.ticker.FuncFormatter (lambda x, pos: str (x))
      #formatter = matplotlib.ticker.OldScalarFormatter ()
      #axes.xaxis.set_major_formatter (formatter)
      #axes.xaxis.set_minor_formatter (formatter)
      #pylab.axes (axes)
      axes = pylab.gca()
      axes.get_xaxis().get_major_formatter().set_useOffset(False)
      pylab.xlabel ('year')
      if relative:
        pylab.ylabel (field.replace (' count', '') + ' percentage')
      else:
        pylab.ylabel (field)
      pylab.legend (loc = (0.85,0.4),
        prop = matplotlib.font_manager.FontProperties (
          #family = 'Georgia',
          size = fontsize))
      if relative: filename = 'relative_' + filename
      pylab.savefig (os.path.join (plot_cache, filename), dpi = 72)
      plots.append (plot_url + filename)
  return plots

def plot_html (events):
  if not events: return ''
  plots = plot_event (events)
  plotpairs = zip (plots[::2], plots[1::2])
  return HTML.P (HTML.Table (
    HTML.TR (HTML.TD (HTML.IMG (src = a)), HTML.TD (HTML.IMG (src = b)))
    for a, b in plotpairs))

def test ():
  init ()
  import IndentForm
  events = IndentForm.IndentParser ().cached_parse_file (
    IndentForm.default_indent_filename)
  print(plot_event (events.find_acronym_base ('SODA')))
  print(plot_event (events.find_acronym_base ('SoCG')))

if __name__ == '__main__': test ()
