"""Shared by the offline tests: a task container that is a local folder."""
import asyncio, base64, io, json, os, subprocess, sys, types, warnings, zipfile

sys.dont_write_bytecode = True
warnings.simplefilter("ignore", ResourceWarning)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("MODEL_NAME", "gemini-3.8-flash")
os.environ.setdefault("OPENAI_API_KEY", "x")
os.environ.setdefault("OPENAI_BASE_URL", "http://127.0.0.1:9/v1")


class Session:
  """Speaks the taskbridge.Session calls the harness uses, on local files."""

  mcp_servers = []

  def __init__(self, workdir, instruction="do it", seconds=21600, step=1):
    self.workdir, self.instruction = workdir, instruction
    self.final_message, self.logs, self.execs = "", [], []
    self.left, self.step = seconds, step

  def time_left(self):
    self.left -= self.step
    return self.left

  async def log(self, text):
    self.logs.append(text)

  async def usage(self, *a):
    pass

  async def exec(self, command, timeout_sec=120):
    self.execs.append(command)
    p = await asyncio.to_thread(
        subprocess.run, ["bash", "-c", command], capture_output=True, cwd=self.workdir)
    return {"exit_code": p.returncode,
            "output": (p.stdout + p.stderr).decode("utf-8", "replace")}

  async def read_result(self, path):
    try:
      with open(path, "rb") as f:
        data = f.read()
    except OSError as exc:
      return {"ok": False, "error": str(exc)}
    return {"ok": True, "size": len(data), "truncated": len(data) > 10_000_000,
            "content_b64": base64.b64encode(data[:10_000_000]).decode()}

  async def read_file(self, path):
    got = await self.read_result(path)
    if not got["ok"]:
      raise ValueError(got["error"])
    return base64.b64decode(got["content_b64"])

  async def write_file(self, path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "wb") as f:
      return f.write(data.encode() if isinstance(data, str) else data)


class Message:
  def __init__(self, content=None, calls=None):
    self.content, self.tool_calls = content, calls
    self.finish, self.think = "stop", 0  # how it ended, thinking tokens

  def model_dump(self, **_):
    out = {"role": "assistant"}
    if self.content:
      out["content"] = self.content
    if self.tool_calls:
      out["tool_calls"] = json.loads(json.dumps(self.tool_calls))
    return out


_n = iter(range(10**9))


def call(*pairs):
  """An assistant turn calling [(tool, args), ...]."""
  return Message(calls=[
      {"id": f"c{next(_n)}", "type": "function",
       "function": {"name": n, "arguments": json.dumps(a)}} for n, a in pairs])


async def drive(serve, session, script, tokens=0):
  """Runs solve() against scripted replies; returns (final, requests sent)."""
  replies, sent = iter(script), []

  async def create(**k):
    sent.append(json.loads(json.dumps(k)))
    m = next(replies)
    if callable(m):
      m = m()
    if isinstance(m, Exception):
      raise m
    used = types.SimpleNamespace(prompt_tokens=tokens(k) if callable(tokens) else tokens, completion_tokens=100, total_tokens=(tokens(k) if callable(tokens) else tokens) + 100 + m.think) if tokens else None
    return types.SimpleNamespace(usage=used, choices=[types.SimpleNamespace(
        message=m, finish_reason=m.finish)])

  serve.client = types.SimpleNamespace(
      chat=types.SimpleNamespace(completions=types.SimpleNamespace(create=create)))
  return await serve.solve(session), sent


def good(kind, words=40):
  """Bytes of a valid file holding `words` words."""
  text = " ".join(f"word{n}" for n in range(words))
  out = io.BytesIO()
  if kind == "docx":
    import docx
    d = docx.Document()
    d.add_paragraph(text)
    d.save(out)
  elif kind == "xlsx":
    import openpyxl
    b = openpyxl.Workbook()
    for w in text.split():
      b.active.append([w])
    b.save(out)
  elif kind == "dxf":
    import ezdxf
    ezdxf.options.write_fixed_meta_data_for_testing = True  # no clock in it
    d = ezdxf.new()
    for w in text.split():
      d.modelspace().add_text(w)
    t = io.StringIO()
    d.write(t)
    return t.getvalue().encode()
  else:
    return text.encode()
  return out.getvalue()


def zipped(files):
  z = io.BytesIO()
  with zipfile.ZipFile(z, "w") as a:
    for n, d in files.items():
      a.writestr(n, d)
  return z.getvalue()


def make_files(d):
  """One small file of every kind the tools read."""
  import docx, email.message, ezdxf, openpyxl, pymupdf
  from PIL import Image, ImageDraw
  j = lambda n: os.path.join(d, n)
  doc = pymupdf.open()
  p = doc.new_page(width=36 * 72, height=24 * 72)  # a 36 x 24 in sheet
  p.insert_text((100, 100), "GENERAL NOTES 5.1.3 Cooling towers shall have a"
                " standby cell at 81.0 deg F wet bulb.", fontsize=14)
  p.draw_rect(pymupdf.Rect(1296, 864, 2592, 1728), color=(1, 0, 0), fill=(1, 0, 0))
  p = doc.new_page()
  p.draw_circle((300, 300), 100)  # no text: a scan as far as search can tell
  p = doc.new_page()
  p.insert_text((50, 50), "Clause 7.4 Maximum sound power 97 dB")
  doc.save(j("sheet set.pdf"))
  w = docx.Document()
  w.add_heading("Design criteria", 1)
  w.add_paragraph("The allowable bearing pressure is 3,500 psf per clause 2-4.2.4.")
  t = w.add_table(1, 2)
  t.cell(0, 0).text, t.cell(0, 1).text = "Snow load", "35 psf"
  w.save(j("criteria.docx"))
  b = openpyxl.Workbook()
  b.active.title = "Pumps"
  b.active.append(["Tag", "Flow gpm"])
  b.active.append(["CWP-7", 1450])
  b.save(j("schedule.xlsx"))
  x = ezdxf.new()
  x.modelspace().add_text("EL. 4712.50 SPILLWAY CREST", dxfattribs={"layer": "C-ANNO"})
  x.modelspace().add_mtext("RIPRAP D50 = 9 IN")
  x.saveas(j("plan.dxf"))
  open(j("notes.txt"), "w").write("line one\nfreeboard shall be 2.0 ft minimum\n")
  open(j("old.txt"), "wb").write("d\xe9bit 12 m\xb3/s".encode("latin-1"))
  open(j("rates.csv"), "w").write("year,escalation\n2026,3.1 percent\n")
  m = email.message.EmailMessage()
  m["From"], m["Subject"] = "a@example.com", "Breaker lead time"
  m.set_content("The switchgear arrives 14 March.")
  open(j("mail.eml"), "wb").write(bytes(m))
  im = Image.new("RGB", (4000, 2000), "white")
  ImageDraw.Draw(im).rectangle((2000, 1000, 3999, 1999), fill="blue")
  im.save(j("photo.jpg"))
  im.resize((400, 200)).save(j("two.tif"), save_all=True,
                             append_images=[Image.new("RGB", (400, 200), "green")])
  open(j("broken.pdf"), "wb").write(b"%PDF-1.4 nonsense")
