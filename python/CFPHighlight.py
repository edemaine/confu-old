"""
CHECKPOINT 1 TO DO:
 - Saving into events file (probably want to make a full-fledged events-file
   class to support this--including file locking [even emacs style? vim too]--
   don't forget to backup :->)
 - Reading from a real mail file, and buttons for traversing multiple emails
   [in addition to the existing pipe program, mail2event]
 - Handling or marking mail in the file so that it's clear it's dealt with
   - But option of not marking an email that hasn't been dealt with or isn't
     a CFP
   - Perhaps actually delete the email, in addition to storing the CFP in
     Notes/Events/CFPs.
   - But keep in mind that there may be multiple CFPs in one email.
     They are presumably separatable somehow, e.g., in na-digest there is
     a ------------------------------ and From: /Date: /Subject: lines.
 - Support for multiple dates (various deadlines)

CONVENIENCE TO DO:
 - Match dates over multiple lines?  Not sure whether worthwhile
 - Page-up and page-down bindings (anywhere -> scrolls main text)
 - Editor should be able to Capitalize, lowercase, and uppercase words
   (as I would in emacs--for those annoying allcaps titles)
 - Include times (e.g., 17:00 EST) in date matching, if a decent matcher
 - Allow editing of existing info/events file (should be pretty trivial)
 - In particular, should be able to lookup and update an existing entry
   using a new CFP; stealing the topic from an old year?
 - Undo feature (ctrl-z), in particular for clear operations
 - Highlighting of URLs; perhaps clicking on them automatically adds to URL
   section (can leave it in text popup, though, for things like "www.foo.com")
 - URLs should be double-clickable, either in text or in field,
   to visit them with a webbrowser... could also cut&paste into buffer for
   highlighting/grabbing
 - Some kind of guessing whether an email in a box is a CFP (nonconservative);
   else skip
"""

import Tkinter, re, sys
import DateParse, Event, EventEditor

keywords_re = r"notification|acceptance|rejection|camera[-\s]*ready|submissions?|submit(ted)?|registration|hotel"
keywords_rec = re.compile (keywords_re, re.IGNORECASE)
doublespace_re = r"\s{2,}"
doublespace_rec = re.compile (doublespace_re)
otherspace_re = r"(?! )\s"
otherspace_rec = re.compile (otherspace_re)

class Highlighter (Tkinter.Frame):
  height = 35
  def __init__ (self, *args, **dict):
    if dict.has_key ("height"):
      self.height = dict["height"]
      del dict["height"]
    apply (Tkinter.Frame.__init__, (self,) + args, dict)
    self.event_editor_with = EventEditor.EditorWithButtons (self)
    self.event_editor_with.pack (side = "left", fill = "y")
    self.event_editor = self.event_editor_with.editor
    self.textarea = Tkinter.Text (self, width = 80, height = self.height,
                                  wrap = "char", state = "disabled")
    self.textarea.tag_configure ("date", background = "yellow")
    self.textarea.tag_bind ("date", "<Button>", self._click_date)
    self.textarea.tag_configure ("keyword", background = "green")
    self.textarea.pack (side = "left")
    self.vscrollbar = Tkinter.Scrollbar (self, orient = "vertical",
                                         command = self.textarea.yview)
    self.textarea.configure (yscrollcommand = self.vscrollbar.set)
    self.vscrollbar.pack (side = "left", fill = "y")
    self.datemenu = Tkinter.Menu (self.textarea, tearoff = 0,
                                  title = "Set Date")
    for field in Event.all_fields:
      if Event.field_type[field] != Event.TYPE_DATE: continue
      self.datemenu.add_command (label = field, command =
                                 lambda self = self, field = field:
                                   self._set_date (field))
    self.textmenu = Tkinter.Menu (self.textarea, tearoff = 0,
                                  title = "Add Text")
    for field in Event.all_fields:
      if Event.field_type[field] != Event.TYPE_TEXT: continue
      self.textmenu.add_command (label = field, command =
                                 lambda self = self, field = field:
                                   self._add_text (field))
    self.textarea.bind ("<Button>", self._hide_menus, add = 1)
    self.textarea.bind ("<ButtonRelease>", self._possible_select, add = 1)
    self.clear ()

  def _click_date (self, e):
    self._hide_menus (e)
    ## This finding algorithm assumes that dates span only one line
    desired = self.textarea.index ("@%d,%d" % (e.x, e.y))
    bol = self.textarea.index ("@%d,%d linestart" % (e.x, e.y))
    begin, end = self.textarea.tag_nextrange ("date", bol)
    while self.textarea.compare (end, "<=", desired):
      begin, end = self.textarea.tag_nextrange ("date", bol)
    self._clicked_date = self.textarea.get (begin, end)
    ## Crashes: self.datemenu.tk_popup (e.x, e.y)
    self.datemenu.post (self.textarea.winfo_rootx () + e.x,
                        self.textarea.winfo_rooty () + e.y)
    self._dont_hide_menus = 1  ## because we just hid them above

  def _hide_menus (self, e):
    if not self._dont_hide_menus:
      self.datemenu.unpost ()
      self.textmenu.unpost ()
    else:  ## In case _click_date was just called, that takes priority
      self._dont_hide_menus = 0

  def _set_date (self, type):
    american, unmatched = \
      DateParse.DateRange.parse (self._clicked_date).american ()
    self.event_editor.set (type, american)

  def _possible_select (self, e):
    sel_range = self.textarea.tag_nextrange ("sel", "1.0")
    if len (sel_range) >= 2:
      self._selection = apply (self.textarea.get, sel_range)
      ## Crashes: self.textmenu.tk_popup (e.x, e.y)
      self.textmenu.post (self.textarea.winfo_rootx () + e.x,
                          self.textarea.winfo_rooty () + e.y)

  def _add_text (self, type):
    self.event_editor.append (
      type,
      otherspace_rec.sub (" ", doublespace_rec.sub (" ", self._selection))
        .strip ())

  def clear (self):
    self.lines = []
    self.reset ()
  def reset (self):
    self._dont_hide_menus = 0
    self._clicked_date = None
    self.datemenu.unpost ()
    self.textmenu.unpost ()
    self._update_textarea ()

  def _update_textarea (self):
    self.textarea.configure (state = "normal")
    self.textarea.delete ("1.0", "end")
    linenum = 1
    for line in self.lines:
      self.textarea.insert ("end", line)
      for begin, end in DateParse.find_daterange_spans (line):
        #print "Found date:", line[begin:end]
        self.textarea.tag_add ("date", "%d.%d" % (linenum, begin),
                                       "%d.%d" % (linenum, end))
      match = keywords_rec.search (line)
      while match is not None:
        begin, end = match.span ()
        self.textarea.tag_add ("keyword", "%d.%d" % (linenum, begin),
                                          "%d.%d" % (linenum, end))
        match = keywords_rec.search (line, end)
      linenum = linenum + 1
    self.textarea.configure (state = "disabled")

  def readfile (self, file):
    if file == "-":
      file = sys.stdin
    elif type (file) == type (''):
      file = open (file, "r")
    self.lines = file.readlines ()
    file.close ()
    self.reset ()

def main ():
  if len (sys.argv) <= 1:
    print """Usage: python CFPHighlight.py <filename>"""
    sys.exit ()
  cfp = Highlighter (None)
  cfp.pack ()
  cfp.readfile (sys.argv[1])
  cfp.mainloop ()

if __name__ == '__main__': main ()
