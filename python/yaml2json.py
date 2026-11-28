#!/usr/bin/python
## python yaml2json.py data/events.yaml
import datetime, os, sys
import json, yaml
infilename = sys.argv[1]
outfilename = os.path.splitext (infilename) [0] + '.json'
assert infilename != outfilename
y = list (yaml.load_all (open (infilename, 'r')))
def recurse (x):
  if isinstance (x, list):
    return [recurse (y) for y in x]
  elif isinstance (x, dict):
    return dict ((key, recurse (value)) for key, value in x.iteritems ())
  elif isinstance (x, datetime.datetime) or isinstance (x, datetime.date):
    return x.isoformat ()
  else:
    return x
f = open (outfilename, 'w')
f.write ('importedEvents = ')
json.dump (recurse (y), f, indent = 2)
f.write (';\n')
f.close ()
