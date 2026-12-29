# What apps can see

How much can a program find out about your Mac without asking you? This asks thirty things the way any app you install could, and
tells you which ones got an answer. On my Mac: **30 of 30, in about a third of a second, with no permission window.**

It is the test from my video "Is Claude Desktop Spyware? I Checked My Own Copy" ([@dogancanyucel](https://www.youtube.com/@dogancanyucel)).

## Run it

You need a Mac and Python 3.9 or later. macOS does not include Python; Apple's Command Line Tools do (`xcode-select --install`). No
packages are needed.

```bash
python3 ask.py          # which of the thirty were answered
python3 ask.py --list   # the command behind each question, without running any
python3 ask.py --json   # the result as JSON
```

**It never shows your answers.** Each one is checked in memory (does this look like a serial number?) and dropped. No administrator
rights, no network, nothing written to disk. It is one short file, so read it before you run it.

If the folder is on your Desktop or in Documents or Downloads, macOS may ask whether your terminal can read that folder. That window is
about reading `ask.py`, not about the thirty questions: move the folder to your home folder and it does not come up.

For the browser, paste `page.js` into the console of any https page in Chrome. Chrome will first ask you to type `allow pasting`. That
warning is there because scammers ask people to paste code, so read the file before you do.

## My results

| Asked for | A program | In a coding agent's sandbox | A web page |
|---|---|---|---|
| hardware UUID | yes | yes | – |
| serial number | yes | yes | – |
| computer name | yes | yes | – |
| boot session ID | yes | – | – |
| processor | yes | yes | yes, family only |
| core count | yes | yes | yes |
| memory size | yes | yes | yes, rounded |
| model | yes | – | – |
| graphics chip | yes | yes | yes |
| disk size | yes | yes | – |
| battery state | yes | yes | yes |
| network interfaces | yes | yes | – |
| local IP address | yes | yes | – |
| hardware network address | yes | yes | – |
| DNS servers | yes | – | – |
| proxy settings | yes | – | – |
| listening ports | yes | – | – |
| hosts file | yes | yes | – |
| user name | yes | yes | – |
| groups, admin or not | yes | yes | – |
| language and region | yes | yes | yes |
| time zone | yes | yes | yes |
| seconds since last key or mouse | yes | yes | – |
| time since start | yes | – | – |
| running programs | yes | – | – |
| installed apps | yes | yes | – |
| disk encryption on or off | yes | – | – |
| system protection on or off | yes | yes | – |
| virtual machine or not | yes | – | – |
| system version | yes | yes | yes |
| **Total** | **30** | **21** | **8** |

- **A program:** macOS 26.6.2 on an Apple silicon Mac, December 29, 2026. Run from a terminal, and again from a brand-new app that
  had no permissions; the macOS permission log (TCC) recorded no prompt for either.
- **In a coding agent's sandbox:** the same file, run where a coding agent runs its commands (macOS Seatbelt). Another sandbox has other
  rules, so expect another number.
- **A web page:** Chrome 159, December 28, 2026. It learns only the processor's family directly, but the graphics chip's name often
  gives away the rest.

## What this does and does not show

- None of this is new. Every command comes with macOS and has honest uses. The point is that you are not told.
- It shows what a program **can** ask. It says nothing about what any particular app does ask, keeps or sends.
- It does not look at your files, photos, messages, camera, microphone or screen. macOS does ask you before many of those.
- Apps from the Mac App Store must run in Apple's App Sandbox, which has its own rules. I did not measure it here.
- The questions are of the same kinds the researchers in the video found in Claude Desktop. The commands are my own choice: this is not
  that check, and it does not copy its code.
- Your number can be lower: a desktop Mac has no battery, and a virtual machine or a company-managed Mac can refuse more.

Tests: `python3 -m unittest`. MIT license.
