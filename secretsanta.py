
import base64
import json
import os
import random
import html
import subprocess
import secrets
import re
from pathlib import Path

from cryptography.hazmat.primitives.ciphers.aead import AESGCM

OUTPUT_DIR = Path(__file__).parent / "Test" / "pages"
OUTPUT_DIR.mkdir(exist_ok=True)
GIT_EXE = r"C:\Program Files\Git\cmd\git.exe"

GITHUBACC = "jacekcarski-a11y"
REPO = "-a-igoat"
URL = f"https://{GITHUBACC}.github.io/{REPO}"
REPO_DIR = Path(__file__).parent / "Test" / REPO


otroci = ['Luka', 'Vegi', 'Matija']
tozilnik = ['Luko', 'Vegija', 'Matijo']


tozilnikdict = dict(zip(otroci,tozilnik))

def random_otroci (o):
    zmesanitoz = []
    while True:
        zmesani = o[:]
        random.shuffle(zmesani)
        if all(a != b for a,b in zip(otroci, zmesani)):
            for i in zmesani:
                zmesanitoz.append(tozilnikdict[i])
            return dict(zip(otroci,zmesanitoz))

def git(*args):
    subprocess.run([GIT_EXE, "-C", str(REPO_DIR), *args], check=True)
        
TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Secret Santa</title>
<style>
  * { box-sizing: border-box; }
  body {
    margin: 0; min-height: 100vh; display: flex; flex-direction: column;
    align-items: center; justify-content: center; text-align: center;
    background: linear-gradient(#0b1d3a, #1c3f6e); color: #fff;
    font-family: Georgia, "Times New Roman", serif; overflow: hidden;
  }
  h1 { margin: 0 0 6px; font-size: 2rem; }
  .hint { opacity: .85; margin-top: 14px; transition: opacity .4s; }

  .scene { position: relative; width: 220px; height: 220px; margin-top: 70px; cursor: pointer; }
  .box { position: absolute; bottom: 0; left: 10px; width: 200px; height: 130px;
         background: #c0392b; border-radius: 6px; z-index: 3; }
  .box::after { content: ""; position: absolute; left: 90px; top: 0; width: 20px; height: 100%; background: #f1c40f; }
  .lid { position: absolute; bottom: 130px; left: 0; width: 220px; height: 44px;
         background: #e74c3c; border-radius: 6px; z-index: 4;
         transform-origin: left bottom; transition: transform .9s ease; }
  .lid::after { content: ""; position: absolute; left: 100px; top: 0; width: 20px; height: 100%; background: #f1c40f; }
  .scene.open .lid { transform: rotate(-75deg) translateX(-10px); }

  .letter {
    position: absolute; left: 20px; bottom: 20px; width: 180px; min-height: 120px;
    background: #fffdf5; color: #3b2a1a; border-radius: 4px; padding: 14px 10px;
    z-index: 2; opacity: 0; transform: translateY(0) scale(.6);
    transition: transform 1.1s ease .6s, opacity .5s ease .6s;
    box-shadow: 0 6px 20px rgba(0,0,0,.4);
  }
  .scene.open .letter { opacity: 1; transform: translateY(-200px) scale(1.55); z-index: 5; }
  .letter small { display: block; font-size: .6rem; }
  .letter .to { font-size: .75rem; margin-bottom: 6px; }
  .letter .name { font-size: 1.35rem; font-weight: bold; color: #c0392b; margin: 6px 0; word-break: break-word; }

  .flake { position: fixed; top: -20px; color: #fff; pointer-events: none;
           animation: fall linear infinite; }
  @keyframes fall { to { transform: translateY(110vh); } }
</style>
</head>
<body>
  <h1>Secret Santa</h1>
  <p id="greeting"></p>

  <div class="scene" id="scene">
    <div class="letter">
      <small class="to" id="to"></small>
      <small>Letos obdaruješ:</small>
      <div class="name" id="receiver"></div>
      <small>🤫</small>
    </div>
    <div class="box"></div>
    <div class="lid"></div>
  </div>
  <p class="hint" id="hint">Pritisni na darilo, če te zanima, koga letos obdaruješ!</p>

<script>
  const DATA = "__DATA__";
  const b64 = s => Uint8Array.from(
    atob(s.replace(/-/g, "+").replace(/_/g, "/")), c => c.charCodeAt(0));

  (async function () {
    try {
      const raw = b64(DATA);
      const key = await crypto.subtle.importKey(
        "raw", b64(location.hash.slice(1)), "AES-GCM", false, ["decrypt"]);
      const plain = await crypto.subtle.decrypt(
        { name: "AES-GCM", iv: raw.slice(0, 12) }, key, raw.slice(12));
      const info = JSON.parse(new TextDecoder().decode(plain));
      document.getElementById("greeting").textContent = "Živjo " + info.giver + "!";
      document.getElementById("to").textContent = "Dragi " + info.giver + ",";
      document.getElementById("receiver").textContent = info.receiver;
    } catch (e) {
      document.getElementById("greeting").textContent =
        "This link is incomplete. Please use the full link from your email." + key;
      document.getElementById("scene").style.display = "none";
      document.getElementById("hint").style.display = "none";
    }
  })();


  document.getElementById("scene").addEventListener("click", function () {
    this.classList.add("open");
    document.getElementById("hint").style.opacity = 0;
  });

  for (let i = 0; i < 40; i++) {
    const f = document.createElement("div");
    f.className = "flake";
    f.textContent = "\u2744";
    f.style.left = Math.random() * 100 + "vw";
    f.style.fontSize = (10 + Math.random() * 16) + "px";
    f.style.animationDuration = (5 + Math.random() * 8) + "s";
    f.style.animationDelay = (-Math.random() * 10) + "s";
    document.body.appendChild(f);
  }
</script>
</body>
</html> """

for old in REPO_DIR.glob("*.html"):
    old.unlink()

def make_page(giver, receiver, path):
    key = AESGCM.generate_key(bit_length=256)
    nonce = os.urandom(12)
    payload = json.dumps({"giver": giver, "receiver": receiver}).encode("utf-8")
    data = nonce + AESGCM(key).encrypt(nonce, payload, None)
    page = TEMPLATE.replace("__DATA__", base64.b64encode(data).decode())
    path.write_text(page, encoding="utf-8")
    return base64.urlsafe_b64encode(key).decode().rstrip("=")

def decrypt_check(path, key_str):
    page = path.read_text(encoding="utf-8")
    data_b64 = re.search(r'const DATA = "([^"]+)"', page).group(1)
    raw = base64.b64decode(data_b64)
    key = base64.urlsafe_b64decode(key_str + "=" * (-len(key_str) % 4))
    return AESGCM(key).decrypt(raw[:12], raw[12:], None)

assignments = random_otroci(otroci)



for giver, receiver in assignments.items():
    Hex = secrets.token_urlsafe(8)
    key = make_page(giver, receiver, REPO_DIR / f"{Hex}.html")
    print(f"Link od {giver} je {URL}/{Hex}.html#{key}")

git("add", "-A")
git("commit", "-m", "Add secret santa pages")
git("push")

print("konec")