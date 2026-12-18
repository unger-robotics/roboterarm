#!/usr/bin/env python3
# Normalisiert ein Frontmatter-Datum auf "Monat Jahr" (deutsch).
#   2026-07     -> Juli 2026
#   2026-07-15  -> Juli 2026
#   "Juli 2026" -> Juli 2026 (bereits Text: unverändert, nur entquotet)
# Aufruf: datum.py "<rohwert>"  (oder Rohwert über stdin)
import sys, re

MONATE = ["", "Januar", "Februar", "März", "April", "Mai", "Juni",
          "Juli", "August", "September", "Oktober", "November", "Dezember"]

raw = (sys.argv[1] if len(sys.argv) > 1 else sys.stdin.read()).strip().strip('"')
m = re.match(r'^(\d{4})-(\d{2})(?:-\d{2})?$', raw)
if m and 1 <= int(m.group(2)) <= 12:
    print(f"{MONATE[int(m.group(2))]} {m.group(1)}")
else:
    print(raw)
