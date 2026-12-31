# cartlife_src
Source code to CartLife, by Richard Hofmeier.

About: https://en.wikipedia.org/wiki/Cart_Life

Cart Life is a simulation video game developed by Richard Hofmeier using Adventure Game Studio for Microsoft Windows released in May 2011. The game was added to Steam in March 2013 but later removed when Hofmeier released the full source code for free. The game is designed on a pixel-grid in grayscale, with minimal detail, to better allow the player to deduct the mood of each of the three vendor characters.

In Cart Life the player controls one of three street vendors, and attempts to run their shop whilst looking after their health, interests, and families.

The game was received well by critics, with particular praise for the relatable characters, though some critics criticised technical issues. In 2013 Cart Life won the Independent Games Festival Seumas McNally Grand Prize, Nuovo Award, and Excellence in Narrative award.

You will need [Adventure Game Studio](http://www.adventuregamestudio.co.uk/) to edit, compile, and run this.

## Binaries / Game Downloads

I put some binaries, as well as a clone of this repository, up on SourceForge:
https://sourceforge.net/projects/cartlife/

## Building

This was originally written in AGS 3.2.1; It compiles and runs now in AGS 3.4.0, which has some improvements over 3.2.1.  

You will need to decompress the multi-part .rar file `acpsprset_DECOMPRESSME.*.rar` to get teh acpsprset, which is the sprites file.

### macOS

`build-macos.sh` builds a native `Cart Life.app` from this source, without the (Windows-only) AGS editor:

```
xcode-select --install     # if you don't have the command line tools
brew install cmake unar
./build-macos.sh
open "build-macos/Cart Life.app"
```

The first run downloads and compiles the AGS engine and tools, which needs an internet connection. Later runs reuse them, so only the game is rebuilt. Use `./build-macos.sh --clean` to start over.

- The app is built for the Mac's own architecture and needs macOS 11 or later. It doesn't depend on Homebrew.
- It is only signed locally ("ad hoc"). On another Mac, Gatekeeper will block it unless you sign and notarize it with an Apple Developer ID.
- It starts in a window. Press Alt+Enter (Option+Return) for full screen.
- Everything goes in `build-macos/`. The build works on a copy of the project and doesn't modify `cartlife/`. Two files adapt the project to current AGS:
    - `macos/upgrade_agf.py` updates the AGS 3.4.0 `Game.agf` the way a newer editor would when opening it.
    - `macos/ags-object-imports.patch` fixes a bug in the AGS command-line tools.
- The script expects the 3.4.0 project format. If you save the project in a newer AGS editor, `upgrade_agf.py` will stop with an error and needs updating.

## Bug fixes

This version fixes bugs that players reported on Steam, in the GameFAQs guide and on GitHub, plus others found while tracing them. Story content isn't changed.

- **Cash register:** clicking the key quickly no longer completes the sale before you give change. Change no longer vanishes or gets miscounted when you remove bills or coins, or when a customer runs out of patience.
- **Sales:** cream cheese, toasted, peanut butter and jelly, and lox bagels charge their full price and use up their ingredients. Vinny's special bagels sell for 50 cents more than a plain bagel instead of $0 (the original never set a price for them, so the premium is this port's choice). Cappuccinos and mochas use up milk (and cocoa), and drinks leave the menu when an ingredient runs out. Hot dogs use up buns.
- **Crashes:** a customer ordering from a menu with four or more items no longer crashes the game.
- **Saving:** manual saves get their own slots and can't overwrite or delete an autosave. Each character's progress record survives quitting to the title screen.
- **Softlocks:** Melanie can no longer lose the coffee stand purchase by closing the finish picker or get it without paying; baking an unrecognised dough gives "crud" instead of a black screen; "View Ending" no longer fades to black when there is no ending scene; two customers no longer walk away mid-sale.
- **Money and time:** hot dogs that need cold storage are refused before you pay, a second order at Dompactor Raxby isn't charged twice, several prices and expense entries match what is charged, and going back to sleep or riding the bus across noon or midnight keeps the clock right.
- **Shops:** closed shops stay locked between midnight and 1 AM, and door hours match closing times at the courthouse, the machine shop and the train depot.
- **Story and characters:** people no longer vanish from other rooms, Melanie's phone alarms ring every school day, and several missing or doubled replies are repaired.
- **Text:** lower lines of long customer dialogue are no longer clipped, and several misspelled names are corrected.

