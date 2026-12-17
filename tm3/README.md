# Tokimeki Memorial 3 · English preview and translation drafts

**Translating by hand?** [Start with one scene](../START-HERE.md). The guide walks through a real exchange, matching Japanese to English, editing a line and handing it off for review.

## Preview history

Use the [preview instructions](PREVIEW.md) to build a separate playable ISO. Preview 19 finishes the remaining English graphics, captions and script passes: 184 more illustrated backgrounds, 210 labels on 162 three-dimensional models, the remaining minigame sprite sheets, 88 redrawn Latin glyphs with tighter punctuation spacing, English subtitles for spoken audio (opening song lyrics, Legend Hill narrations, Free Talk interviews, school ceremonies, planetarium shows, Sports Day announcements, overheard scenes and 228 minigame voice triggers), spoken noun phrases for all 232 items, 217 credit labels (including 122 romanized staff names), the development and early-walk scripts, and over 9,000 dialogue and diary revisions checked against the original Japanese voices and playtests.

Preview 18 revised 67 choices and 10 lines of zoo dialogue, translated 25 more backgrounds and fixed capitalization after optional names that end a line. The text on the handwritten note matches all nine scenes that quote it.

Preview 17 revises invitations and meeting places, fixes capitalization after voiced names and gives the title an English subtitle. The opening legend uses darker lettering.

Preview 16 adds the English classroom list, closer spacing for names and replies, signs at school and Riverside Park, and a controller fix for Play! 0.70. The command in the preview instructions selects this fix.

Preview 15 translates the legend among the cherry blossoms and the school festival performances. The Astronomy Club compatibility test now includes prompts and reactions.

Preview 14 translates the startup checks, the voice pronunciation editor, voice file prompts and the remaining warnings in the graduation record editor. The school entrance sign is now in English. The voice files still use the original Japanese name readings.

Preview 13 translates the graduation scroll, the characters’ lives after school, cast and staff headings, and the prompts for saving graduation records and system data. It also restores two missing lines about Emi’s future.

Preview 12 put all eight diaries on the disc in English. It also translated the Heart Chart, the Extras buttons and record prompts, Sound Mode and 12 character cards.

Preview 11 translated the computer, hobbies, all 232 item records, ten profiles, the options screens, the exam board, four minigame tutorials and the Astronomy Club's horoscope. The 239 date scripts from Preview 10 are included.

Preview 10 translated the remaining 231 dedicated date scripts and revised the eight Riverside Park scripts. The 239 date scripts include the girls’ replies, the player’s choices, seasonal scenes, interrupted dates and rainy days.

Preview 9 added 390 scripts. They include the eight girls’ individual stories and confession scenes, double dates, birthday gifts and more walks home. The 30 New Year’s card pictures now have English greetings.

Preview 8 added 114 event scripts. They include class assignments and grades, club absences, Sports Day, tournaments, the school festival, the class trip, Christmas, New Year's, Valentine's Day, White Day, exam results and the farewell party. The player's reactions to 30 New Year's cards are in a separate part of the disc.

Preview 7 added the café conversations for all eight girls, including topic selection, repeated questions, changing what you call someone, and the answers she gives at different stages of your relationship.

Preview 6 added calls and invitations, eight Riverside Park dates, the player’s birthday, character names, the address book, the outfit screen, holidays and location labels.

Preview 5 added 24 walk-home scripts for eight girls. They cover asking, being asked, small talk, exchanging phone numbers and arranging dates.

Preview 4 added all ten club sign-ups, the rules for staying in each club and classmates' reactions to leaving. It also added item controls, 52 item names and descriptions, health and school notices, and some after-school and date prompts.

The earlier previews cover the title and System buttons, profile entry, the school schedule, weekend activities, stats, dates, memory card prompts, 209 entries in [opening.csv](story/opening.csv), 65 in [chitose.csv](story/chitose.csv) and five setup strings. Some entries are punctuation or part of a line split by a voice or name command. The diary and menu drafts below remain separate reading copies.

## Date signs and school notices

[notices.py](notices.py) adds two rainy Hilltop Park stones, four views of the station and fourteen zoo entrances. It also handles the class list heading, club dismissal notice, Christmas invitation, drama letter and handwritten note. The four rainy views with an umbrella preserve its outline in front of the left entrance sign. [signs.py](signs.py) keeps all five original compressed strip positions and the original colors for each picture.

