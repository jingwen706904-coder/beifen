# -*- coding: utf-8 -*-
"""Print manual lines by number (for rule anchors)."""
import sys, os
KB = r"C:\Users\TJW\Desktop\知识库"
p = os.path.join(KB, "知识蒸馏系统搭建手册(1).md")
arr = open(p, encoding="utf-8").read().split("\n")
for a in sys.argv[1:]:
    n = int(a)
    print(f"L{n}\t{arr[n-1].strip()}")
