# Instagram Unfollower Checker

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![Stdlib only](https://img.shields.io/badge/dependencies-stdlib%20only-brightgreen.svg)](#install)
[![Privacy first](https://img.shields.io/badge/privacy-local%20only-purple.svg)](#privacy-and-terms-of-service)

Find who unfollowed you, who doesn't follow you back, and who your mutuals
are — **using only Instagram's official data export**.

> **How this works (and how it doesn't)**
>
> This tool reads the followers/following JSON files from Instagram's
> official **"Download your information"** export, which *you* request and
> download from your own account. Everything runs locally on your machine.
>
> It does **not** scrape Instagram, does **not** automate a login, does
> **not** ask for your password, and does **not** call any Instagram API.
> There are no ToS-violating methods here — just your own data, parsed
> offline. If a tool asks for your Instagram password to show unfollowers,
> don't give it to them.

## Features

- 📥 Parses the official export formats: `followers_1.json` (list format),
  `following.json` (`relationships_following` format), split
  `followers_2.json` parts, and the nested
  `connections/followers_and_following/` layout. A plain list of usernames
  also works as a fallback.
- 📸 **Snapshots** — save a timestamped snapshot of your followers/following
  so you can compare over time.
- 🔍 **Compare** two snapshots (or export folders): unfollowers, new
  followers, accounts you started/stopped following.
- 📊 **Report** on a single export: not-following-back, fans (they follow
  you, you don't follow back), and mutuals count.
- 🧪 **Demo mode** with built-in fictional sample data — runs instantly,
  no download needed.
- 🖥️ Clean terminal tables, optional `--json` output, and `--output FILE`
  to save results.
- 🐍 Python standard library only. No dependencies, no network access,
  no account, no tracking.

## How to download your Instagram data

You need the **JSON** version of your followers/following lists. Menu names
can vary slightly between app versions; the general path is:

1. Open Instagram and go to your profile → menu (☰) → **Settings and
   privacy**.
2. Open **Accounts Centre** → **Your information and permissions**.
3. Tap **Download your information** → **Download or transfer information**.
4. Select your Instagram account, then choose **Some of your information**.
5. Tick **Followers and following** (under "Connections"), then tap **Next**.
6. Choose **Download to device**.
7. Set the date range to **All time** and — this is the important part —
   set the format to **JSON** (not HTML).
8. Tap **Create files** and wait. Instagram prepares the export and
   notifies you (it can take a few minutes to a few hours).
9. Download the zip file, extract it, and point this tool at the extracted
   folder. Inside you should find files like:

   ```text
   connections/followers_and_following/followers_1.json
   connections/followers_and_following/following.json
   ```

> Tip: request a fresh export whenever you want a new snapshot. Comparing
> an old snapshot with a newer export is how unfollowers are detected —
> this tool can't (and won't) watch your account in real time.

## Install

Requires Python 3.9 or newer. There is nothing else to install.

```bash
git clone https://github.com/monk2021/instagram-unfollower-checker.git
cd instagram-unfollower-checker
python3 -m instagram_unfollower_checker demo
```

Optionally, install it as a command:

```bash
pip install .
instagram-unfollower-checker demo
```

## Usage

### Demo (fictional sample data)

```bash
python3 -m instagram_unfollower_checker demo
# or: python3 unfollower_checker.py demo
```

### Report on your export

```bash
python3 -m instagram_unfollower_checker report /path/to/extracted-export
```

Shows followers/following counts, mutuals, accounts not following you
back, and fans. Try it on the included fictional sample:

```bash
python3 -m instagram_unfollower_checker report sample_export/
```

### Save a snapshot

```bash
python3 -m instagram_unfollower_checker snapshot /path/to/extracted-export
# writes snapshots/snapshot-YYYYMMDD-HHMMSS.json
```

Use `--snapshots-dir DIR` to store snapshots somewhere else.

### Compare two snapshots (find unfollowers)

Weeks later, download a fresh export, snapshot it, then compare old → new:

```bash
python3 -m instagram_unfollower_checker compare \
    snapshots/snapshot-20260101-120000.json \
    snapshots/snapshot-20260201-120000.json
```

`compare` also accepts export folders directly, in any mix:

```bash
python3 -m instagram_unfollower_checker compare old-export/ new-export/
```

### JSON output and saving to a file

Every subcommand supports `--json` and `--output FILE`:

```bash
python3 -m instagram_unfollower_checker report sample_export/ --json
python3 -m instagram_unfollower_checker compare old/ new/ --output report.txt
```

## Example output

```text
$ python3 -m instagram_unfollower_checker demo
Demo report (fictional sample data)
===================================
  Followers : 8
  Following : 7
  Mutuals   : 4

Not following you back (3)
--------------------------
    1. @ivan_invents
    2. @judy_jogs
    3. @karl_kicks

Fans (you don't follow back) (4)
--------------------------------
    1. @alice_wonder
    2. @dave_draws
    3. @grace_gardens
    4. @heidi_hikes
```

_(Output trimmed for the README; mutuals are listed too.)_

## Screenshots

<!-- TODO: add a real screenshot, e.g. docs/screenshot.png, and replace this placeholder. -->

_Screenshot placeholder — a terminal screenshot of `demo` / `compare`
output will go here._

## Privacy and Terms of Service

- **Your data stays yours.** The tool runs entirely offline on files you
  downloaded from Instagram yourself. Nothing is uploaded anywhere; there
  is no analytics, telemetry, or network code at all.
- **No credentials.** It never asks for your username or password and
  cannot log in to anything.
- **No scraping, no automation, no API abuse.** The only input is the
  official "Download your information" export that Instagram provides to
  every account holder. Using your own exported data does not violate
  Instagram's Terms of Service.
- **Snapshots are personal data.** Snapshot files contain lists of
  usernames. They are git-ignored by default (`snapshots/`) — keep it that
  way, and don't commit your real export to a public repo.
- **Honest use.** This is for understanding your own account. Please don't
  use follower lists to harass, spam, or mass-message people.

## Limitations

- Detection is only as fresh as your latest export. Someone who unfollows
  and refollows between two exports won't show up.
- A username change looks like an unfollow plus a new follow — the export
  only contains current usernames.
- Deactivated/deleted accounts disappear from the export and will look
  like unfollowers.

## Development

Run the test suite (standard library `unittest`, no dependencies):

```bash
python3 -m unittest discover -s tests -v
```

## License

[MIT](LICENSE) © 2026 Dhruv Yadav
