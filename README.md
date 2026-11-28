# Erik Demaine’s List of Events

This archive preserves the earlier versions of Erik Demaine’s List of Events, a hand-maintained catalog of research conferences, workshops, and deadlines.

- `perl/` is the original Perl CGI implementation. Its entry point is `events.cgi`, which uses the Perl `CGI` module.
- `python/` is the later Python version. Its CGI entry point is `events.py`, which uses the `pyweb` and `pydb` helper libraries.

Both versions read the original event catalog, [`data/events`](data/events), from a hard-coded CSAIL deployment path.

The modern rewrite is maintained in [edemaine/confu](https://github.com/edemaine/confu).

The code is available under the [MIT License](LICENSE).
