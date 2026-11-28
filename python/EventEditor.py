import Tkinter
import Event, IndentForm

field_height = {
  "title": 2,
  "url": 2,
  "note": 4,
  "info": 4,
  "topic": 1,
  "tag": 1
}
field_width = 70

class Editor (Tkinter.Frame):
  def __init__ (self, *args, **dict):
    apply (Tkinter.Frame.__init__, (self,) + args, dict)
    self.texts = {}
    row = 0
    for field in Event.all_fields:
      label = Tkinter.Label (self, text = Event.field_pretty (field) + ":")
      label.grid (row = row, column = 0, sticky = "e")
      height = field_height.get (field, 1)
      self.texts[field] = Tkinter.Text (self, width = field_width,
                                        height = height)
      self.texts[field].grid (row = row, column = 1)
      if field_height.has_key (field):
        vscrollbar = Tkinter.Scrollbar (self, orient = "vertical",
                                        command = self.texts[field].yview,
                                        width = 10)
        self.texts[field].configure (yscrollcommand = vscrollbar.set)
        vscrollbar.grid (row = row, column = 2, sticky = "nsw")
      row = row + 1

  def event (self):
    parser = IndentForm.IndentParser ()
    event = Event.Event ()
    for field in Event.all_fields:
      s = self.texts[field].get ("1.0", "end")
      if s.strip ():
        parser.parse_field (event, field, s)
    return event

  def set (self, field, value):
    self.texts[field].delete ("1.0", "end")
    self.texts[field].insert ("1.0", value)

  def append (self, field, value):
    self.texts[field].insert ("end", value)

  def get (self, field):
    return self.texts[field].get ("1.0", "end")

  def read_event (self, event):
    self.clear ()
    for field in Event.all_fields:
      if event.has_key (field):
        self.texts[field].insert ("1.0", event.str_entry (field))

  def clear (self):
    for field in Event.all_fields:
      self.texts[field].delete ("1.0", "end")

  def preview (self):
    print "-preview-"
    print IndentForm.indent_format_event (self.event ()),
    print "-end-"

class EditorWithButtons (Tkinter.Frame):
  def __init__ (self, *args, **dict):
    apply (Tkinter.Frame.__init__, (self,) + args, dict)
    self.editor = Editor (self)
    self.editor.pack (side = "bottom")
    self.buttons = Tkinter.Frame (self)
    self.preview_button = Tkinter.Button (self.buttons, text = "Preview",
                                          command = self.editor.preview)
    self.preview_button.pack (side = "left")
    self.clear_button = Tkinter.Button (self.buttons, text = "Clear",
                                        command = self.editor.clear)
    self.clear_button.pack (side = "left")
    self.buttons.pack (side = "bottom", fill = "x", expand = 1)
