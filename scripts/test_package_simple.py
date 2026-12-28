import hashlib, subprocess, sys, tempfile, unittest, zipfile
from pathlib import Path

SOURCE = Path(sys.argv.pop(1)).resolve()
SCRIPT = Path(__file__).with_name("package_simple.py")
NAMES = {"Portable": "ClickGlass.exe", "Setup": "ClickGlass-Setup.exe"}
LICENSES = {"LICENSE", "THIRD-PARTY-LICENSES.txt", "THIRD-PARTY-NOTICES.md",
            "frontend/assets/OFL.txt", "frontend/assets/Vazirmatn-OFL.txt"}
def sha(data):
    return hashlib.sha256(data).hexdigest()

def run(source, output):
    return subprocess.run([sys.executable, "-B", str(SCRIPT), str(source), str(output)],
                          capture_output=True, text=True, encoding="utf-8")

class SimplePackages(unittest.TestCase):
    def test_exact_inputs_and_clean_root(self):
        with tempfile.TemporaryDirectory() as tmp, zipfile.ZipFile(SOURCE) as original:
            out = Path(tmp) / "out"
            result = run(SOURCE, out)
            self.assertEqual(result.returncode, 0, result.stderr)
            licenses = LICENSES | {n for n in original.namelist() if n.startswith("third-party/")}
            expected = {"SHA256SUMS-packages.txt"}
            digest_lines = []
            for label, exe in NAMES.items():
                name = f"ClickGlass-v1.6.4-{label}-Windows-x64.zip"
                expected.add(name)
                p = out / name
                with zipfile.ZipFile(p) as z:
                    self.assertIsNone(z.testzip())
                    self.assertEqual(set(z.namelist()), {exe, "Start Here.txt"} | {"Licenses/"+n for n in licenses})
                    self.assertEqual(len(z.namelist()), len(set(z.namelist())))
                    self.assertEqual(z.read(exe), original.read(exe))
                    for n in licenses:
                        self.assertEqual(z.read("Licenses/"+n), original.read(n))
                    guide = z.read("Start Here.txt").decode("utf-8-sig")
                    self.assertIn(exe, guide)
                    self.assertIn("WebView2", guide)
                    self.assertIn("SmartScreen", guide)
                    self.assertIn("کلیک", guide)
                digest_lines.append(f"{sha(p.read_bytes())}  {name}\n")
            self.assertEqual({p.name for p in out.iterdir()}, expected)
            self.assertEqual((out/"SHA256SUMS-packages.txt").read_text(), "".join(digest_lines))
            again = run(SOURCE, out)
            self.assertNotEqual(again.returncode, 0)
            self.assertEqual((out/"SHA256SUMS-packages.txt").read_text(), "".join(digest_lines))

    def test_modified_source_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            damaged = Path(tmp)/"damaged.zip"
            damaged.write_bytes(SOURCE.read_bytes()+b"!")
            out=Path(tmp)/"out"
            result = run(damaged, out)
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(out.exists())

if __name__ == "__main__":
    unittest.main()
