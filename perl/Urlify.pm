package Urlify;
use strict;

sub urlify {
  my ($x) = @_;
  $x =~ s/\&/%26/g;
  $x =~ s/\=/%3D/g;
  $x =~ s/\+/%2B/g;
  $x =~ s/ /%20/g;
  return $x;
}

1;
