# Draft from a sheet

Every row marked ready becomes a structured first draft, and a finished post becomes social posts.

![The tool running on its sample data](docs/demo.gif)

## Why this is useful

**Who it is for.** Teams that publish on a schedule.

**What goes wrong by hand.** The hardest part of a post is the blank page. Every writer structures things differently, and the social posts get written in a hurry at the end, or not at all.

**What changes.** Every topic starts from the same solid outline with a pre-publish checklist, and the social posts are pulled from the finished text. A person still writes and approves every post.

The firm in the original story reported 5 to 6 hours saved per post and nearly three times the output. That figure is theirs, from what they have published, not a promise about your business.

![Three jobs done by hand become outputs made automatically](docs/how-it-works.svg)

## Try it in one minute

```bash
python3 app.py
```

Your browser opens a page with the sample data on the left. Change anything, press **Run the automation**, and the files it makes appear on the right. Nothing leaves your computer.

Or run it in the terminal with `python3 run.py`. It needs Python 3.9 or newer and nothing else. It reads `sample/` and writes to `out/`.

## What you get

- `out/drafts/`: one outline per ready topic, with prompts for the writer and a pre-publish checklist
- `out/social/linkedin.txt` and `x.txt`: posts pulled from the finished blog's own sentences

## When the data is messy

- `ready`, `Ready` and ` READY ` all count as ready.
- Two topics that would get the same file name get two files.
- A row marked ready with no topic is listed in `out/problems.txt`.
- If the finished blog has no full sentences yet, it says so and makes no empty social posts.

## Sending the emails

Emails are saved as drafts (`.eml` files you can open in any mail app). `python3 send.py --dry-run` lists what would be sent. To send from your own mail account, set `SMTP_HOST`, `SMTP_USER`, `SMTP_PASS` and `SMTP_FROM` (see the top of `send.py`) and run `python3 send.py`. Without those, nothing is ever sent.

## Check that it works

```bash
python3 -m unittest discover tests
```

## To use it for real

The draft is an outline, not finished copy: a person still writes and approves every post. Point it at a real spreadsheet to go live.

## Where the idea comes from

This is my own demo build of the kind of automation described in a published case study: Basilica (built by a consultant with Make). [Read their story](https://www.make.com/success-stories/make-helped-basilica-nearly-triple-blog-output).

I did not build their system and have not worked with them. The sample data here is made up.

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)
