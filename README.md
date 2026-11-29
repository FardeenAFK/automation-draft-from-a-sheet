# Draft from a sheet

Every row marked ready becomes a structured first draft, and a finished post becomes social posts.

## The problem it solves

A small marketing firm where a technical blog post took about 16 hours and social posts were rewritten from each blog by hand.

## Run it

Open it on a screen (the easy way):

```bash
python3 app.py
```

Your browser opens a page with the sample data on the left. Change anything, press **Run the automation**, and the files it makes appear on the right. Nothing leaves your computer.

Or run it in the terminal:

```bash
python3 run.py
```

It needs Python 3.9 or newer and nothing else. It reads the files in `sample/` and writes to `out/`.

## What you get

- `out/drafts/`: one outline per ready topic, with prompts for the writer and a pre-publish checklist
- `out/social/linkedin.txt` and `x.txt`: posts pulled from the finished blog's own sentences

## To use it for real

The draft is an outline, not finished copy: a person still writes and approves every post. Point it at a real spreadsheet to go live.

## Sending the emails

Emails are saved as drafts (`.eml` files you can open in any mail app). To send them from your own mail account:

```bash
python3 send.py --dry-run
```

That lists what would be sent. Set `SMTP_HOST`, `SMTP_USER`, `SMTP_PASS` and `SMTP_FROM` (see the top of `send.py`), then run `python3 send.py`. Without those, nothing is ever sent.

## Check that it works

```bash
python3 -m unittest discover tests
```

Four end-to-end checks: every output is made, a second run is safe, nothing is sent without a mail account, and the screen runs the tool.

## Where the idea comes from

This is my own demo build of the kind of automation described in a published case study: Basilica (built by a consultant with Make). [Read their story](https://www.make.com/success-stories/make-helped-basilica-nearly-triple-blog-output).

I did not build their system and have not worked with them. The sample data here is made up.

More automations: [afk-automations](https://github.com/FardeenAFK/afk-automations)
