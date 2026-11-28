import calendar, datetime, re, sys
calendar.setfirstweekday (calendar.SUNDAY)

named_rec = re.compile ("\?P<[^<>]*>")
def suffix (re, what = "2"):
  return named_rec.sub (lambda o, what = what:
                          o.group()[:-1] + what + o.group()[-1], re)

month_dict = {
  'jan': 1, 'january': 1,
  'feb': 2, 'february': 2,
  'mar': 3, 'march': 3,
  'apr': 4, 'april': 4,
  'may': 5,
  'jun': 6, 'june': 6,
  'jul': 7, 'july': 7,
  'aug': 8, 'august': 8,
  'sep': 9, 'sept': 9, 'september': 9,
  'oct': 10, 'october': 10,
  'nov': 11, 'november': 11,
  'dec': 12, 'december': 12
}
month_array = [None,
               "January", "February", "March", "April", "May", "June", "July",
               "August", "September", "October", "November", "December"]

month_re = r"(?P<month>jan|january|feb|february|mar|march|apr|april|may|jun|june|jul|july|aug|august|sep|sept|september|oct|october|nov|november|dec|december)"
day_re = r"(?P<day>\d|[12]\d|3[01])(?:[-\s]*(?:st|nd|rd|th))?"
monthday_re = r"(?P<monthday>" + \
              suffix (month_re + r"[,\s]+" + day_re, "A") + r"(?P<A>)|" + \
              suffix (day_re + r"[,\s]+" + month_re, "B") + r"(?P<B>))"
year_re = r"(?P<year>\d\d\d\d|'?\d\d)"
yearsep_re = r"(\s+|\s*[,.]\s*)"
begin_re = r"\b"  ## matches too much: r"(\D(?=\d)|[^a-zA-Z](?=[a-zA-Z])|^)"
end_re = r"((?=\D)|$)"
date_re = begin_re + monthday_re + yearsep_re + year_re + end_re

dash_re = r"(?P<dash>\s*(-+|&+|,|and|to|until|thru|through|\.\s*(\.\s*)+)\s*)"
dayrange_re = r"(?P<dayrange>" + day_re + dash_re + suffix (day_re) + r")"
daterange_re = begin_re + r"(" + \
               suffix (monthday_re + r"(" + dash_re +
                       suffix (monthday_re, "2"), "X") + r")?(?P<X>)|" + \
               suffix (month_re + r"\s+" + dayrange_re, "Y") + r"(?P<Y>)|" + \
               suffix (dayrange_re + r"\s+" + month_re, "Z") + r"(?P<Z>))" + \
               yearsep_re + year_re + end_re
with_arg_re = r"\s*(\([^()]*\))\s*$"

date_rec = re.compile (date_re, re.IGNORECASE)
daterange_rec = re.compile (daterange_re, re.IGNORECASE)
with_arg_rec = re.compile (with_arg_re, re.IGNORECASE)

class ParseError (Exception):
  pass

def parse_month (month):
  return month_dict[month.lower ()]

class DateRange:
  """A range of dates or datetimes.

  A single date or datetime is represented by `a` equalling `b`.
  """
  def __init__ (self, a, b):
    self.a = a
    self.b = b
  def __eq__ (a, b):
    if not isinstance (b, DateRange):
      return False
    return a.a == b.a and a.b == b.b
  def __cmp__ (a, b):
    if not isinstance (b, DateRange):
      raise ValueError ('cannot compare DateRange to %s' % type (b))
    return cmp ((a.a, a.b), (b.a, b.b))

  @classmethod
  def parse (DateRange, date, complete = True):
    match = daterange_rec.match (date)
    if match is None:
      raise ParseError ("Confusing date %r" % date)
    unmatched = date[match.end():].strip ()
    if complete and unmatched != "":
      raise ParseError ("Extra garbage %r after date" % unmatched)
    groups = match.groupdict ()
    if groups["X"] is not None:
      if groups["AX"] is not None:
        month1 = groups["monthAX"]
        day1 = groups["dayAX"]
      else:
        month1 = groups["monthBX"]
        day1 = groups["dayBX"]
      if groups["A2X"] is not None:
        month2 = groups["monthA2X"]
        day2 = groups["dayA2X"]
      elif groups["B2X"] is not None:
        month2 = groups["monthB2X"]
        day2 = groups["dayB2X"]
      else:
        month2 = month1
        day2 = day1
    elif groups["Y"] is not None:
      month1 = groups["monthY"]
      month2 = month1
      day1 = groups["dayY"]
      day2 = groups["day2Y"]
    elif groups["Z"] is not None:
      month1 = groups["monthZ"]
      month2 = month1
      day1 = groups["dayZ"]
      day2 = groups["day2Z"]
    year = int (groups["year"])
    if year < 100:
      if year < 20:
        year = 2000 + year
      else:
        year = 1900 + year
    return \
      DateRange (
        a = datetime.date (
              month = parse_month (month1), day = int (day1), year = year),
        b = datetime.date (
              month = parse_month (month2), day = int (day2), year = year)
      ), unmatched

  @classmethod
  def entire_month (DateRange, year, month):
    day, ndays = calendar.monthrange (year, month)
    return DateRange (a = datetime.date (day=1, month=month, year=year),
                      b = datetime.date (day=ndays, month=month, year=year))

  def overlaps (self, other):
    if isinstance (other, datetime.date):
      return self.a <= other <= self.b
    elif isinstance (other, DateRange):
      return not (self.b < other.a or other.b < self.a)
    else:
      raise ValueError ("DateRange.overlaps requires a Date or DateRange")

  def american (self, hyphen = "-", long_hyphen = " - "):
    if self.a.month == self.b.month:
      if self.a.day == self.b.day:
        return "%s %d, %d" % (month_array[self.a.month], self.a.day,
                              self.a.year)
      else:
        return "%s %d%s%d, %d" % (month_array[self.a.month], self.a.day,
                                  hyphen, self.b.day, self.a.year)
    else:
      return "%s %d%s%s %d, %d" % (month_array[self.a.month], self.a.day,
                                   long_hyphen, month_array[self.b.month],
                                   self.b.day, self.a.year)
  __str__ = american

class DateRangeWithArg (DateRange):
  @classmethod
  def parse (DateRangeWithArg, s):
    self, unmatched = DateRange.parse (s, complete = False)
    if unmatched == '':
      self.arg = ''
    else:
      match = with_arg_rec.match (unmatched)
      if match is None:
        raise ParseError ("Invalid ending parenthesis expression %r" %
                          unmatched)
      self.arg = ' ' + match.group (1)
    return self
  def american (self, hyphen = "-", long_hyphen = " - "):
    return DateRange.american (self, hyphen, long_hyphen) + self.arg
  __str__ = american
  def __cmp__ (a, b):
    return cmp ((a.a, a.b, a.arg), (b.a, b.b, b.arg))

def find_date_spans (line):
  return (match.span () for match in date_rec.finditer (line))
def find_daterange_spans (line):
  return (match.span () for match in daterange_rec.finditer (line))
