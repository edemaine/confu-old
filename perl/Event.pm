package Event;
use strict;
use DateRange;

my $table = 1;

%Event::key_type = (
  'due'    => 'date',
  'final'  => 'date',
  'when'   => 'date',
  'where'  => 'literal',
  'accept' => 'date',
  'hotel'  => 'date',
  'register' => 'date',
  'url'    => 'url',
  'special issue' => 'literal',
  'note'   => 'literal',
  'tags'   => 'tags',
  'topic'  => 'literal'
);

%Event::compare_code = (
  'date'    => sub { $_[0]->compare ($_[1]) },
  'literal' => sub { lc ($_[0]) cmp lc ($_[1]) },
  'url'     => sub { lc ($_[0]) cmp lc ($_[1]) },
  'tags'    => sub { 0 },
  'topic'   => sub { lc ($_[0]) cmp lc ($_[1]) }
);

my @print_order = ('due', 'when', 'where', 'accept', 'final', 'hotel',
  'register', 'url', 'special issue', 'note', 'tags', 'topic');

my %print_code = (
  'date' => sub { return $_[0]->tostring (); },
  'literal' => sub { my $s = $_[0];
                     $s =~ s{\[(\w+[' ]?\d+)\]}{
                        "<A HREF=\"?exact=" . Urlify::urlify ($1) .
                        "\">$1</A>" }eg;
                     return $s;
                   },
  'url' => sub {
    return join ", ", map { "<A HREF=\"$_\">$_</A>" }
      split (/[,;]\s+/, $_[0]);
  },
  'tags' => sub { return join (", ", @{$_[0]}); }
);

sub new {
  my ($event) = @_;
  bless $event;
  
  # Parse dates.
  for my $key (keys %Event::key_type) {
    next unless $Event::key_type{$key} eq 'date' && exists $event->{$key};
    $event->{$key} = DateRange::parse ($event->{$key});
  }
  
  # `topics' is an alias for `topic'
  if (exists $event->{'topics'}) {
    $event->{'topic'} = $event->{'topics'};
    delete $event->{'topics'};
  }

  # Parse tags.
  my $tags = (exists $event->{'tag'} ? $event->{'tag'} : '') . ',' .
             (exists $event->{'tags'} ? $event->{'tags'} : '');
  my @tags = map { $_ eq '' ? () : ($_) } split /\s*,\s*/, $tags;
  delete $event->{'tag'};
  $event->{'tags'} = \@tags;

  return $event;
}

sub abbrev_title {
  my ($event) = @_;
  if ($event->{'title'} =~ /:/) {
    return $`;
  } else {
    return $event->{'title'};
  }
}

sub key2str {
  my ($event, $key) = @_;
  return '' unless exists $event->{$key};
  my $type = 'literal';
  $type = $Event::key_type{$key}
    if exists $Event::key_type{$key}
    && exists $print_code{$Event::key_type{$key}};
  return &{$print_code{$type}} ($event->{$key});
}

sub print_key {
  my ($event, $key, $highlight) = @_;
  my $str = $event->key2str ($key);
  return if $str eq '';
  $key = ($key eq 'url' || $key eq 'pc' || $key eq 'oc' || $key eq 'sc'
          ? uc $key : ucfirst $key);
  if ($table) {
    print "<TR VALIGN=TOP> <TH>$key:</TH> <TD ALIGN=LEFT>",
      ($highlight ? "<FONT COLOR=RED>" : ""), $str,
      ($highlight ? "</FONT>" : ""), "</TD> </TR>\n";
  } else {
    print "<DT>$key:</DT>\n<DD>$str</DD>\n";
  }
}

sub print {
  my ($event, $highlight) = @_;
  my %keys = map { ($_ => '') } keys %$event;
  delete $keys{'title'};

  my $abbrev = $event->abbrev_title ();
  print "<H3><A NAME=\"$abbrev\">$event->{'title'}</A></H3>\n";
  if ($table) {
    print "<TABLE>\n";
  } else {
    print "<DL>\n";
  }
  
  for my $key (@print_order) {
    delete $keys{$key};
    $event->print_key ($key, defined $highlight && $key eq $highlight);
  }
  for my $key (keys %keys) {
    $event->print_key ($key, defined $highlight && $key eq $highlight);
  }

  if ($table) {
    print "</TABLE>\n\n";
  } else {
    print "</DL>\n\n";
  }
}

1;
