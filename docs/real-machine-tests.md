[← Back to the README](../README.md)

# Real-machine tests

Loaded through an LM386 stage (the [line-out circuit](line-out.md), or a ready-made module at gain 20) with the volume at about the middle, board on PC USB power.

## ZX Spectrum

| Game | Machine | File | Result |
| --- | --- | --- | --- |
| Manic Miner | ZX Spectrum 48K | TAP | Loads (several runs) |
| Daley Thompson's Decathlon | ZX Spectrum 48K | TAP, Day 1 + Day 2 on one tape | Loads (several runs) |
| D.N.A. Warrior | ZX Spectrum 128K | TZX, 35 s gap shortened to 5 s | Loads |
| Auf Wiedersehen Monty | ZX Spectrum 128K | TZX, blocks back to back | Loads |
| Marauder | ZX Spectrum 128K | TZX, countdown loader | Loads |
| Marauder | ZX Spectrum 128K | TAP | Hangs after loading, but TouchDuino sent every byte correctly: a modified TAP; the TZX works |

## MSX

A Just for Fun MSX1 kit. Load with `RUN"CAS:"`.

| Game | File | Result |
| --- | --- | --- |
| Chase H.Q. | CAS, custom loader, multi-load | Loads at 1200 and 2400 baud. REM pauses and resumes at the exact byte on every relay change |
| Sorcery | CAS, BASIC loader + 3 files | Loads at 2400 baud. At 3600 and 3850: "Device I/O error" (too fast for this MSX) |
| Choplift | CAS | Plays to the end, then the MSX reboots: the loader reprograms the memory slots for one particular MSX model (a cartridge conversion), not a tape fault |

## BBC Micro

A Model B with a PiTube 6502 co-processor. Load with `CHAIN""`.

| Game | File | Result |
| --- | --- | --- |
| Chuckie Egg | UEF, as downloaded (gzip-compressed) | Loads. REM pauses while the loader runs and between blocks, resuming at the exact byte |

## ZX81

A cherry-key self-build. Load with `LOAD ""`.

| Game | File | Result |
| --- | --- | --- |
| 3D Monster Maze | P | Loads (about 2 min 20 s) |

ZX81 files are recognised by a `ZX81` (or `ZX80`) folder name or by the `.p`, `.81`, `.p81` and `.o` extensions, and get a ZX81 badge.

## Oric Atmos

A self-build. Load with `CLOAD""`.

| Game | File | Result |
| --- | --- | --- |
| Manic Miner | TAP (Oric) | Loads, with Auto REM starting the tape when `CLOAD""` switches the motor on (the game then asks for its original unlock code) |

Oric files go in a folder named `Oric` (or `Atmos`) for the Oric badge. Oric `.tap` files are told apart from Spectrum ones by their header.

## Amstrad CPC 464

A self-build with an external tape input. Load with `RUN""`.

| Game | File | Result |
| --- | --- | --- |
| Amstrad Diagnostics | CDT, 7 blocks | Loads and runs |
| Auf Wiedersehen Monty | CDT, custom loader, one 64 KB block at a faster speed | Loads. REM pauses and resumes between blocks |

## Commodore 64

Through the [datasette-port adapter](c64-adapter.md). Load with `LOAD`.

| Game | File | Result |
| --- | --- | --- |
| Ghostbusters | C64 TAP, Activision turbo loader | Loads (speech, music and the bouncing-ball song). REM follows the C64's motor, including its waits after `FOUND` |
| Green Beret | C64 TAP, loading picture and music while it loads | Loads. The C64 stops the motor at 99%, when its loader has everything |
| Daley Thompson's Decathlon | C64 TAP | Loads: `LOAD`, then `RUN` at `READY.` |
| OutRun | C64 TAP, multi-load | Loads: `LOAD`, then `RUN`. REM follows each stage of the loader |
| Arkanoid | C64 TAP, Imagine loader with loading screen and music | Loads. At the end the loading screen stays up with no prompt: press a key, the C64 turns the motor back on for the last bytes and the game starts |
| Cybernoid II | C64 TAP, fast loader with loading screen and music | Loads straight into the title screen and music |
| Bruce Lee | C64 TAP (1998 dump) | `?LOAD ERROR` on the first program. TouchDuino sent every pulse correctly; the file has no repeat copy of that program |
| Delta | C64 TAP (1998 dump) | Loading picture and Rob Hubbard music, then freezes at the end of the file. Every pulse sent correctly; the file may be cut short (try it in an emulator) |

A self-check compares every pulse TouchDuino sends with the `.tap` file and logs the result (`c64check ... -> OK`), so a failed load can be pinned on the file, the lead or TouchDuino.

## Machine notes

- **MSX:** start at Baud **2400** (or 1200). Faster settings may give "Device I/O error". Some multi-load games say "stop the tape" while leaving the motor on: press ❚❚, not ■, so the tape stays at the next level.
- **BBC Micro:** UEF files always play at 1200 baud, whatever the Baud setting. Downloaded UEFs can be copied straight to the card.
- **Amstrad CPC:** use `RUN""` (CTRL + small ENTER), not `LOAD""`. `LOAD""` stops with "Memory full" after the first header on machine-code tapes that load low in memory, even on a healthy machine.
- **Commodore 64:** turn **Auto REM on**. The adapter links SENSE to ground, so the C64 thinks PLAY is pressed and runs the motor at the READY prompt (the header shows REM ▶). Type `LOAD`, press RETURN, then ▶. After `FOUND` the C64 stops the motor and waits about 8 seconds (or press C=): TouchDuino must pause there, or the program goes past while the C64 is not listening and the screen stays blue. While it loads, the screen blanks to the border colour, as with a real datasette. Some tapes stop at `READY.` after the first program: type `RUN` and the game's loader starts the motor again. TouchDuino shows REM ❚❚ at `READY.` after a load; that is normal.
- **Oric:** an Oric file has a single short header at the very start, so the tape must start after `CLOAD""`, not before. With **Auto REM** on, press ▶ first: TouchDuino waits at REM ❚❚ until `CLOAD""` switches the motor on. Without REM, type `CLOAD""` and then press ▶. `Loading ..  C` on the top line means it found the header (C = code, B = BASIC; the name can be blank). Oric tapes always play at standard speed, whatever the Baud setting.

## Self-check

While a tape plays, TouchDuino decodes its own output the way the Spectrum ROM does. For each standard-speed block, the serial log shows a line like
`selfcheck block 5: 32770 bytes, flag 0xFF, parity OK, ... 0-half 244..244 us, 1-half 489..489 us`.
If a game fails to load and every block says *parity OK* at the right length, the data left TouchDuino intact: look at the lead, the volume or the file instead. Turbo blocks aren't decoded, and the last block of a file shows a few extra bytes from MaxDuino's end-of-file flush, which the computer ignores.
