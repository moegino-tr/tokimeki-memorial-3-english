# Translating Tokimeki Memorial 3 by hand

If you want to make your own translation, I’d love for you to [fork this project](https://github.com/moegino-tr/tokimeki-memorial-3-english/fork). A fork is your own copy on GitHub. You can keep the parts of the Preview 19 AI draft you like, rewrite every line from the Japanese or just use the tools. You’re welcome to publish your own patch without asking me first or sending changes back.

## Start your own translation

1. Follow the fork link, choose the account that will own your copy and select **Create fork**.
2. On your copy, select **Code → Download ZIP** and unzip it, or clone your fork with Git. If you use the ZIP, save your edited files back to your fork when you want to share them.
3. [Pick a scene](#find-a-scene) and [compare it with the Japanese](#read-the-japanese-alongside-the-draft). When you’re ready, [make a patch](#making-a-standard-xdelta-patch) and share it from your fork. Give it a distinct name so players know which version they’re using.

**Story spoilers follow.**

## Suggest a line without installing anything

[Open an issue](https://github.com/moegino-tr/tokimeki-memorial-3-english/issues/new?body=%2A%2AScene%20and%20choice%2A%2A%0A%0A%2A%2AFile%20and%20location%20%28if%20known%29%2A%2A%0A%0A%2A%2ACurrent%20English%2A%2A%0A%0A%2A%2ASuggested%20English%2A%2A%0A%0A%2A%2AWhy%2A%2A%0A%0A%2A%2AWhat%20I%20checked%20%28Japanese%20text%2C%20audio%2C%20English%20only%2C%20in%20game%29%2A%2A%0A%0A) with the scene, the current English, your version and why you prefer it. If you only remember what you saw in the game, give the character, date or place and the choice you picked. English-only feedback on voice and flow helps too. Say whether you checked the Japanese, heard the audio or played the scene.

Here's an example you can copy and adapt. The proposed wording is just one reading.

> **Scene** — Yukiko, April Fools' Day, after the station prank.<br>
> **File and location** — `story/chapters/yukiko.csv`, `1797/1343`<br>
> **Current** — There's nobody there!<br>
> **Suggested** — Hey! Nobody was there!<br>
> **Why** — She's back from the station. I read her first word as a complaint directed at the player. “Hey!” gives her a beat to protest before she tells him what happened.<br>
> **Checked** — Japanese text and nearby lines. Still need to hear how she delivers it.

## Find a scene

Browse the [chapter files](tm3/story/chapters) or search the downloaded `tm3/story` folder for a few distinctive English words. A name or line break can split a sentence. Try a shorter phrase if the whole quote doesn't match.

| What you want to review | Where to look |
| --- | --- |
| A character event | Start with her file, e.g. [Yukiko](tm3/story/chapters/yukiko.csv) or [Emi](tm3/story/chapters/emi.csv). |
| A character across several scenes | Also look in [phone calls](tm3/story/chapters/phone.csv), [café conversations](tm3/story/chapters/tea.csv), dates by place such as [Marine Bridge](tm3/story/chapters/bridge.csv), and [endings](tm3/story/chapters/endings.csv). |
| Opening, walks or clubs | [Opening](tm3/story/opening.csv), [walks](tm3/story/walks.csv), [clubs](tm3/story/clubs.csv) and [group walks](tm3/story/chapters/homewalk.csv) use several formats. |
| Diaries | Edit `english` in [story/diary](tm3/story/diary). Keep the page ID and name markers. See the [diary rules](tm3/README.md#editing-the-diaries-and-extras). |
| Menus, captions or lettering in pictures | See the [technical guide](tm3/README.md) for each format. Some English is drawn directly into artwork. |

### Taking over a character or route

If you want to coordinate with other translators here, [check open issues](https://github.com/moegino-tr/tokimeki-memorial-3-english/issues) and post the scenes you plan to cover. Keep a short note of names, recurring jokes and changes in how the characters address each other. When handing off, list what you reviewed, which choices you followed, what still needs a second reading and the next location to pick up.

For example, a handoff could read “Yukiko, April Fools' Day, `1797`. Reviewed the station prank through `1797/1343` on the ‘Say hi’ path. Check how annoyed she sounds, then pick up at `1797/1378`. ‘Leave her be’ still needs a pass.”

## Read the Japanese alongside the draft

1. Use the files from your fork or [download and unzip the original project](https://github.com/moegino-tr/tokimeki-memorial-3-english/archive/refs/heads/main.zip). Open a terminal in the `tm3` folder that contains `story.py`. Use Python 3.9 or later. On Windows you can substitute `py -3` for `python3`.
2. Use your own uncompressed Japanese PS2 disc image (SLPM-65080 v1.03). Replace the example paths below with yours. Choose an existing private folder outside the project and a fresh filename. This reads the disc and writes likely Japanese text fragments to a table (CSV).

```sh
python3 -B story.py "/path/to/Japan.iso" --extract "/private/path/candidates.csv"
```

3. Open your local copy of [yukiko.csv](tm3/story/chapters/yukiko.csv) and the private `candidates.csv` side by side. In a spreadsheet, import both as UTF-8, comma-separated, with double quotes around fields. Set columns to **text** so locations stay intact. Use the spreadsheet for reading. Save edits in a plain text editor.
4. Each location pairs a script’s starting sector with a position inside the decoded script (byte offset). Find `1797/1343` in `locations`. In the Japanese file, filter `sector` to `1797` and `offset` to `1343`. Read `original`. Both records should say `26` under `bytes` and have the same source fingerprint (`source_sha256`, starting with `73dab9e8`). If they disagree, flag the location for review.
5. Clear the offset filter and read around the line. Try hiding the English column and drafting the exchange before comparing. At `823` the player tells Yukiko an idol group is filming by the station. At `1073` he thinks about how easily she fell for it. At `1527` she starts to realize what day it is. Would your choice of words give away the joke too soon?

The export can miss short replies, punctuation and text without kana. It also includes internal game prompts. One speaker's thought may span several rows, and neighboring lines may belong to different choices. Check the scene in the game when the order matters. A missing match is worth flagging.

## Edit one chapter line

In a text editor, find `1797/1343` in `tm3/story/chapters/yukiko.csv`. Change only the last field, `translation`. For the example, replace `"There's nobody there!"` with `"Hey! Nobody was there!"`. Save as UTF-8. Check that only your intended text changed.

- **Keep the row intact.** Leave the other five fields, including the speaker and byte count, alone. Keep the outer quotes. Write a double quote inside the text twice, as in `"He said ""yes""."`. Use real line breaks inside the quotes.
- **Read across names.** In the same file, `1797/108` ends in `that ` and `1797/137` begins with `? Let's`. The game inserts the name between them. Keep the trailing space. Preserve leading `: `, intentional spaces and `{family} {given}`. Leave rows marked `speaker` alone.
- **Check for repeats.** The row starting with `1797/415` also contains `1797/2222` and `2105/3188`. One edit changes all three. If your wording only works in one scene, mention that location in an issue.
- **Check the space.** A dialogue box holds up to three lines of 36 characters each. Fragments joined by a name share those three lines. Use straight quotes and apostrophes. The game packs common phrases into fewer bytes, so even a short line can exceed its slot. Try rephrasing if it won't fit.
- **Keep choices short.** Allow at most 24 visible characters including expanded names. Preserve each `@` in order in a `choice`. Keep `direct` replies free of `@`. See the [chapter rules](tm3/README.md#editing-the-new-chapters) for special cases.

## Check and share your work

From `tm3`, run this quick check without a disc. It reads the chapter tables and checks that most lines fit. The build also checks line breaks across joined fragments. The quick check skips `direct` replies and choices with `@` because they need commands from the disc.

```sh
python3 -B -m unittest test_story.StoryTest.test_chapter_index
```

Look for `OK`. For `Check line wrapping`, shorten or rebreak the line. For `Need at least two spare bytes`, try different wording. The text must fill the slot exactly or leave at least two bytes free.

Save your changes in your fork. If you’d also like them included here, you can open a pull request or paste a suggestion in an issue. Include your reasoning and any checks still needed. Keep disc images, Japanese exports, saves and firmware private and outside the repository.

### Optional game test

Use a fresh output path with at least 4.7 GB free. For Play! only, add `--play` to the build command. See [build details](tm3/PREVIEW.md#building-a-new-iso) for disc verification and drive requirements.

```sh
python3 -B story.py "/path/to/Japan.iso" --output "/private/path/English-test.iso"
```

Boot the new image from scratch and load a regular memory card save on a separate test card. An old emulator state can restore the old text. Check the speaker, names, line breaks, timing and the reply after each choice. Record which paths you actually saw.

## Making a standard xdelta patch

Build the English ISO from this source first. Players only need the separate xdelta patch download and their own Japanese ISO. To prepare a patch for your edits, use xdelta3 with large file support. These examples use xdelta3 3.0.11.

```sh
xdelta3 -e -S none -A -D -s "/path/to/Japan.iso" "/private/path/English-test.iso" "/private/path/my-edit.xdelta"
xdelta3 -d -s "/path/to/Japan.iso" "/private/path/my-edit.xdelta" "/private/path/roundtrip.iso"
```

Compare the SHA-256 of roundtrip.iso with English-test.iso. They must match. Give your edits a distinct version and filename. To make a Play! patch, repeat with the --play build and the same Japanese original.

The archived test history in [PREVIEW.md](tm3/PREVIEW.md) predates later PCSX2 tests. Years 1 and 2 were subsequently spot-checked on PCSX2 2.8.2 on Linux, including a Year 2 Hilltop Park date and a save and reload. These checks used separate saves.
