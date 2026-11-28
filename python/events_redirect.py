#!/usr/bin/python2.4
import os, sys
dir = os.path.join (os.path.dirname (__file__), 'eventsBETA')
sys.path.append (dir)
execfile (os.path.join (dir, 'events.py'))
