import re
import sys

path = sys.argv[1]
pat = re.compile(r"^(\d\d):(\d\d):(\d\d)\.(\d\d),(\d\d):(\d\d):(\d\d)\.(\d\d)$")


def sec(h, m, s, c):
    return int(h) * 3600 + int(m) * 60 + int(s) + int(c) / 100


lines = open(path, encoding="utf-8").read().splitlines()
prev_end, n, errors, empty = 0.0, 0, 0, 0
for i, line in enumerate(lines):
    m = pat.match(line)
    if not m:
        continue
    n += 1
    a, b = sec(*m.groups()[:4]), sec(*m.groups()[4:])
    if a >= b:
        errors += 1
        print(f"inicio >= fin en la línea {i+1}: {line}")
    if a < prev_end:
        errors += 1
        print(f"desordenado en la línea {i+1}: {line}")
    if i + 1 >= len(lines) or not lines[i + 1].strip():
        empty += 1
    prev_end = b

print(f"{n} segmentos | último fin: {prev_end:.1f} s | sin texto: {empty} | errores: {errors}")
print("OK" if n > 0 and errors == 0 and empty == 0 else "CON PROBLEMAS")
sys.exit(0 if n > 0 and errors == 0 else 1)