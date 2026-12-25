#!/usr/bin/env python3
"""MILES WOMANS（/gyms/mileswoman/*）は MILES と同じ公式ページ・同じ施設。off3_miles.py に mileswoman を渡して書き出す（区分③やり直し・batch5）。
使い方：python3 off3_mileswoman.py <SRC（b3_miles）>"""
import sys, os, subprocess
sys.exit(subprocess.call([sys.executable, os.path.join(os.path.dirname(__file__), "off3_miles.py"), sys.argv[1], "mileswoman"]))