Most of these fixes were adapted from two forks, [DeathScytheCoding/cartlife_fix](https://github.com/DeathScytheCoding/cartlife_fix) and [thinkdude/cartlife_src](https://github.com/thinkdude/cartlife_src). Their notes describe each bug in detail.

## Contributing

There are quite a few bugs people have discovered in CartLife; you are invited to document these in detail, and/or do anything towards solving them.  Open an "issue" here on GitHub.  There are some things referenced in forums on Steam, etc., which may be a useful place to start: https://github.com/gondur/cartlife_src/issues/2

The code is quite messy and needs lots of refactoring, and even just formatting to be readable; as RH notes in the code:
```
// It's clear that, at the time of making this game and writing all of this mind-cancer-inducing code, I was
// new to scripting and was only guessing at how to make things work. What takes cart life hundreds of thousands
// of lines of scripting could be done in a few dozen by a more astute author. But, despite the immeasurable shame
// I feel when I glance back over this shit, I remember that I only learned what I know through looking at the
// attempts made by other authors. If they hadn't granted me the chance to peek under the hoods of their creations,
// I could never have even started to forge my own. It's my dearest hope that any of this is of use to someone.
// BEST OF LUCK, PIONEER!
// -Richard
```

I am following something akin to the PSR-2 standard (as close as practicable in this language) as a style guide and standard to follow when going through this code. http://www.php-fig.org/psr/psr-2/  

Please add a Signed-off-by line, in the following format, to the end of each of your commit log messages to certify that you adhere to the requirements of the [Developer Certificate of Origin](https://julien.ponge.org/blog/developer-certificate-of-origin-versus-contributor-license-agreements/) below:
```
Signed-off-by: Vinny Bagelman <vinny.bagelman@example.com>
```
You must use your real name and email address in the Signed-off-by line. If you have correctly set your Git [user.name and user.email variables](https://git-scm.com/docs/git-config#Documentation/git-config.txt-username), you can then use the Git [commit command's -s option](https://git-scm.com/docs/git-commit#Documentation/git-commit.txt--s) to automatically add the Signed-off-by line.

## Developer Certificate of Origin:

Developer Certificate of Origin
Version 1.1

Copyright (C) 2004, 2006 The Linux Foundation and its contributors.
1 Letterman Drive
Suite D4700
San Francisco, CA, 94129

Everyone is permitted to copy and distribute verbatim copies of this
license document, but changing it is not allowed.


Developer's Certificate of Origin 1.1

By making a contribution to this project, I certify that:

(a) The contribution was created in whole or in part by me and I
    have the right to submit it under the open source license
    indicated in the file; or

(b) The contribution is based upon previous work that, to the best
    of my knowledge, is covered under an appropriate open source
    license and I have the right under that license to submit that
    work with modifications, whether created in whole or in part
    by me, under the same open source license (unless I am
    permitted to submit under a different license), as indicated
    in the file; or

(c) The contribution was provided directly to me by some other
    person who certified (a), (b) or (c) and I have not modified
    it.

(d) I understand and agree that this project and the contribution
    are public and that a record of the contribution (including all
    personal information I submit with it, including my sign-off) is
    maintained indefinitely and may be redistributed consistent with
    this project or the open source license(s) involved.

## License:

CART LIFE'S FREE LICENSE: Copyright (c) 2014 • Richard Hofmeier Permission is hereby and enthusiastically granted, free of charge, to anyone obtaining a copy of this software and associated documentation files (the "Software"), to deal in the software without restriction, including without limitation the rights to use, copy, modify, pervert, corrupt, manipulate, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.

This doesn't include most of the music, of course, since it was composed and performed by people who aren't me. Please contact them for permission: MAT64: http://www.cervellomeccanico.com/ POCKETMASTER: http://www.pocketmaster.ch/ STU: http://stu.atari.org/ LO-BAT: http://www.lo-bat.be/

ALSO: This game uses the font "HOOGE" by Nicholay Dubina and Craig Kroeger, which I can't give you permission to use, probably. Best to ask Craig, instead. http://miniml.com/fonts/


## Changelog

- #####  "Open Sores" 0.1 - 2017-06-30
    - Now compiles successfully on AGS 3.4
    - Started reformatting / cleaning up code.
