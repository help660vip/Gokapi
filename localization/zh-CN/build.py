"""Build the Simplified Chinese JavaScript overlay for Gokapi 2.2.4."""
import argparse
import hashlib
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
JS = ROOT / "internal/webserver/web/static/js/min"
CUSTOM = ROOT / "custom"
SCRIPTS = {
    "admin": "admin.min.22c2879918.js",
    "all_public": "all_public.min.js",
    "public_upload": "public_upload.min.js",
    "end2end_admin": "end2end_admin.min.22c2879918.js",
}
# Only replace whole, known string literals in the pinned upstream assets.
LITERALS = re.compile(r"""(["'`])((?:\\.|(?!\1).)*?)\1""", re.S)
VARIABLES = re.compile(r"\$\{[^}]+\}")


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()[:12]


def read(path):
    return path.read_text(encoding="utf-8")


def replace_once(text, before, after):
    if text.count(before) != 1:
        raise ValueError(f"Upstream source changed near {before!r}")
    return text.replace(before, after)


def build():
    messages = json.loads(read(HERE / "messages.json"))
    unused = set(messages)

    def translate(match):
        quote, source = match.groups()
        if source not in messages:
            return match[0]
        target = messages[source]
        if quote in target or sorted(VARIABLES.findall(source)) != sorted(VARIABLES.findall(target)):
            raise ValueError(f"Check quotes and placeholders in {source!r}")
        unused.discard(source)
        return quote + target + quote

    templates = {path: read(path) for path in (ROOT / "templates").glob("*.tmpl")}
    generated = {}
    for name, filename in SCRIPTS.items():
        text = read(JS / filename)
        if name == "all_public":
            text = replace_once(text, 'e==0?"Never":Date.now()', 'e==0?"永不过期":Date.now()')
        if name == "admin":
            text = replace_once(text, "${i}${s.label} ${r}${o.label}",
                                "${i}${zhUnits[s.label]} ${r}${zhUnits[o.label]}")
            text = replace_once(text, "function formatDuration(e){",
                                'function formatDuration(e){const zhUnits={y:"年",d:"天",h:"小时",m:"分钟",s:"秒"};')
            text += "\n" + read(HERE / "calendar.js")
        text = LITERALS.sub(translate, text)
        asset = f"{name}-zh-{digest(text)}.js"
        generated[CUSTOM / asset] = text
        pattern = re.compile(rf"\./custom/{name}-zh-[0-9a-f]{{12}}\.js")
        if not any(pattern.search(t) for t in templates.values()):
            raise ValueError(f"Missing template reference for {name}")
        for path in templates:
            templates[path] = pattern.sub(f"./custom/{asset}", templates[path])
    if unused:
        raise ValueError(f"Unmatched translations: {sorted(unused)}")
    generated[CUSTOM / "version.txt"] = str(int(digest(read(CUSTOM / "custom.css"))[:7], 16)) + "\n"
    return {**generated, **templates}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Validate without changing files")
    args = parser.parse_args()
    changed = []
    for path, content in build().items():
        if not path.exists() or read(path) != content:
            changed.append(str(path.relative_to(ROOT)))
            if not args.check:
                path.write_bytes(content.encode())
    if changed and args.check:
        raise SystemExit("Outdated files: " + ", ".join(changed))
    print("Updated: " + ", ".join(changed) if changed else "Chinese assets are up to date.")


if __name__ == "__main__":
    main()
