"""Draft from a sheet: every row marked "ready" becomes a structured first draft, and a finished post becomes social posts.

Run:  python3 run.py            (reads sample/, writes out/drafts/ and out/social/)

The draft is an outline with prompts for the writer, not finished copy: a person still writes and approves every post.
"""
import csv, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
IN = os.environ.get("AFK_INPUT") or os.path.join(HERE, "sample")      # app.py points this at its own working copy
S, OUT = IN, (os.environ.get("AFK_OUT") or os.path.join(HERE, "out"))


def draft(row):
    points = [p.strip() for p in row["points"].split("|") if p.strip()]
    out = [f"# {row['topic']}", "", f"_For: {row['audience']}. Target: 700 to 900 words._", "",
           "## Opening", f"Name the problem {row['audience']} have with this, in their words. One short story or number.", ""]
    for n, p in enumerate(points, 1):
        out += [f"## {n}. {p.capitalize()}", f"- What goes wrong when this is missing", f"- What to do, in one sentence", f"- A real example", ""]
    out += ["## What to do next", "One action the reader can take today.", "", "## Checklist before publishing",
            "- [ ] Every claim has a source or is our own experience", "- [ ] Headline says what the post delivers", "- [ ] One clear next step"]
    return "\n".join(out) + "\n"


def social(md):
    title = md.splitlines()[0].lstrip("# ")
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", " ".join(md.split("\n\n")[1:]).replace("\n", " ")) if 40 < len(s) < 200]
    linkedin = f"{title}\n\n" + "\n\n".join(sentences[:3]) + "\n\nFull post on the blog."
    x = [s for s in sentences if len(s) <= 240][:3]
    return linkedin, x


def main():
    os.makedirs(os.path.join(OUT, "drafts"), exist_ok=True)
    os.makedirs(os.path.join(OUT, "social"), exist_ok=True)
    made = skipped = 0
    for row in csv.DictReader(open(os.path.join(S, "topics.csv"), newline="", encoding="utf-8")):
        if row["status"] != "ready":
            skipped += 1
            continue
        name = re.sub(r"[^a-z0-9]+", "-", row["topic"].lower()).strip("-") + ".md"
        open(os.path.join(OUT, "drafts", name), "w", encoding="utf-8").write(draft(row))
        made += 1
    linkedin, x = social(open(os.path.join(S, "finished-blog.md"), encoding="utf-8").read())
    open(os.path.join(OUT, "social", "linkedin.txt"), "w", encoding="utf-8").write(linkedin + "\n")
    open(os.path.join(OUT, "social", "x.txt"), "w", encoding="utf-8").write("\n---\n".join(x) + "\n")
    print(f"{made} drafts written, {skipped} rows not ready. 1 LinkedIn post and {len(x)} X posts made from the finished blog. See {OUT}")


if __name__ == "__main__":
    main()
