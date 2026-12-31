"""The package from before REGISTER spoke: unpack_saved.py LOG OUT_FILE."""
import base64, hashlib, re, sys
got, code = {}, None
for m in re.finditer(r"saved (\d+)/(\d+) ([0-9a-f]{64}) (.+?) ([A-Za-z0-9+/=]+)", open(sys.argv[1], errors="replace").read()):
  got[int(m[1])], code, count, name = m[5], m[3], int(m[2]), m[4]
if not got or len(got) != count:
  sys.exit(f"incomplete: {len(got)} parts")
data = base64.b64decode("".join(got[n] for n in sorted(got)))
if hashlib.sha256(data).hexdigest() != code:
  sys.exit("checksum differs")
open(sys.argv[2], "wb").write(data)
print(name, len(data), "bytes, checksum right")
