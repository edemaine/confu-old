package DateRange;
use strict;

$DateRange::months = ['January', 'February', 'March', 'April', 'May', 'June',
                      'July', 'August', 'September', 'October', 'November',
                      'December'];
$DateRange::month_regexp = join "|", @$DateRange::months;
{
  my $cnt = 0;
  $DateRange::monthlookup = { map { $_ => $cnt++ } @$DateRange::months };
}
@DateRange::daysinmonth = (31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31);

sub parse {
  my ($date) = @_;
  my @dates;
  until ($date =~ /^\s*$/) {
    $date =~ s/^(?:\s|[,;])*//;
    if ($date =~
        /^($DateRange::month_regexp) \s+ (\d+) (?: \s*,\s+ (\d+))?
         (?: \s* [-&] \s* (?: ($DateRange::month_regexp) \s+)? (\d+))?
         \s*,\s+ (\d+)
        /x) {
      push @dates, {
        'from' => {
          'month' => $DateRange::monthlookup->{$1},
          'day' => $2,
          'year' => defined $3 ? $3 : $6
        },
        (!defined $5 ? () :
        ('to' => {
          'month' => $DateRange::monthlookup->{defined $4 ? $4 : $1},
          'day' => $5,
          'year' => $6
        }))
      };
      if (defined $5) {
        warn "Calendar will not work with backward date range $&"
          unless $dates[$#dates]->{'from'}->{'year'}
               < $dates[$#dates]->{'to'}->{'year'} ||
                 ($dates[$#dates]->{'from'}->{'year'}
               == $dates[$#dates]->{'to'}->{'year'} &&
                  ($dates[$#dates]->{'from'}->{'month'}
                 < $dates[$#dates]->{'to'}->{'month'} ||
                   ($dates[$#dates]->{'from'}->{'month'}
                 == $dates[$#dates]->{'to'}->{'month'} &&
                    $dates[$#dates]->{'from'}->{'day'}
                 <= $dates[$#dates]->{'to'}->{'day'})));
      }
    } elsif ($date =~ /^\?/x) {
      push @dates, {};
    } elsif ($date =~ /^\( [^()]* (?: \( [^()]* \) [^()]* )* \)/x) {
      if (@dates) {
        if (exists $dates[$#dates]->{'note'}) {
          $dates[$#dates]->{'note'} .= " " . $&;
        } else {
          $dates[$#dates]->{'note'} = $&;
        }
      } else {
        warn "Comment `$&' applies to no date";
      }
    } else {
      warn "Unparsable date `$date'";
      last;
    }
    $date = $';
  }
  return bless [ @dates ];
}

sub tostring {
  my ($date) = @_;

  sub single_date {
    my ($subdate) = @_;
    return $DateRange::months->[$subdate->{'month'}] .
           " $subdate->{'day'}, $subdate->{'year'}";
  }

  if (ref $date eq 'DateRange') {
    return join "; ", map { tostring ($_) } @$date;
  } else {
    my $d;
    unless (exists $date->{'to'}) {
      if (exists $date->{'from'}) {
        $d = single_date ($date->{'from'});
      } else {
        $d = "?";
      }
    } else {
      if ($date->{'from'}->{'year'} != $date->{'to'}->{'year'}) {
        $d = single_date ($date->{'from'}) . " - " .
             single_date ($date->{'to'});
      } elsif ($date->{'from'}->{'month'} != $date->{'to'}->{'month'}) {
        $d = $DateRange::months->[$date->{'from'}->{'month'}] .
             " $date->{'from'}->{'day'} - " .
             $DateRange::months->[$date->{'to'}->{'month'}] .
             " $date->{'to'}->{'day'}, $date->{'from'}->{'year'}";
      } else {
        $d = $DateRange::months->[$date->{'from'}->{'month'}] .
             " $date->{'from'}->{'day'}-$date->{'to'}->{'day'}," .
             " $date->{'from'}->{'year'}";
      }
    }
    $d .= " $date->{'note'}" if defined $date->{'note'};
    return $d;
  }
}

sub compare {
  my ($date1, $date2) = @_;
  my $day1 = $date1->[0]->{'from'};
  my $day2 = $date2->[0]->{'from'};
  return $day1->{'year'} <=> $day2->{'year'}
  unless $day1->{'year'} == $day2->{'year'};
  return $day1->{'month'} <=> $day2->{'month'}
  unless $day1->{'month'} == $day2->{'month'};
  return $day1->{'day'} <=> $day2->{'day'};
}

sub days_in_month {
  my ($month, $year) = @_;
  my $ndays = $DateRange::daysinmonth[$month];
  # Leap years
  $ndays++ if $month == 1 && $year % 4 == 0
           && ($year % 400 == 0 || $year % 100 != 0);
  return $ndays;
}

sub intersect {
  my ($date, $month, $year) = @_;

  sub numeric_uniq {
    my ($x, $y, @ans);
    for $x (@_) {
      push @ans, $x unless defined $y && $x == $y;
      $y = $x;
    }
    return @ans;
  }

  if (ref $date eq 'DateRange') {
    return numeric_uniq (sort { $a <=> $b }
                     map { intersect ($_, $month, $year) } @$date);
    return map { intersect ($_, $month, $year) } @$date;
  } else {
    my @ans;
    my $ndays = days_in_month ($month, $year);
    return () unless exists $date->{'from'};
    unless (exists $date->{'to'}) {
      return ($date->{'from'}->{'year'} == $year
           && $date->{'from'}->{'month'} == $month
            ? ($date->{'from'}->{'day'}) : ());
    }
    if ($date->{'from'}->{'year'} < $year && $year < $date->{'to'}->{'year'}) {
      return (1..$ndays);
    } elsif ($date->{'from'}->{'year'} > $year
          || $date->{'to'}->{'year'} < $year) {
      return ();
    # At this point we know that one pair of years is equal:
    # either  from year = year  or  to year = year
    } elsif ($year == $date->{'from'}->{'year'}
          && ($year < $date->{'to'}->{'year'}
           || $month < $date->{'to'}->{'month'})) {
      if ($date->{'from'}->{'month'} < $month) {
        return (1..$ndays);
      } elsif ($date->{'from'}->{'month'} > $month) {
        return ();
      } else {
        return ($date->{'from'}->{'day'} .. $ndays);
      }
    } elsif ($year == $date->{'to'}->{'year'}
          && ($year > $date->{'from'}->{'year'}
           || $month > $date->{'from'}->{'month'})) {
      if ($date->{'to'}->{'month'} > $month) {
        return (1..$ndays);
      } elsif ($date->{'to'}->{'month'} < $month) {
        return ();
      } else {
        return (1 .. $date->{'to'}->{'day'});
      }
    } else {
      # At this point we know that all the years are equal and that all the
      # months are equal.
      warn "Invalid assumption!" unless
        $date->{'from'}->{'year'} == $year &&
        $date->{'to'}->{'year'} == $year &&
        $date->{'from'}->{'month'} == $month &&
        $date->{'to'}->{'month'} == $month;

      return ($date->{'from'}->{'day'} .. $date->{'to'}->{'day'});
    }
  }
}

1;