The zoo sign, the scene heading in [places.py](places.py) and four issues of [Moegino Watcher](watcher.py) use “Mikinohara Zoo”. The original spells it 美樹ノ原動物園. The magazine, [articles](gameweb.py), location caption and [zoo scripts](story/chapters/zoo.csv) now use “Dog & Cat Land” for the seasonal exhibit. Keep the two handwritten lines and their punctuation in sync with the nine quotations in [endings.csv](story/chapters/endings.csv) and [graduation.csv](story/chapters/graduation.csv). Run [test_signs.py](test_signs.py) after an edit.

## Preview 19 graphics, typography, captions and 3D labels

[latin.py](latin.py) redraws 88 Latin letters and symbols in the game's half-width font and tightens dot spacing for ellipses while preserving decimal points and initials.

[sceneart.py](sceneart.py) translates lettering across 184 additional backgrounds in DATA2, and [arcade.py](arcade.py) translates the remaining minigame sprite sheets in DATA1 (including Pillow Fight settings, results and buttons). [models.py](models.py) updates 210 labels across 162 three-dimensional uniforms, props and signs in DATA1 without modifying geometry or palettes. [placards.py](placards.py) also updates the generic front face of the podium stage model.

Timed English captions cover non-dialogue voice recordings without altering the Japanese audio: [captions.py](captions.py) and [planetarium.csv](story/planetarium.csv) cover all four short and four full planetarium shows; [cinema.py](cinema.py) and [voices.csv](story/voices.csv) cover the eight Legend Hill narrations, eight Free Talk interviews and Kanda's bonus message; [schoolhall.py](schoolhall.py), [ceremonies.csv](story/ceremonies.csv) and [overheard.csv](story/overheard.csv) cover the entrance and graduation speeches and 15 overheard exchanges; [fieldday.py](fieldday.py) and [field.csv](story/field.csv) cover the Sports Day starter and PA announcements; and [minivoices.py](minivoices.py) and [cheers.csv](story/cheers.csv) cover 192 minigame voice caption records (228 sound triggers, including three-legged race beat cues and Pillow Fight lines). Run [test_captions.py](test_captions.py) after editing caption tables.

[development.csv](story/chapters/development.csv) and [earlywalk.csv](story/chapters/earlywalk.csv) cover the remaining compressed scripts in DATA3 (944 translated DATA3 sectors in total). [inventory.py](inventory.py) supplies spoken noun phrases for all 232 items in gift-exchange and TV dialogue while keeping short names in menus, and handles comma removal when an optional spoken player name is omitted. [credits.py](credits.py) covers 217 of 246 distinct credit strings, including 122 staff names cross-checked against public English credits; unconfirmed readings and backer names retain the original spelling.

## Date invitations and names

[places.py](places.py) keeps short map labels, the invitation and the meeting place separate. For the cinema those are “Cinema”, “the movies” and “the cinema”. The game picks the rendezvous from its original table. The lookup for command `80 65` uses the new labels at `0x604910`. Command `81 4D` still selects the activity, including seasonal events. Keep the original destination IDs, even when several dates start at the station or bus terminal. Check the 16 invitations, 70 meeting replies and 70 reminders in [phone.csv](story/chapters/phone.csv) and [homewalk.csv](story/chapters/homewalk.csv).

Mark an English reply as `addressed` only after the exact player name command, comma and voice cue checked by [chapters.py](chapters.py). Write the line as a sentence without the name. If the game prints the name and the comma, [runtime.py](runtime.py) makes the first letter lowercase. Keep “I”, proper names and acronyms as ordinary `line` entries. The cue may follow a comma or a comma and one line break. At the start of line two or three, the printer checks how the previous line ends. It stops at the first terminator within 192 bytes. All 3,598 marked locations in 442 scripts have separate checks with and without the name. Of these, 1,069 are in the dedicated date tables. The 54 revised greetings in [walks.csv](story/walks.csv) end the first sentence with a period.

[scenery.py](scenery.py) draws the English subtitle in three strips of the last title texture and changes the legend’s palette. Keep the rest of the logo and the transparency values intact. Check both title appearances and the legend against the petals.

## Editing the festival and Legend Hill

[exhibitions.py](exhibitions.py) reads 151 entries in [exhibitions.csv](story/exhibitions.csv). The table covers the Science Club demonstrations in DATA5 sectors 0 and 45, the speeches in 124, the tongue twister contest in 135 and the compatibility test in 5152. [stars.py](stars.py) adds the 17 readings to the same block as the compatibility test. The event text includes 31 separators, 12 guest names and two long copies of Yukiko’s essay. I could verify the spoken scenes on screen. I don’t know whether the game displays either continuous essay.

