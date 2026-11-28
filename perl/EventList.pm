package EventList;
use strict;
use Event;
use Urlify;

sub read {
  my ($filename) = @_;
  open EVENTS, $filename or die "Couldn't open events file for reading.\n";

  my @entry_list = ();
  my ($entry, $last_key) = (undef, undef);
  while (<EVENTS>) {
    chomp;
    if (/^\w/) {
      push @entry_list, Event::new ($entry) if defined $entry;
      $entry = { 'title' => $_ };
      $last_key = undef;
    } elsif (/^\s+(\w[\s\w]+):(.*)$/) {
      if (defined $entry) {
        $last_key = lc $1;
        my $val = $2;
        $last_key =~ s/\s+/ /g;
        $val =~ s/^\s*//; $val =~ s/\s*$//;
        $entry->{$last_key} = $val;
      } else {
        print "[Warning: Part `$1' found before an entry was started.]\n";
      }
    } else {
      s/^\s*//; s/\s*$//;
      $entry->{$last_key} .= "\n$_"
        unless $_ eq '' || !defined $entry || !defined $last_key;
    }
  }
  push @entry_list, Event::new ($entry) if defined $entry;
  
  my $events = bless { 'list' => \@entry_list };

  # Set up inverse map for tags.
  for my $event (@{$events->{'list'}}) {
    for my $tag (@{$event->{'tags'}}) {
      push @{$events->{'tags'}->{$tag}}, $event;
    }
  }

  return $events;
}

sub list {
  my ($events) = @_;
  return @{$events->{'list'}};
}

sub sorted_list {
  my ($events, $field) = @_;
  $field = 'title' unless defined $field;
  my $keytype = (exists $Event::key_type{$field} ? $Event::key_type{$field}
                                                 : 'literal');
  my $compare = $Event::compare_code{$keytype};
  return sort {
    exists $a->{$field} && exists $b->{$field} ?
      &$compare ($a->{$field}, $b->{$field}) :
    !exists $a->{$field} && !exists $b->{$field} ? 0 :
    !exists $a->{$field} ? -1 : 1
  } @{$events->{'list'}};
}

sub table_of_links {
  my ($events, $title, $sortby) = @_;
  my $last;
  $title = "Quick Access" unless defined $title;
  print "<H2>$title</H2>\n";
  print "<TABLE>\n";
  foreach my $event ($events->sorted_list ($sortby)) {
    my $abbrev = $event->abbrev_title ();
    my $endrow;
    if ($sortby eq 'title') {
      $endrow = ($last ne uc substr $abbrev, 0, 1) if defined $last;
      $last = uc substr $abbrev, 0, 1;
    } elsif (exists $Event::key_type{$sortby}) {
      if ($Event::key_type{$sortby} eq 'date') {
        my $this = !exists $event->{$sortby} ? "None" :
                   !exists $event->{$sortby}->[0]->{'from'} ? "?" :
                   ($event->{$sortby}->[0]->{'from'}->{'month'}+1) . "/" .
                   $event->{$sortby}->[0]->{'from'}->{'year'};
        $endrow = $this ne $last if defined $last;
        $last = $this;
      } elsif ($Event::key_type{$sortby} eq 'literal') {
        my $this = !exists $event->{$sortby} ? "None" :
                   lc $event->{$sortby};
        $endrow = $this ne $last if defined $last;
        $last = $this;
      } else {
        print "[Don't know how to make a table of contents for ",
          "$Event::key_type{$sortby} $sortby]<BR>\n";
      }
    } else {
      print "[Don't know how to make a table of contents for `$sortby']<BR>\n";
    }
    if (!defined $endrow || $endrow) {
      print "</TD>\n  </TR>\n" if defined $endrow;
      print "  <TR>\n    <TD><B>$last</B></TD>\n    <TD>";
    } else {
      print ", ";
    }
    print "<A HREF=\"#$abbrev\">$abbrev</A>";
  }
  print "\n</TABLE>\n";
}

sub prefix_searches {
  my ($events) = @_;
  my ($last_letter, $last_base) = ("", "");
  print "<H2>Quick Access</H2>\n";
  print "<TABLE>\n";
  foreach my $event ($events->sorted_list ()) {
    my $abbrev = $event->abbrev_title ();
    $abbrev =~ /^[^ ']*/;
    my $base = $&;
    if ($base ne $last_base) {
      if ($last_letter ne uc substr $abbrev, 0, 1) {
        print "</TD>\n  </TR>\n" unless $last_letter eq '';
        $last_letter = uc substr $abbrev, 0, 1;
        print "  <TR>\n    <TD><B>$last_letter</B></TD>\n    <TD>";
      } else {
        print ", ";
      }
      print "<A HREF=\"?prefix=",
            Urlify::urlify ($base), "\">$base</A>";
    }
    $last_base = $base;
  }
  print "\n</TABLE>\n";
}

sub print {
  my ($events, $title, $highlight) = @_;
  $title = "Full List" unless defined $title;
  print "<H2>$title</H2>\n";
  foreach my $event (@{$events->{'list'}}) {
    $event->print ($highlight);
  }
}

sub find_abbrev {
  my ($events, $abbrev) = @_;
  my @list;
  foreach my $event ($events->list ()) {
    if ($event->abbrev_title () eq $abbrev) {
      push @list, $event;
    }
  }
  return bless { 'list' => \@list };
}

sub find_abbrev_prefix {
  my ($events, $prefix) = @_;
  my (@list, @suffixes);
  foreach my $event ($events->list ()) {
    if (substr ($event->abbrev_title (), 0, length $prefix) eq $prefix) {
      push @list, $event;
      push @suffixes, substr ($event->abbrev_title (), length $prefix);
    }
  }
  return (bless ({ 'list' => \@list }), \@suffixes);
}

sub find_keywords {
  my ($events, $keywords, $where) = @_;
  my @keywords = split /\s+/, $keywords;
  my @list;
  EVENT:
  for my $event ($events->list ()) {
    KEYWORD:
    for my $keyword (@keywords) {
      my @keys = (!defined $where ? keys %$event : ($where));
      for my $key (@keys) {
        next unless exists $event->{$key};
        if ($event->{$key} =~ /\Q$keyword\E/i) {
          $event->{$key} =~ s#\Q$keyword\E#<FONT COLOR=GREEN>$&</FONT>#ig;
          next KEYWORD;
        }
      }
      next EVENT;
    }
    push @list, $event;
  }
  return bless { 'list' => \@list };
}

sub reverse {
  my ($events) = @_;
  return bless { 'list' => [ reverse $events->list () ] };
}

sub sort {
  my ($events, $sortby) = @_;
  return bless { 'list' => [ $events->sorted_list ($sortby) ] };
}

sub split {
  my ($events, $field) = @_;
  #if ($Event::key_type{$field} eq 'date'} 
  return $events;
}

1;
