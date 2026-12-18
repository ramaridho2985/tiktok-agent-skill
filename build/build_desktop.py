#!/usr/bin/env python3
"""Build the single-skill Claude Desktop / claude.ai bundle from the plugin sources.

    python3 build/build_desktop.py            -> dist/tiktok-agent-skill/ and dist/tiktok-agent-skill.skill (zip)

Plugin layout (Claude Code):  skills/<tt-*>/SKILL.md + scripts beside it, cross-skill paths like ../tt-script/
Desktop layout (one skill):   SKILL.md (router) + references/modes/<tt-*>.md + scripts/ (flat) + assets/templates
"""
import os, re, shutil, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SK = os.path.join(ROOT, "skills")
OUT = os.path.join(ROOT, "dist", "tiktok-agent-skill")

def rewrite(body):
    body = re.sub(r"\.\./tt-[a-z]+/", "scripts/", body)
    body = re.sub(r"(?<![/\w])(python3 )(?!scripts/)([a-z_]+\.py)", r"\1scripts/\2", body)
    body = re.sub(r"\]\((hooks\.json)\)", r"](../../scripts/\1)", body)
    body = body.replace("`~/.claude/tiktok/voice.md`", "the user's voice.md (pasted in chat or kept in the Project; template in `assets/templates/voice.md`)")
    return body

def split_front(text):
    m = re.match(r"^---\n(.*?)\n---\n(.*)$", text, re.S)
    return (m.group(1), m.group(2)) if m else ("", text)

def main():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(os.path.join(OUT, "references", "modes")); os.makedirs(os.path.join(OUT, "scripts"))
    os.makedirs(os.path.join(OUT, "assets", "templates"))
    modes = []
    for d in sorted(os.listdir(SK)):
        p = os.path.join(SK, d)
        if not d.startswith("tt-"): continue
        front, body = split_front(open(os.path.join(p, "SKILL.md"), encoding="utf-8").read())
        desc = re.search(r"description: >-\n((?:  .*\n?)+)", front + "\n").group(1)
        desc = " ".join(l.strip() for l in desc.splitlines())
        first = re.split(r"(?<=\.)\s", desc, maxsplit=1)[0]
        first = re.split(r":\s", first, maxsplit=1)[0]
        if len(first) > 150: first = first[:147].rsplit(" ", 1)[0] + "..."
        modes.append((d, first))
        open(os.path.join(OUT, "references", "modes", f"{d}.md"), "w", encoding="utf-8").write(
            f"<!-- mode: {d}. In this bundle all tools are in scripts/ (run from the skill root). -->\n" + rewrite(body))
        for f in os.listdir(p):
            if f.endswith((".py", ".json")): shutil.copy(os.path.join(p, f), os.path.join(OUT, "scripts", f))
    shutil.copy(os.path.join(SK, "tiktok-agent-skill", "references", "platform-facts.md"), os.path.join(OUT, "references"))
    for t in os.listdir(os.path.join(ROOT, "templates")):
        shutil.copy(os.path.join(ROOT, "templates", t), os.path.join(OUT, "assets", "templates", t))

    front, body = split_front(open(os.path.join(SK, "tiktok-agent-skill", "SKILL.md"), encoding="utf-8").read())
    table = "\n".join(f"| `{d}` | `references/modes/{d}.md` | {s} |" for d, s in modes)
    body = body.replace("# tiktok-agent-skill (router)", "# tiktok-agent-skill")
    body = body.replace(
        "The pack is split by job. Each `tt-*` skill is a specialist with its own tools. This file decides\n"
        "which one to load and enforces the rules they all share. If the user's request clearly maps to one\n"
        "specialist, load that skill directly; if it spans several, run them in the order of the pipeline below.",
        "All specialist modes live in `references/modes/`. Decide which mode(s) the request needs, READ that mode\n"
        "file in full, and follow it. If the request spans several, run them in pipeline order. All tools are in\n"
        "`scripts/` (run them from this skill's folder: `python3 scripts/<tool>.py`).\n\n"
        "## Mode index\n\n| mode | file | use for |\n|---|---|---|\n" + table)
    body = body.replace("Scripts live in\n   each skill's folder (sibling folders of this one); call them by full path.",
                        "Scripts live in\n   `scripts/`; call them by full path.")
    body = body.replace("(templates in this pack's `templates/`)", "(templates in `assets/templates/`)")
    body = body.replace("`references/platform-facts.md` (in this folder)", "`references/platform-facts.md`")
    body = rewrite(body)
    open(os.path.join(OUT, "SKILL.md"), "w", encoding="utf-8").write(f"---\n{front}\n---\n{body}")

    zp = os.path.join(ROOT, "dist", "tiktok-agent-skill.skill")
    with zipfile.ZipFile(zp, "w", zipfile.ZIP_DEFLATED) as z:
        for base, _, files in os.walk(OUT):
            for f in files:
                if f.endswith(".pyc"): continue
                full = os.path.join(base, f)
                z.write(full, os.path.join("tiktok-agent-skill", os.path.relpath(full, OUT)))
    print(f"built {OUT} ({len(modes)} modes) and {zp}")

if __name__ == "__main__":
    main()
