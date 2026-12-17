# Tokimeki Memorial 3 - Where We Promised to Meet

Preview 19 translation source. This is the editable project for the unofficial English patch. The dialogue was AI-translated. You can use these tools to translate the game by hand. The files contain story spoilers.

1. Read [the editing guide](tm3/README.md) and [the build instructions](tm3/PREVIEW.md). Run the commands below from inside the tm3 folder, using Python 3.9 or later.
2. Supply your own Japanese SLPM-65080 v1.03 ISO. To see the original Japanese, extract text candidates privately. Match sector and byte offset with the locations in the English tables. Some dialogue boxes combine several entries. Some entries occur in multiple places.
3. Edit the translation field in the UTF-8 CSVs in story/chapters. Preserve quoting, names, commands, byte budgets and source hashes. See the guide for the other tables and text drawn into graphics.
4. Build to a new path. Check the result in-game. Choose a fresh output name each time.

```sh
python3 -B story.py "/path/to/Japan.iso" --extract "/private/path/candidates.csv"
python3 -B story.py "/path/to/Japan.iso" --output "/path/to/English-test.iso"
```

For Play! only, add --play to the build command. Keep disc images, Japanese exports, saves and firmware out of your repository.

## Making a standard xdelta patch

Build the English ISO from this source first. Players only need the separate xdelta patch download and their own Japanese ISO. To prepare a patch for your edits, use xdelta3 with large file support. These examples use xdelta3 3.0.11.

```sh
xdelta3 -e -S none -A -D -s "/path/to/Japan.iso" "/path/to/English-test.iso" "my-edit.xdelta"
xdelta3 -d -s "/path/to/Japan.iso" "my-edit.xdelta" "/path/to/roundtrip.iso"
```

Compare the SHA-256 of roundtrip.iso with English-test.iso. They must match. Give your edits a distinct version and filename. To make a Play! patch, repeat with the --play build and the same Japanese original.

The archived test history in PREVIEW.md predates later PCSX2 tests. Years 1 and 2 were subsequently spot-checked on PCSX2 2.8.2 on Linux, including a Year 2 Hilltop Park date and a save and reload. These checks used separate saves.
