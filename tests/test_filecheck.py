"""FORMATS: the reader that opens each deliverable."""
import sys, unittest
from common import ROOT, good, zipped
sys.path.insert(0, ROOT)
import filecheck
import warnings
warnings.simplefilter("ignore", ResourceWarning)


class FileCheck(unittest.TestCase):

  def test_good_files_pass(self):
    for k in ("docx", "xlsx", "dxf", "txt"):
      self.assertEqual(filecheck.problems("a." + k, good(k)), [], k)

  def test_hand_written_and_cut_files_fail(self):
    dxf = b"0\nSECTION\n2\nENTITIES\n0\nLWPOLYLINE\n8\n0\n90\n4\n0\nENDSEC\n0\nEOF\n"
    for n, d in (("a.dxf", dxf), ("a.docx", b"<html>memo</html>"), ("a.xlsx", b"a,b"),
                 ("a.pdf", b"%PDF-1.4 x"), ("a.zip", b""),
                 ("a.docx", good("docx")[:9000])):
      self.assertEqual(len(filecheck.problems(n, d)), 1, n)

  def test_inside_zips(self):
    inner = zipped({"ok.docx": good("docx"), "bad.docx": b"x"})
    got = filecheck.problems("/s.zip", zipped({"in.zip": inner, "y.XLSX": b"x", "z.txt": b"x"}))
    self.assertEqual([n for n, _ in got], ["/s.zip > in.zip > bad.docx", "/s.zip > y.XLSX"])
    self.assertIn("bad.docx", filecheck.message(got))


if __name__ == "__main__":
  unittest.main()
