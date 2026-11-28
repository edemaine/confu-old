#!/usr/bin/perl -w
# To do, for which I've had requests:
#
# To do, which I've never run into as being important:
# - Add a checkbox somewhere to allow removal of old events.  I guess this only
#   applies to the search.  If enabled (which it is by default), remove
#   everything for which "when" has happened.  Also, if sorting by due, remove
#   everything for which "due" has happened...
#   OR at least put a line between old and new stuff in overview when sorting 
#      by a date field
# - Allow searching on date fields (and notes field?)
# - Add support for specifying "and the following n months" for various n,
#   to get many calendars at once
# - Add support for restricting searches: the restrict button is commented out;
#   the hard part is to remember previous searches
# - Allow whole word searches too

##BEGIN { print "Content-type: text/html\n\n"; }

use strict;
use CGI ':standard';

# Find our home.
BEGIN {
  my $zero = $0;
  while (-l $zero) {
    my $nextzero = readlink $zero;
    if (substr ($nextzero, 0, 1) eq "/") {
      $zero = $nextzero;
    } elsif ($zero =~ m#^(.*)/#) {
      $zero = "$1/$nextzero";
    } else {
      $zero = $nextzero;
    }
  }
  if ($zero =~ m#(.*)/\w+#) {
    push @INC, $1;
  } else {
    push @INC, '.';
  }
}

use Event;
use EventList;
use EventCal;
use DateRange;

$| = 1;
print header (-charset => 'utf8'),
  start_html ("Erik Demaine's List of Events"), "\n",
  h1 (a ({'href' => "http://erikdemaine.org/"}, "Erik Demaine") .
      "'s List of Events"), "\n\n",
  a ({'href' => 'disclaimer.html'}, "Disclaimer"), "\n";
$| = 0;
close STDERR;
open STDERR, ">&STDOUT";

eval {
  my $events = EventList::read ("/afs/csail.mit.edu/u/e/edemaine/Projects/Events/data/events");
  # In the start_form's below, could remove the (argument) to get method=POST

  my $curryear = EventCal::this_year ();
  print start_form (-method => 'GET'), "Calendar for ",
    popup_menu ('-name' => 'month', '-values' => $DateRange::months,
                '-default' => EventCal::this_month_name ()), "\n",
    popup_menu ('-name' => 'year',
                '-values' => [ map { $curryear+$_-5 } (1..11) ],
                '-default' => $curryear),
    submit ('Generate'), "\n", reset ('This month'), br, "\n";

  print start_form ('-method' => 'GET'),
        "Search for keywords ", textfield ('keywords'), "\n",
        " in ", popup_menu ('-name' => 'where',
                   '-values' => ['any field', #'due', 'when',
                                 'where',
                                 #'accept', 'final', #'hotel', 'register',
                                 'title', 'URL', 'note'
                                 #'tags'
                                ]),
        " sorted by ",
        popup_menu ('-name' => 'sortby',
                    '-values' => ['title', 'due', 'when', 'accept',
                                  'final', 'hotel', 'register', 'topic']),
        "\n";
  if (defined param ('Fetch') || defined param ('New Search')) {
    #print submit ('Restrict'), "\n", submit ('New Search'), "\n";
    print submit ('New Search'), "\n";
  } else {
    print submit ('Fetch'), "\n";
  }
  print reset, "\n";
  print "<BR>", "&nbsp;" x 10,
    "<I>Note: Searching for nothing will return all events, sorted as you like.</I>\n";
  print end_form, "\n\n";
  if (defined param ('exact')) {
    $events->find_abbrev (param ('exact'))->print ("Particular Event");
  } elsif (defined param ('prefix')) {
    my $prefix = param ('prefix');
    my ($ans, $suffixes) = $events->find_abbrev_prefix ($prefix);
    $ans = $ans->reverse ();
    @$suffixes = reverse @$suffixes;
    $ans->print ($prefix . " " . join (", ",
        map { a ({'href' => "#$prefix$_"}, "$_") } @$suffixes));
  } elsif (defined param ('Fetch') || defined param ('New Search')) {
    my $where = param ('where');
    $where = undef if defined $where && $where eq 'any field';
    my $ans = $events->find_keywords (param ('keywords'), $where)
                     ->split (param 'sortby')->sort (param 'sortby');
    if (scalar ($ans->list ()) > 2) {
      $ans->table_of_links (
        (param ('keywords') eq '' ?
         "Overview of events sorted by " . param ('sortby') :
         "Overview of search results for `" . param ('keywords') . "'" .
         " sorted by " . param ('sortby')),
        param ('sortby'));
      $ans->print (
        (param ('keywords') eq '' ?
         "Detailed list of events sorted by " . param ('sortby') :
         "Detailed search results for `" . param ('keywords') . "'" .
         " sorted by " . param ('sortby')),
        param ('sortby'));
    } else {
      $ans->print ("Search results for `" . param ('keywords') . "'");
    }
  } elsif (defined param ('Generate')) {
    EventCal::make (param ('month'), param ('year'))
      ->annotate ($events)->print ();
  } else {
    $events->prefix_searches ();
    #$events->table_of_links ();
    #$events->print ();
  }
};
print "Error: $@\n" if $@;
print "\n", end_html, "\n";
exit 0;

sub crash {
  my ($s) = @_;
  print <<END
Error: $s

</BODY>
</HTML>
END
}
