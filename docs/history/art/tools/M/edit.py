"""edit.py '<python lines that change J>' - change shots.json in one stroke, so that a running queue never reads half a file"""
import json, os, sys
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'shots.json'); J = json.load(open(p)); exec(sys.argv[1]); json.dump(J, open(p + '.new', 'w'), indent=1); os.replace(p + '.new', p)
