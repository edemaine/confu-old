# Erik Demaine’s List of Events

This archive preserves the earlier versions of Erik Demaine’s List of Events, a hand-maintained catalog of research conferences, workshops, and deadlines.

- `perl/` is the original Perl CGI implementation. Its entry point is `events.cgi`. It uses the Perl `CGI` module and reads the event catalog from a CSAIL deployment path.
- `python/` is the later Python version. Its CGI entry point is `events.py`. It references CSAIL deployment paths, a separate event catalog, and the `pyweb` and `pydb` helper libraries.

The modern rewrite is maintained in [edemaine/confu](https://github.com/edemaine/confu).

The code is available under the [MIT License](LICENSE).
