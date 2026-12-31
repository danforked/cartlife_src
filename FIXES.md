# Fixes and changes in this version

This file lists what was changed from the 2017 "Open Sores" source (commit `b82878b`) to get a playable macOS build with the known bugs fixed. Story content was not changed.

- **Committed:** the macOS build, the first round of bug fixes and the dark-house fix (`c4a4c4d`, `85b8173`, `896b66b`).
- **Not yet committed:** everything under "Code review fixes" and "Balance decisions", plus this file.

## How much of this is tested

Nobody has played the game through by hand. Testing was done with scripted runs that drive the game from a hook and read back its state.

- **Tested by scripted run:** the 36 rooms tested all load; all three characters start a new game; save and restore; the cash register and sale fixes listed as tested below; the dark-house fix; the save-slot, progress-record, stock-floor, penny-tray, price-label and "View Ending" fixes.
- **Compile-checked only:** everything else. Each section says which.
- **Known gaps:** a full playthrough to any ending, real keyboard input over a long session, full screen, and audio through speakers.

## macOS build

`./build-macos.sh` produces `build-macos/Cart Life.app` without the Windows-only AGS editor.

- Downloads AGS at a pinned 3.6.4-dev commit and builds the engine and command-line tools for the Mac's own architecture.
- Unpacks the sprite archive, upgrades a staged copy of the project and compiles the game there. `cartlife/` is not modified by the build.
- Bundles the libraries into the app and signs it ad hoc, so it runs without Homebrew on the Mac that built it.
- `macos/upgrade_agf.py` converts the AGS 3.4.0 `Game.agf` the way a newer editor would, including font line spacing, which fixes clipped lower lines in long dialogue.
- `macos/ags-object-imports.patch` fixes a bug in the AGS command-line tools that crashed the game at startup.
- A stray `"); blab1();` in `CustomFunctions.asc` that stopped the game compiling was removed.

## Fixes needed because of the newer engine

These problems came from running 2017 scripts on current AGS.

- **Melanie's house going dark on the stairs.** The engine now reports leaving a floor after the climb finishes, which put the black cover back over the floor she had reached. The covers now follow where she is. Tested.
- **Memory running out in long sessions.** The game rebuilt about 180 hidden labels, rescanned the topic list and re-synced the menu on every frame, and this engine never reuses those freed string slots. Labels are now only formatted while visible, the topic scan runs only after a topic is added, and the menu sync runs on change plus once a second. Not tested over a long session.
- **"Too many active buttons".** The button animation cleanup only handled the first GUI.
- **Title screen keys.** Character select uses key events, so a quick tap is no longer missed.
- **Item cursor pictures.** The ticket's cursor picture is set explicitly, because the engine no longer copies it from the item.
- **Sale amounts.** Sale messages print whole cents through a helper, because the engine can reject float arguments in formatted text.

## Bug fixes from player reports

