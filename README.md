# mehmet-sprite-agent

A small personal agent running on a Fly.io Sprite, built for Mehmet's Hacksgiving entry.

**Live demo:** https://mehmet-agent-b6222.sprites.app

## What it does

- Accepts tasks, questions, notes, and reminders from a polished web page with sample prompt chips.
- Stores records in `notes.json` on the Sprite's own disk, so they survive sleep/wake cycles.
- Replies with simple rules (for example, "How many notes do I have?" returns the record count).
- Calls the Sprites connector gateway (`/v1/gateway/list`) and shows the connected GitHub connector, including the GitHub username and public repository count.
- Responsive, mobile-friendly UI with subtle transitions and reduced-motion support.

## Run it

Single file, Python standard library only:

```bash
python3 agent.py   # set PORT to change the port (default 8080)
```

On the Sprite it runs as the `agent` service and is served publicly through the Sprite URL.