Keep each offset, speaker, voice cue and line break with its matching scene. The two ends of the thought after Rika’s speech surround a name picked from the save. Allow room for “Princess Rika”. [test_exhibitions.py](test_exhibitions.py) includes checks that run without the disc.

The four lines in [scenery.py](scenery.py) use 15 original strips in DATA5 sector 4435. Their boundaries are fixed. The last two lines share a page. The game handles the timing and fades.

## Classroom, dialogue and signs

[school.py](school.py) keeps the eight name commands in the classroom list and replaces the quotation marks around them with silent markers. The names and nicknames come from your save. [runtime.py](runtime.py) uses the Latin lookup table in [lexicon.py](lexicon.py) to narrow full-width English letters at display time. Keep the original name data and the alternate typeface. Check a one-column reply list and the full classroom grid.

[signs.py](signs.py) edits twelve Riverside Park backdrops, Sports Day, the school festival and two science demonstrations. Match the angle and colour of the sign to each backdrop. The rainy versions put the sign eleven pixels farther left. [placards.py](placards.py) handles the speech contest and the five titles including “Granny and Me”. Both copies of the three-dimensional stage model have six faces to update. The tests in [test_signs.py](test_signs.py) run without a disc.

## Controller option for Play!

Use `--play` with both [story.py](story.py) and [check_story.py](check_story.py) for the Play! 0.70 version. The game tries to exit pressure mode after the dash and Play! continues to report controller type `0x79`. The repeated request blocks input. The option skips the call at PS2 address `0x1dd088` by replacing its four bytes with zero. The following instruction is unchanged. The same code runs after other minigames. Omit the option from both commands to keep the original controller routine.

## Editing startup and voice data

[memorycard.py](memorycard.py) covers the startup overlay, the setup overlay and a separate voice file table in the executable. It validates original hashes and the order of formatting arguments. Keep the control bytes for colour changes, the two physical slot numbers and the original storage requirements. The PS2 file browser puts the line break at byte 20, after the full-width title “Tokimemo 3”. The game converts numbered save titles to full width itself.

[options.py](options.py) labels the three EVS fields and leaves the hiragana keyboard intact. [menu.py](menu.py) keeps the lettering clear of the cursor on the file buttons. [extras.py](extras.py) includes the prompts for saving a renamed graduation record. The game still writes its own files. No test cards are included.

[scenery.py](scenery.py) redraws the entrance ceremony sign inside three 256 by 448 strips in DATA2 sector 70150. The two-line layout keeps the year visible beside the moving calendar. The sprites, palette and compression boundaries remain fixed. [test_memorycard.py](test_memorycard.py) has tests that can run without the game.

## Editing graduation and the credits

The game assembles the player's closing thoughts from the choices, names, grades and relationships in the save. [story/reflection.csv](story/reflection.csv) holds 449 parts of sentences and paragraphs in nine scripts. The first script is shared. The next eight each belong to a different girl. A space at the start or end of a phrase is significant. Keep the paragraph breaks marked with `|`. [reflection.py](reflection.py) moves the jumps along with the English text, fills in names before wrapping lines at 44 columns, and keeps each script within its original area.

One repair affects which text appears. All four of Emi’s career lists include 164. The original graduation scroll skips both phrases for that result. At offset `0x8815a` in DATA5 sector 148 the patch adds one case pointing to the unused block at `0x8820c`. It selects the two existing lines about teaching at her grandfather’s dojo. The case changes no career, odds, grades, relationship or save data. The checker compares the original and English paths, including the exact instructions added to the path for 164. The actress phrase at `0x87923` has no known selection in Mari’s original script. It has a separate text check.

[story/afterwords.csv](story/afterwords.csv) contains 143 captions for the credits. Preserve each `%s` in order. [afterwords.py](afterwords.py) inserts the names and wraps to six lines of 24 characters. [credits.py](credits.py) preserves the game's cast display rules. [graduation.py](graduation.py) covers the card prompts and the names given to new records. Each letter in a record name takes two bytes. The Rename screen allows twelve letters, including spaces.

## Editing the diaries and Extras

