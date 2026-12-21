import runpy
import subprocess
import sys
import json
import urllib.request
from pathlib import Path
import gi
gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, GdkPixbuf
sys.path.insert(0, "/usr/local/lib/nova")
from catalog import CATALOG
import vault, reader, gallery, sound_settings

missing = [name for name in CATALOG if subprocess.run(["apt-cache", "show", name],
           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL).returncode != 0]
assert not missing, "Missing catalog packages: " + str(missing)
base = Path("/tmp/nova-test-home")
base.mkdir(parents=True, exist_ok=True)
vault.VAULT = base/"Vault"
window = vault.Window()
assert vault.available("test.txt").name == "test.txt"
window.destroy()
doc = base/"test.txt"
doc.write_text("Nova reader test")
window = reader.Window()
window.file = lambda: str(doc)
window.open_file(None)
assert window.status.get_text() == "test.txt"
window.destroy()
image = GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB, False, 8, 20, 20)
image.fill(0x336699ff)
image.savev(str(base/"test.png"), "png", [], [])
window = gallery.Window()
window.files = [base/"test.png"]
window.load_one(0, 0)
assert len(window.store) == 1
window.destroy()
sound_settings.write({"startup":"example"})
assert sound_settings.read()["startup"] == "example"
assist = runpy.run_path("/usr/local/bin/nova-assist", run_name="test_assist")
assist["write_json"](assist["MODEL_CONFIG"], {"path":"/missing/old-model.gguf"})
assert "0.5b" in assist["resolve_model"]()
window = assist["Assist"]()
window.start_engine()
request = urllib.request.Request(f"http://127.0.0.1:{window.port}/v1/chat/completions",
    data=json.dumps({"messages":[{"role":"user","content":"Say hello."}],"max_tokens":8}).encode(),
    headers={"Content-Type":"application/json"})
with urllib.request.urlopen(request, timeout=180) as response:
    assert json.load(response)["choices"][0]["message"]["content"].strip()
window.restart_engine()
window.destroy()
print("Catalog, vault, reader, gallery, sounds and local AI fallback checks passed")
