#!/usr/bin/perl
# Commits numbered rows through psql, one at a time, and records what the
# client was told, outside the database. Runs in pod `writer`, twice at once,
# and for the network cuts a third time in pod `direct`:
#   session   keeps its connection as long as it works
#   fresh     opens a new connection for every row, as a new client would; a
#             server that is shutting down may refuse it and serve the other
#   direct    like session, but to the address of one instance, past the Service
#
# Record, one line per event:
#   <epoch seconds> <event> <row id or 0> <address of the server or ->
#   ack       the commit was acknowledged
#   rejected  the server answered ERROR, so the row was not committed
#   unknown   the connection ended, or 5 s passed, before an answer came
#   noconn    no session could be opened; no row was sent
#   end       the writer stopped
use strict;
use warnings;
use IO::Handle;
use IO::Select;
use IPC::Open3;
use Time::HiRes qw(time sleep);

my ($mode, $record, $stop, $host) = @ARGV;
my %offset = (session => 0, fresh => 1, direct => 2);
die "usage: writer.pl session|fresh|direct <record> <stop file> [<host>]\n"
    unless defined $stop and exists $offset{$mode} and ($mode eq 'direct') == defined $host;
my $fresh = $mode eq 'fresh';
open(my $log, '>', $record) or die "$record: $!\n";
$log->autoflush(1);
$SIG{PIPE} = 'IGNORE';

# libpq waits without limit by default. 2 s bounds a dead address.
my $conninfo = 'connect_timeout=2 tcp_user_timeout=2000';
$conninfo .= " host=$host" if defined $host;
my ($pid, $in, $out, $select, $buffer);

sub note { printf $log "%.6f %s %s %s\n", time(), $_[0], $_[1], $_[2] // '-' }

# One line from psql, or undef on end of file or after 5 s.
sub line {
    my $deadline = time() + 5;
    while ($buffer !~ /\n/) {
        my $left = $deadline - time();
        return undef if $left <= 0 or not $select->can_read($left);
        return undef unless sysread($out, $buffer, 4096, length $buffer);
    }
    $buffer =~ s/^(.*)\n//;
    return $1;
}

sub disconnect {
    return unless $pid;
    kill 'KILL', $pid;
    waitpid $pid, 0;
    $pid = undef;
}

sub connected {
    return 1 if $pid;
    $buffer = '';
    ($in, $out) = (undef, undef);
    # Without a third handle, standard error arrives in $out too.
    $pid = open3($in, $out, undef, 'psql', '-X', '-q', '-At', '-d', $conninfo);
    $in->autoflush(1);
    $select = IO::Select->new($out);
    print $in "select 'ready';\n";
    my $answer = line();
    return 1 if defined $answer and $answer eq 'ready';
    disconnect();
    return 0;
}

# Ids grow from run to run, so that runs share one table. Each writer has its
# own remainder of 3, so that no two use the same id.
my $id = int(time() * 1000) * 999 + $offset{$mode};
until (-e $stop) {
    if (!connected()) {
        note('noconn', 0);
        sleep 0.05;
        next;
    }
    $id += 3;
    print $in "insert into writes (id) values ($id) returning id, host(inet_server_addr());\n";
    my $answer = line();
    if (defined $answer and $answer =~ /^$id\|(\S+)$/) {
        note('ack', $id, $1);
        disconnect() if $fresh;
        sleep($fresh ? 0.1 : 0.005);
        next;
    }
    note(defined $answer && $answer =~ /\bERROR: / ? 'rejected' : 'unknown', $id);
    disconnect();
}
disconnect();
note('end', 0);