Sources were Steam discussion threads, the GameFAQs guide and [GitHub issue #2](https://github.com/gondur/cartlife_src/issues/2). Most fixes were adapted from two forks, [DeathScytheCoding/cartlife_fix](https://github.com/DeathScytheCoding/cartlife_fix) and [thinkdude/cartlife_src](https://github.com/thinkdude/cartlife_src).

### Cash register (tested against the original)
- Clicking the register key quickly no longer completes the sale before you give change.
- Change no longer vanishes or gets miscounted when you take bills or coins back out, or when a customer runs out of patience.
- Cash and change always fit on the counter, and amounts are kept in whole cents.
- A free order finishes without opening the drawer.

### Sales (tested against the original unless noted)
- Cream cheese, toasted, peanut butter and jelly, and lox bagels show and charge the full price, and use up their toppings.
- Vinny's second special bagel no longer reads the first one's price, and each special batch leaves the menu when it runs out.
- Hot dogs use one bun each, toppings are charged only when the customer accepts them, and the last bun is handled cleanly.
- A customer ordering from a menu with four or more items no longer crashes the game.
- The price menu pages, so a full menu fits. Not tested in play.
- A topping priced at one cent is no longer treated as free, and a price of exactly $0.05 no longer leaves the speech box open. Not tested in play.

### Customers and bystanders
- The customer queue has a fixed size with duplicate and stale entries removed.
- People in other rooms are no longer moved away, frozen in place or rescaled when the game picks who appears. Tested for bystanders staying put.
- Meadow no longer turns up at Franklin through the wrong spawn table.
- A customer who arrives before the stand opens no longer stops there without queuing.

### Saving (tested)
- Manual saves get their own slots, starting at 4, and no longer overwrite each other or an autosave.

### Story and schedules (compile-checked, not tested in play)
- Melanie's phone alarms ring every school day, not only the first.
- Laura only goes to the door on school mornings, and Seth's weekend pickup follows the clock.
- Andrus's 5 a.m. newspapers arrive even if a bus ride or "back to sleep" skips the exact minute.
- Andrus's bank withdrawal, and conversations with George, Faith, Basinski, Bramford and Toney, have missing or doubled replies repaired.
- The stand marker on the city map shows where the stand is.
- Several misspelled names are corrected.

## Code review fixes

Found by reading all of the game scripts (about 51,000 lines) after the fixes above. Compile-checked only unless marked tested.

### Saving and progress
- A manual save can't reuse an autosave slot even if you pick the autosave's name, and the Delete buttons refuse autosaves. Tested.
- Each character's progress record is re-read after a restore, so it survives quitting to the title screen. Tested.

### Softlocks
- Melanie can no longer lose the coffee stand purchase by closing the finish picker, or get the stand without paying.
- Baking an unrecognised dough gives "crud" instead of leaving the screen black.
- "View Ending" shows a message for Melanie and Vinny instead of fading to black with no scene. Tested.
- Marcus and Sebastian no longer walk away in the middle of a sale when you run out of papers.
- A wrong crossword answer for Glenda no longer falls through into the next branch.

### Money and stock
- A hot dog that needs cold storage is refused before you pay.
- A second order at Dompactor Raxby no longer re-charges the first.
- The Florin permit checks for the $125 it charges, and buying back the lighter charges $40.
- Botching a bagel can't take cream cheese, peanut butter, jelly, lox or capers below zero. Cream cheese tested.
- The "add mix" button refuses when the ingredient is out of stock.
- Mocha needs milk to be on the menu, and chai latte stock follows the smaller of chai and milk.
- Seany's free coffee no longer comes out of your own stock.
- Logan's hot dog sale checks for the $2.00 it costs.
- Expense entries match what was charged for Vinny's rent, Le Coeur and the hot dog with everything.
- The School to Tosheroon Park taxi fare matches the trip in the other direction.

### Display
- A free chai latte puts "FREE" on its own label, not the latte's. Tested.
- Vinny's starter coffee panel shows remaining and sold counts as numbers, not dollars. Tested.
- The fourth penny variant shows a penny in the tray, not a dime. Tested.
- The end-of-day summary counts upgrades from the right total and compares the right products.
- The "out of cups" line names the customer.
- The stereo's previous-track button plays the right songs.

### Time and doors
- "Back to sleep" and the bus handle noon and midnight correctly. The 11:30 PM to midnight roll is tested; the day advance after it is not.
- Closed shops stay locked between midnight and 1 AM.
- The courthouse door locks at 3 PM, the machine shop closes at 6 PM and the train depot at 11 PM.
- Laura's pickup at the school only triggers from 4 PM.

### Dialogue and wrong-variable fixes
- Faith's topic answers in its later states, Seany's "Trade" topic answers for everyone, and the monk joke uses its own counter.
- The pawn shop tracks the chain wallet and the permit separately.
- Logan's tips use his own tip counter.
- Rebecca's approval check and Melanie's second bad-dream check use the intended values.

## Balance decisions

Two fixes change how the game plays, not only what it shows. Both behaviours were in the original source.

- **Special bagels cost 50 cents more than a plain bagel.** The original never set a price for them, so they sold for $0. The 50 cents is this version's choice: the original already lets most customers pay up to $1.00 over their plain-bagel limit for one. George and Clarence get no such allowance.
- **Cappuccinos use milk, and mochas use milk and cocoa.** The original counted milk in their cost and stock, and required it at the barista step, but never subtracted it on a sale.

## Known problems left alone

- **"Move to Notgeld Mall":** Alice offers it but always declines, so that permit is useless for Andrus.
- **George at the motel:** with under $119 the dialogue box stays up.
- **Officer Johns:** shows Thales's portrait, and both officers set Troy's "met" flag.
- **The Three:** an order with nothing in stock has no fallback.
- **Andrus's exhaustion:** the final stage has no animation.
- **Melanie's missed hearing:** the game doesn't end if she misses it. One fork ends it; that is a story decision.
- **Blueberry and jalapeño-cheddar bagels:** listed in Vinny's recipe book, but the ingredients don't exist.
- **Vinny's ending and Logan's story:** unfinished in the original and not added here.
- **Room 11:** crashes with AGS's software renderer, in the original scripts too. The app uses OpenGL, which works.
- **The bed:** does nothing, with no message, when Melanie isn't tired enough to sleep.
- **Old saves:** saves from the Windows release or earlier builds are not supported.
