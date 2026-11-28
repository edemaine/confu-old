package EventCal;
# Use cal to make a nice table of event due dates and such
# Sample outputs of cal 2 1999:
# 
#        February 1999      
# Sun Mon Tue Wed Thu Fri Sat  
#      1   2   3   4   5   6
#  7   8   9  10  11  12  13
# 14  15  16  17  18  19  20
# 21  22  23  24  25  26  27
# 28
# [OSF1 daisy V4.0 878 alpha]
#
# --or--
#
#    February 1999
#  S  M Tu  W Th  F  S
#     1  2  3  4  5  6
#  7  8  9 10 11 12 13
# 14 15 16 17 18 19 20
# 21 22 23 24 25 26 27
# 28
# [SunOS softbase.math 5.8 Generic_108528-06 sun4u sparc SUNW,Ultra-4]

use strict;
use Event;
use EventList;
use Urlify;

sub this_day_of_month {
  my @ltime = localtime;
  return $ltime[3];
}

sub this_month {
  my @ltime = localtime;
  return $ltime[4];
}

sub this_month_name {
  return $DateRange::months->[this_month ()];
}

sub this_year {
  my @ltime = localtime;
  return $ltime[5] + 1900;
}

sub make {
  my ($monthname, $year) = @_;
  die "Unknown month `$monthname'"
    unless exists $DateRange::monthlookup->{$monthname};
  my $month = $DateRange::monthlookup->{$monthname};
  my $monthp1 = $month+1;
  
  my @cal = grep { $_ !~ /^\s*$/ } map { s/\n$//; $_ } `cal $monthp1 $year`;

  my $title = shift @cal;
  my $headline = shift @cal;
  my @table = ();
  my @reverse = ();
  for my $cal (@cal) {
    my @line;
    my $num;
    while ($headline =~ /(\w+)/g) {
      my ($start, $len) = (length $`, length $&);
      # The following seems to be safe--typically pick up a leading space
      # On some systems, it is truly necessary, when $len == 1.
      if ($start > 0) {
        $start--;
        $len++;
      }
      if (length $cal <= $start) {
        $num = "";
      } else {
        $num = substr ($cal, $start, $len);
        if ($num eq " " x length $num) {
          $num = "";
        }
      }
      push @line, [ $num ];
      $reverse[$num] = $line[$#line] if $num ne "";
    }
    push @table, [ @line ];
  }

  return bless { 'title' => $title, 'month' => $month,
                 'monthname' => $monthname, 'year' => $year,
                 'table' => \@table, 'reverse' => \@reverse };
}

sub annotate {
  my ($cal, $eventlist) = @_;
  my @table = @{$cal->{'table'}};
  for my $event ($eventlist->list ()) {
    for my $part (keys %Event::key_type) {
      next unless $Event::key_type{$part} eq 'date';
      if (exists $event->{$part}) {
        for my $day ($event->{$part}->intersect
                        ($cal->{'month'}, $cal->{'year'})) {
        #while ($event->{$part} =~
        #   /$cal->{'monthname'}\s+(\d+)(?:\s*-\s*(\d+))?,\s+$cal->{'year'}/g) {
        #  my @range = (defined $2 ? ($1 .. $2) : ($1));
        #  for my $day (@range) {
            push @{$cal->{'reverse'}->[$day]},
              "<A HREF=\"?exact=" .
              Urlify::urlify ($event->abbrev_title ()) .
              "\">" . $event->abbrev_title () . "</A>" .
              ($part eq 'when' ? '' : " <B>$part</B>");
        #  }
        }
      }
    }
  }
  $cal->{'table'} = \@table;
  return $cal;
}

sub print {
  my ($cal) = @_;
  my $table = $cal->{'table'};
  print "<TABLE BORDER=1>\n";
  print "  <CAPTION>\n";
  my $prevmonth = $DateRange::months->[$cal->{'month'} == 0 ? 11
                                                          : $cal->{'month'}-1];
  my $prevyear = $cal->{'year'} - ($cal->{'month'} == 0 ? 1 : 0);
  print "    <A HREF=\"?month=$prevmonth\&year=$prevyear\&Generate=Generate\">$prevmonth $prevyear</A>\n";
  print "    -- <B>$cal->{'title'}</B> --\n";
  my $nextmonth = $DateRange::months->[$cal->{'month'} == 11 ? 0
                                                          : $cal->{'month'}+1];
  my $nextyear = $cal->{'year'} + ($cal->{'month'} == 11 ? 1 : 0);
  print "    <A HREF=\"?month=$nextmonth\&year=$nextyear\&Generate=Generate\">$nextmonth $nextyear</A>\n";
  print "  </CAPTION>\n";
  my $this_cal = $cal->{'month'} == this_month ()
              && $cal->{'year'}  == this_year ();
  my $this_day_of_month = this_day_of_month ();
  for my $line (@$table) {
    print "  <TR VALIGN=TOP>\n";
    for my $col (@$line) {
      my @col = @$col;
      my $first = shift @col;
      my $bgcolor = ($this_cal && $first ne '' && $first == $this_day_of_month ?
                     " BGCOLOR=WHITE" : "");
      print "    <TD ALIGN=CENTER$bgcolor><I>$first</I>",
        join ("<BR>", "", @col), "</TD>\n";
    }
    print "  </TR>\n";
  }
  print "</TABLE>\n";
}

1;
