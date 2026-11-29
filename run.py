"""Draft from a sheet: every row marked "ready" becomes a structured first draft, and a finished post becomes social posts.

Run:  python3 run.py            (reads sample/, writes out/drafts/ and out/social/)

The draft is an outline with prompts for the writer, not finished copy: a person still writes and approves every post.
"""
import os, re, shutil

from common import IN, OUT, Problems, one_line, read_rows, read_text, slug, write


def draft(row):
    points = [one_line(p) for p in row.get("points", "").split("|") if one_line(p)]
    out = [f"# {row['topic']}", "", f"_For: {row.get('audience') or 'our readers'}. Target: 700 to 900 words._", "",
           "## Opening", "Name the problem the reader has with this, in their words. One short story or number.", ""]
    for n, p in enumerate(points, 1):
        out += [f"## {n}. {p[:1].upper() + p[1:]}", "- What goes wrong when this is missing", "- What to do, in one sentence", "- A real example", ""]
    out += ["## What to do next", "One action the reader can take today.", "", "## Checklist before publishing",
            "- [ ] Every claim has a source or is our own experience", "- [ ] Headline says what the post delivers", "- [ ] One clear next step"]
    return "\n".join(out) + "\n"


def social(md):
    parts = [p.strip() for p in md.strip().split("\n\n") if p.strip()]
    if not parts:
        return None
    title = one_line(parts[0].lstrip("#"))
    body = one_line(" ".join(parts[1:]))
    sentences = [s for s in re.split(r"(?<=[.!?])\s+", body) if 40 < len(s) < 200]
    if not sentences:
        return None
    return f"{title}\n\n" + "\n\n".join(sentences[:3]) + "\n\nFull post on the blog.", [s for s in sentences if len(s) <= 240][:3]


def main():
    for old in ("drafts", "social"):
        shutil.rmtree(os.path.join(OUT, old), ignore_errors=True)
    problems, made, waiting, used = Problems(), 0, 0, set()
    for n, row in enumerate(read_rows(os.path.join(IN, "topics.csv")), 2):
        if row.get("status", "").lower() != "ready":            # "Ready", " READY " and "ready" all count
            waiting += 1
            continue
        if not row.get("topic"):
            problems.add(f"row {n}", "marked ready but has no topic")
            continue
        name = base = slug(row["topic"], "topic")
        k = 2
        while name in used:                                      # two topics with the same words get two files
            name, k = f"{base}-{k}", k + 1
        used.add(name)
        write(os.path.join(OUT, "drafts", name + ".md"), draft(row))
        made += 1
    blog = os.path.join(IN, "finished-blog.md")
    posts = social(read_text(blog)) if os.path.exists(blog) else None
    if posts:
        write(os.path.join(OUT, "social", "linkedin.txt"), posts[0] + "\n")
        write(os.path.join(OUT, "social", "x.txt"), "\n---\n".join(posts[1]) + "\n")
        tail = f" 1 LinkedIn post and {len(posts[1])} X posts made from the finished blog."
    else:
        tail = " No social posts: the finished blog has no full sentences yet."
    problems.save()
    print(f"{made} drafts written, {waiting} rows not ready." + tail + problems.tail())


if __name__ == "__main__":
    main()