The nine files in [story/diary](story/diary) hold 1,620 entries and 311 different headings. To read a girl's first impression, open row 1 of her file. The same event can leave her with different impressions. For example, the next few rows show other ways that date can go. Each entry is keyed to its original page ID and the digest of its original script bytes. Keep the seven skipped IDs and the 1,627 references to titles. Headings use their original offsets as keys. Edit these files for the patch. The 50-page sample below is an earlier draft.

[monologues.py](monologues.py) rebuilds the eight page lists within DATA5 sector 700. The game still selects the page, the season and the form of address. The builder checks the order of name commands, music notes and icons. In English, a repeated name sometimes becomes a pronoun. With `{name:hide}he` the game still looks up the name and prints only “he”. The same applies to mail handles. Keep `{dance}` in the six entries that use the special lettering for the dance game or the film parody.

The page reader converts English letters to narrow type after the game has filled in names. Keep the 44-column limit, counting a full-width Japanese character as two columns. The longest old email handles include two brackets and can need 20 columns. The reader splits its 4,096-byte buffer in half for the intermediate and displayed text. Each entry must fit in both halves, return to the same exit and scroll within 26 lines. The lettering on Emi’s cover shares a texture with the seasonal background. Preserve its top right quarter.

[extras.py](extras.py) changes the normal, selected and pressed states on five sheets. The Free Talk labels follow the voice credits on the disc. For readings of the names see the [cast list](https://www.mobygames.com/game/45814/tokimeki-memorial-3-yakusoku-no-ano-basho-de/credits/ps2/). Only the title pointers move in the list of 112 tracks. Keep each sound ID and unlock condition with its original entry. The 12 cards in [bios.py](bios.py) use a different table from System → Profiles. They preserve the game’s line count and type size on each row.

## Editing the computer and school menus

[gameweb.py](gameweb.py) covers 31 bookmark labels, 35 headers and the 104 links in 12 issues of Moegino Watcher. Three links share an article, giving 101 different two-line stories. Keep the original link rectangles, order and unlock conditions. Articles use line feeds. The regular dialogue window expects carriage returns.

[webart.py](webart.py) reads the 130 active pages from DATA4. The bookmark background and the shoe shop already use English. For the other 128 pages, [watcher.py](watcher.py), [homepages.py](homepages.py), [webclubs.py](webclubs.py) and [webzines.py](webzines.py) draw on the player's own copy. Only the first 576 columns of each 640-pixel row are visible. Preserve the palette and unused columns. The builder tries to keep each of the five strips in its original space. If necessary it borrows space between strips in the same page and updates their offsets.

[hobbies.py](hobbies.py) contains 13 categories, 145 commands and 158 notebook messages. Keep the command order even where it differs from the order of related items in [inventory.py](inventory.py). In Books, the four writing options are poetry, a fairy tale, a mystery and a romance. The two prize displays in [activities.py](activities.py) draw from the same inventory. The four tutorials use three different text layouts.

[profiles.py](profiles.py) preserves the game's checks for which facts you know. Each of the ten profiles has three possible notes. [options.py](options.py) changes captions both in the settings program and on separate graphics sheets. The exam results and makeup notice are in [school.py](school.py). [stars.py](stars.py) contains the 17 horoscope readings. The fortune teller reveals two bytes at a time.

## Editing the new chapters

Each row in [phone.csv](story/chapters/phone.csv), [birthday.csv](story/chapters/birthday.csv), [parks.csv](story/chapters/parks.csv) and [tea.csv](story/chapters/tea.csv) lists one or more sector/offset pairs, the kind of text, the speaker, the byte budget, the original byte hash and the English. The first three files cover 8,310 text, choice and notice locations plus 3,550 speaker marks. The 57 café scripts now cover 34,720 locations plus 19,774 speaker marks. Many scripts repeat the same conversation, and several parts can join into a single line. The speaker column helps with editing. The game decides who is speaking.

Nine more files in [story/chapters](story/chapters) cover 34,624 positions and 11,974 speaker marks. These include 1,525 centered titles. For a title, keep the wording within 22 letters and the original byte count. For a Christmas exchange notice, the game supplies an item name between two pieces of text. [school.py](school.py) handles the New Year's card overlay. It has 35 text pieces plus 30 speaker marks spread over three years.

The 12 new files in preview 9 cover 16,626 text positions and 7,235 speaker marks. Each of the eight girls has her own file. [endings.csv](story/chapters/endings.csv) contains the final choices and both responses, with spoilers. [companions.csv](story/chapters/companions.csv) includes double dates, [gifts.csv](story/chapters/gifts.csv) covers birthdays and [homewalk.csv](story/chapters/homewalk.csv) includes group walks. Keep `{family} {given}` together in introductions. The game supplies both parts.

The 30 date files listed in `DATE_TABLES` in [chapters.py](chapters.py) cover 80,890 text and choice locations plus 33,231 speaker marks. They include the 3,900 text locations and 1,593 speaker marks in [parks.csv](story/chapters/parks.csv). The other 29 files add 76,990 text locations and 31,638 speaker marks. The counts include repeated text. The earlier Chitose introduction in [chitose.csv](story/chitose.csv) is separate.

For a location with several seasons, such as [Marine Bridge](story/chapters/bridge.csv), the game chooses between conversations in the same script. [raincheck.csv](story/chapters/raincheck.csv) covers 16 changes of plan. [specialdate.csv](story/chapters/specialdate.csv) covers eight individual events. The festival dates are split across [fair.csv](story/chapters/fair.csv), [fireworks.csv](story/chapters/fireworks.csv) and [mikoshi.csv](story/chapters/mikoshi.csv).

The game temporarily switches typefaces for some English phrases. Use the `spoken` kind for those runs and `lesson` for a whole English answer in Chitose’s quiz. Both use full-width Latin letters. Keep the original commands on either side. In Play!, using the usual compressed lettering there left only the punctuation visible. For a suggested email name, use `alias`, with up to eight characters inside the brackets.

Keep every `@` in a `choice` row. It stands for a command in that option, usually a name that changes with the relationship. The command bytes come from the original disc. [chapters.py](chapters.py) checks their order, makes room for the longest supported form and keeps the following option numbers and branch table in place. A choice must fit 24 visible cells including names. In four arcade choices, two `@` marks surround the title printed in the alternate font.

The 639 `direct` replies use English second-person wording when the original addresses a girl by name. For “Even better with you!” the name command is still evaluated, then the pair `CE 1F` tells the menu routine to skip printing the name. Use this form only for one fixed girl-name command in an answer. Keep the English to 24 visible characters and leave out the `@` mark. Names that refer to somebody else stay visible. Rika’s hand-warmer choice at sector 874, offset 12573, lacks a closing bracket on the original disc. The exception checks its exact source hash.

[lexicon.py](lexicon.py) encodes pairs of English letters, individual letters and phrases from [phrases.csv](story/phrases.csv). The PS2 routines in [runtime.py](runtime.py) unpack these into narrow dialogue or full-width menu text. The executable gains a load segment at `0x1d5000` in space above the game overlays and below its main program. The patch verifies the blank source area before writing. Treat the executable and scripts as a matched set. Cold-boot the new ISO instead of loading a state made with an older phrase table.

The café uses six categories and 154 distinct topic labels. [topics.py](topics.py) checks the original strings and the table of 320 references before changing the labels. Category names use narrow letters. Topics use two-byte tokens, with the game adding brackets. The name picker builds a new list each time. Its comparison excludes the current form of address. The selection grid uses narrow letters and a moving highlight so long names stay readable across columns.

The event translations stay in their original slots. When standard ATP compression would exceed a block, [atp.py](atp.py) uses a second format with an adaptive range coder. The four-byte marker `01 00 00 7E` follows the ATP header. It starts with the standard end marker, which cannot begin an ordinary nonempty stream. The added routine at `0x1d7000` uses a 2,064-byte stack frame. It passes ordinary streams back to the original decoder. Preview 13 uses the extension for 116 blocks, including 55 of the 57 café blocks. A fallback can blank a diagnostic question only if an unconditional jump skips it and its terminator. No café block needed that fallback.

## Working on walk-home scenes

[walks.csv](story/walks.csv) contains 1,364 translation entries for 6,524 locations. That includes 338 menu labels or suffixes and 192 copies of the phone number confirmation. One line of dialogue can span several entries, and a single entry can appear in multiple scripts. In [story.py](story.py), each group of three sectors in `WALKS` belongs to one girl, in speaker order from Yukiko through Hotaru.

Keep the source hashes, leading spaces and line breaks around name commands. For example, the two sides of “Is that …?” flank a name chosen by the game. Inline names now follow the relationship flags in the save when the following text is marked as English. The game can omit the player's spoken name when EVS is off. The punctuation table at `0x4267e0` now recognizes a packed comma, period or speaker colon after the omitted name.

The two named options keep the opening bracket and the name command. The English suffix includes its matching closing bracket when encoded. The centered phone confirmation uses full-width lettering like the choice menus. Ordinary dialogue uses the narrow font. All 24 scripts must fit their original compressed blocks with no new jumps.

## Working on club scenes

[clubs.csv](story/clubs.csv) contains 141 English entries for 337 places in 20 compressed scripts. Sectors 1113 through 1122 cover joining. Sectors 1123 through 1132 cover leaving. Each location is a DATA3 sector followed by a slash and the byte offset in the decoded script. The SHA-256 is for that exact Japanese byte string, including any carriage returns. Repeated locations share a translation only where the source matches. Keep leading and trailing spaces, commas and line breaks around the player's name. Names, voices, choices and event conditions stay in place.

[school.py](school.py) handles another 70 text fragments and 12 choices in the executable. The game draws its own player name before the colon and supplies names, places and numbers within sentences. These scripts include health, vacations, club membership, items, meeting points and walking home. All 82 replacements fit in place.

## Working on the menus

[menu.py](menu.py) draws English lettering directly into 17 compressed and three uncompressed graphics pages. The builder reads the underlying artwork from the verified original. It keeps the palettes, strip counts, control flags, alignment bytes and file locations intact. Compressed pages use the same codec as the story, without the eight-byte header. A 128 by 128 page takes 8,192 bytes before compression. Each byte holds two pixels, left pixel first in the low four bits.

The menu tables cover 57 command hints and calendar strings, 52 item labels and descriptions, 59 two-byte profile cells and 86 other strings including file operations and formatted save summaries. The game advances two bytes per character in the birthday readout. Use full-width characters for those cells. The running date uses number and weekday graphics. Three literal instructions change its separators. The tests exercise both the single-digit and double-digit cases.

The club board has ten small posters with three frames each. The second and third frames reuse the left side of the first. The selected poster is a separate 42,240-byte image in DATA4. [posters.py](posters.py) captions nine of these at build time. Soccer was already in English. Aikido and baseball retain the original calligraphy. The inventory list accepts ASCII, but the description box also scans the item name as dialogue. Keep the inventory strings in two-byte characters.

[minigames.py](minigames.py) and [lettering.py](lettering.py) handle 22 sheets in DATA1. Five instruction cards cover the 100 m dash, three-legged race, air hockey, tug-of-war and golf. Four more tiles form a second dash card. The remaining sheets contain labels, signs and prompts. Use the original palettes and check the controller diagrams and the edges between tiles.

[newyear.py](newyear.py) and [cardtype.py](cardtype.py) replace the main lettering on 25 New Year’s cards. Five already had English greetings. The checks cover the original and final images, palettes and compression. Small seals and fine decorative text can remain in Japanese.

## Reading the draft

Start with [Marine Bridge](Marine-Bridge.md) for eight versions of a date, or read [all 50 diary entries](Diary.md). The diary contains alternate outcomes. The endings file contains spoilers.

The 13 files in `english/` contain 1,065 draft translations. They cover 890 text fragments from the game executable and 175 from DATA5.BIN. The [public sample](https://github.com/fubenlewis-hub/ps2-translator/tree/a6f90b8e720682f4c4d13962b81be32b5dfe5312/demo) also contains name readings, duplicates, text cut apart by the game and binary noise. Its row count cannot tell us what fraction of the game is translated. These drafts do not include the main compressed event scripts or graphics.

## Draft format

Each entry has a game filename and decimal byte offset, a SHA-256 digest of the original UTF-8 text from the sample, and an English draft. A diary page can span several entries. All 88 leading `{name}` markers correspond to the five bytes `08 1B 21 3C 00` immediately before that fragment on this disc. The game chooses which name to print. In Play! we saw different entries use Ito, Ito-kun, Ito-san and Ken-kun. Three pages have additional openings outside the public sample. The reading copy restores those from `OPENINGS` in review.py, keyed by the first sampled offset. The bilingual sheet covers the sampled fragments only. The reading copies use Haru. The sample infers the author from nearby lines. The playable version uses the eight separate indexes on the disc. Some short menu labels are abbreviated. The tongue twisters favor saying them quickly in English over literal wording.

The files preserve the sampled number of lines and the order of format tokens like `%s` and `%c`. The checker compares ASCII bytes against the Japanese text encoded in CP932, excluding the name marker. This does not establish pixel width, font support, the placement of game commands, or even that the sample captured the boundaries of each string. Text split across rows needs checking as a whole, especially in the diary and on memory card screens. Do not write these CSVs directly into a disc image.

## Checking a draft

Run from the tm3 directory with Python 3. The first command fetches the pinned public sample, verifies its digest and writes a bilingual review file. Use `--source path/to/sample.csv` for a local copy. Output files must be new.

```sh
python3 review.py --sheet review.csv
python3 review.py --diary reading.md --bridge bridge.md
python3 -B test_review.py
```

To check Japanese source bytes on a game copy, pass `--game` with either the directory containing SLPM_650.80 and DATA5.BIN or an uncompressed ISO. ISO reading uses the optional pycdlib package, tested with 1.14.0. The checker reads the original and reports differences. It makes no edits. The sample extractor can trim spaces, merge line breaks and omit duplicate strings, so investigate mismatches before moving any offsets.

On the Japanese disc, all 1,065 samples matched at their original offsets. The checker also verifies the 88 commands and three extra openings. An offset match alone does not show that a string is safe to replace.

## Working on the story

Keep ISO images, game data, Japanese exports and emulator states outside the repository. Run these commands from tm3. The last command requires Unicorn 2.1.4. The first command includes the review tests and uses pycdlib when installed.

```sh
python3 -B -m unittest
python3 -B story.py "/path/to/original.iso" --extract "/private/path/candidates.csv"
python3 -B check_story.py --play "/path/to/original.iso" "/path/to/TM3-English-v19.iso"
```

The executable's three directory ranges contain 1,295 distinct DATA3 locations, including 1,269 ATP streams. The candidate export includes repeated lines and internal questions used by the game. The filter requires a kana character and at least four bytes, so it misses some short lines, names, punctuation and kanji-only strings. Use the sector and decoded offset to check the surrounding instructions. The number of matches cannot measure translation progress.

The disc scan found 214,722 candidate text fragments and 53,445 distinct source hashes. Preview 10 changes 164,181 matching locations, covering 51,226 distinct hashes. Of those, 50,865 have every occurrence covered. The menu work and embedded scripts fall outside that scan. These counts cannot establish a whole-game percentage.

The final directory range contains 919 distinct compressed scripts with the 0x2000 flag, including 239 with the date introduction. Preview 10 edits all 919. The 239 dedicated dates have the clothing check near the start. The other 680 include café visits and character events that also involve dates. Script lengths vary greatly, and scripts can contain repeated material, diagnostic labels and unused paths.

Script records use little-endian directory fields. The stream itself uses low-bit-first flags and big-endian long copies. See the disc's decompressor at PS2 address `0x1e93d0` and text scanner at `0x256618`. A low byte can start an instruction. The patcher preserves carriage returns as line breaks and recalculates the final 32-bit sum in each block. Each opening script uses 15 pairs of jumps to the free space in the same script allocation and back. No disc files move.

The script scanner expects a pair of bytes with the high bit set on the first byte. The patch uses first bytes `A0` through `CD` for pairs of English letters, `CE` for isolated letters or padding and `CF` through `DE` for phrases. The 58 codes from `DF 01` through `DF 3A` are reserved for the start of a reply after an optional name. The patched printer decodes them into the game's built-in narrow font. Setup prompts use full-width CP932 lettering. Ordinary single-column choices now display Latin letters in the narrow font. Keep dialogue to three lines of at most 36 English characters each. Check split lines and speaker labels together on screen.

The opening appears at sectors 1506 and 13304. Its two player name commands are `09 1B 21 39 00` and `09 1B 21 3A 00`. The preview puts a space between them in all six introductions per script. In the CSV, a leading colon separates the player's words from the name the game prints. Parentheses mark thoughts. Keep intentional spaces on either side of name commands.

For voiced characters, the builder marks the quote after the original speaker command in the opening, date, club and walk-home sections. The game still determines whether the name is known. Known speakers use English given names on marked lines. Unmarked lines can still use Japanese names. Keep the translation contiguous through each section when extending it, since the builder marks speaker commands through the last translated entry.

The shared Chitose introduction occurs in 31 date scripts. The text starts 65 bytes later in sector 44. The builder compares every affected Japanese fragment with the sector 0 version. The two menus have two and three choices. Each label stays in its original slot. The shared section adds 65 text locations and two menus per script to the locations in the date tables.
