![ESP32-Touchduino Banner](images/banner.jpg)

# TouchDuino

An ESP32-S3 port of [MaxDuino](https://github.com/rcmolina/MaxDuino), the tape emulator for 1980s home computers. It has a 3.5" touch screen in place of physical buttons. Put tape images on a microSD card, pick one on the screen, and TouchDuino plays it as a cassette signal for your Spectrum, Amstrad CPC, BBC Micro, MSX and other machines to load.

It runs on the Guition **JC3248W535** board:
- ESP32-S3 with 16 MB flash and 8 MB PSRAM
- 320×480 QSPI touch display
- microSD slot
- built-in speaker amplifier

<img src="images/lcd-preview.jpg" alt="TouchDuino screen playing Manic Miner, with the loading stripes in the preview border" width="480">

*The screen is a real screenshot from the board, playing `MANIC.TAP` with its loading stripes in the preview border.*

> **Status:** working. Browsing, cover art, playback, the speaker and USB file transfer are tested on the board. Games load on a real ZX Spectrum 48K and 128K, a ZX81, an MSX, a BBC Micro, an Oric Atmos and an Amstrad CPC 464 through an LM386 line-out stage, and on a Commodore 64 through a datasette-port adapter. REM motor control works on the MSX, the BBC, the Oric, the CPC and the C64 (see [Real-machine tests](#real-machine-tests) and [the full notes](docs/real-machine-tests.md)).

## Features

- **Supported formats:** TZX, TAP, CDT, TSX, UEF, CAS, P, O, AY, MZF/MZT/M12, MTX, CAQ and Commodore 64 TAP. These use MaxDuino's format code, so timing matches the original.
- **Touch controls:** previous/next file, block back/forward, play/pause and stop, all as large buttons. There's also a progress bar and a status line, for example `PLAY Blk 6/6 TAP 2%`.
- **Glass-style screen:** dark gradient background, rounded panels and gradient buttons. Long folder paths and file names scroll.
- **File browser:** folders are listed first. It remembers the last folder you used.
- **Preview "TV":** the selected tape is shown on a small TV screen. The screen shows the first of these it finds:
  1. `game.jpg` or `game.png` next to `game.tzx` (baseline JPEG or PNG; progressive JPEGs aren't supported);
  2. for Spectrum `.tzx` and `.tap` files, the **loading screen inside the tape** itself. It is found by its `CODE 16384,6912` header, or as a 6,912-byte screen block on its own. Screens that a game unpacks or draws with a custom loader can't be found this way;
  3. `folder.jpg` or `folder.png` in the folder or any parent folder;
  4. a system badge, if a folder is named `Spectrum`, `Sinclair`, `Amstrad`, `CPC`, `BBC`, `MSX`, `Dragon`, `C64` or `Commodore`;
  5. otherwise a black screen with a gentle "loading" animation in the border.
- **Live loading border:** while a tape plays, the TV border is drawn from the real tape signal, lined up with what you hear, like the original loaders:
  - **ZX Spectrum:** red/cyan bands during the pilot tone and thin blue/yellow bands during data;
  - **Amstrad CPC and C64:** a different colour for each pulse, like their turbo loaders;
  - **ZX81:** the whole picture turns into slanted black and white stripes, the way a ZX81 looked on an old TV while it loaded (its picture stops during `LOAD`);
  - **other machines:** a plain border.

  The border goes black (or the machine's own border colour) whenever there's no sound. Drawing it never touches the tape timing.
- **Speaker:** the tape signal is mirrored to the onboard speaker, so you can hear it load. Volume is adjustable and there's a test beep.
- **Line out:** GPIO 17 outputs the signal for a 3.5 mm jack to the computer's EAR/tape input.
- **Motor control (REM):** in **Auto REM**, the computer's motor line on GPIO 18 pauses and resumes playback, and the header shows **REM ▶** or **REM ❚❚**. In **Force run** the line is ignored and the header shows **RUN**.
- **Options:**
  - speed for TSX/CAS/CDT (1200–3850 baud). UEF and Oric tapes always play at their standard speed;
  - **Shorten long gaps** (on by default): gaps over 5 s in the file play as 5 s. TZX transfers often contain long stretches of blank tape, such as 35 s after a loading screen. Turn it off if a game ever fails to load;
  - **Skip TZX block 2A** (on by default): ignores "stop the tape if in 48K mode" markers, which would wrongly pause 128K games;
  - **REM invert** (off by default): off, a closed REM contact means play; turn it on for a machine whose motor line works the other way round;
  - **Invert output** (off by default): flips the tape signal, for a machine or lead that needs the other polarity;
  - **USB file transfer:** the SD card appears on the PC as a USB drive, so files can be added without taking the card out;
  - MaxDuino's polarity/parity flag.

  Settings are kept after power-off.

## Hardware

| Function | GPIO |
| --- | --- |
| Display (QSPI) | CS 45, CLK 47, D0–D3 21/48/40/39, backlight 1 |
| Touch (I2C) | SDA 4, SCL 8 |
| microSD (SDMMC 1-bit) | CLK 12, CMD 11, D0 13 (CS/DAT3 10) |
| Speaker amp (I2S) | BCK 42, WS 2, DOUT 41 |
| **Tape out** | **17** |
| **Motor sense (REM)** | **18** (LOW = motor on / play) |

GPIO 17 and 18 are on both 4-pin IO connectors, 1.25 mm and 1.0 mm (GND, 3.3V, IO17, IO18). They carry the same signals, so one can serve the audio output and REM and the other a C64 adapter, with one computer plugged in at a time.

<img src="images/connectors.png" alt="ESP32-Touchduino JC3248W535 Pinout " width="400">

### Case

<img src="images/touchduino-front.jpg" alt="TouchDuino in its printed case, showing the file browser with the Auf Wiedersehen Monty loading screen" width="420"> <img src="images/touchduino-back.jpg" alt="Back of the case: preset hole, speaker grille, and the Audio, REM and C64 jacks along the bottom" width="420">

A 3D-printable case is in [case/](case/) (`Case_JC3248W535C.3mf` and `.stl`). The board sits in it turned 180 degrees, so the firmware draws the screen that way round (`APP_DISPLAY_ROTATION` = `LV_DISP_ROT_270` in `src/main.c`). For a bare board with the USB port on the other side, set it back to `LV_DISP_ROT_90`.

`Case_JC3248W535C-io.stl` is the same case with the tape connections built into the back panel. It prints lying on that panel.

- **Jacks:** three panel jacks in a row along the bottom. Seen from behind, left to right: Audio 3.5 mm (next to the amp), REM 2.5 mm, and C64 3.5 mm (by the USB).
  - Each jack pushes into a pocket with snap lips. The 3.5 mm jacks are also held by their nuts, which sit in recesses on the outside.
  - The REM jack lies on its side. Its tag and wire come out through a slot in the pocket wall.
- **Speaker grille:** a grille in the round recess, with three curved walls inside. The 28 mm speaker clicks in under their lips; add a dab of hot glue as well.
- **Amp:** the LM386 module is taped to the back of the display, parts facing the panel, with the preset pot at the top. An 8 mm hole in the panel lets a plastic trimming tool reach the pot.

`Case_JC3248W535C-io-fit-test.stl` is just the back panel with these parts on it, for a quick test print. Both files are made from the original case by [tools/touchduino_case.py](tools/touchduino_case.py) (FreeCAD 1.0: `freecadcmd.exe tools/touchduino_case.py`). All the sizes are settings at the top of the script.

### Wiring the tape output

GPIO 17 on its own is too quiet for a real Spectrum, so a small **LM386 amplifier** (gain 20) goes between the pin and the computer's tape input. Build the circuit, or use a cheap ready-made LM386 module with one part removed. **[docs/line-out.md](docs/line-out.md)** has the circuit, the parts, the module, the lead for each machine and the REM (motor) wiring.

Don't connect a speaker straight to GPIO 17, and don't use the board's speaker connector as a line out.

### Commodore 64 datasette adapter

The C64 has no audio tape input, so it loads through a small adapter on its datasette port, powered by the C64. A 3.5 mm stereo lead joins it to TouchDuino's 1.0 mm IO header (tip IO17, ring IO18, sleeve GND). **[docs/c64-adapter.md](docs/c64-adapter.md)** has the schematic, the stripboard layout, the safety checks and a 3D-printable enclosure.

## Real-machine tests

These machines load games from TouchDuino. The ZX Spectrum, ZX81, MSX, BBC Micro, Oric and Amstrad CPC use the LM386 line out, and the C64 uses the datasette adapter.

| Machine | Games that load | REM motor control |
| --- | --- | --- |
| ZX Spectrum 48K | Manic Miner, Daley Thompson's Decathlon | no motor line |
| ZX Spectrum 128K | D.N.A. Warrior, Auf Wiedersehen Monty, Marauder | no motor line |
| ZX81 | 3D Monster Maze | no motor line |
| MSX (Just for Fun MSX1) | Chase H.Q., Sorcery | works |
| BBC Micro Model B | Chuckie Egg | works |
| Oric Atmos | Manic Miner | works |
| Amstrad CPC 464 | Amstrad Diagnostics, Auf Wiedersehen Monty | works |
| Commodore 64 | Ghostbusters, Green Beret, Daley Thompson's Decathlon, OutRun, Arkanoid, Cybernoid II | works, and needed |

**[docs/real-machine-tests.md](docs/real-machine-tests.md)** has the details: the file used for each game, the few that didn't load and why, tips for each machine (load commands, baud rates, when to press play) and the self-check that tells a bad file from a bad lead.

## Building and flashing

You need [PlatformIO](https://platformio.org/) (VS Code extension or CLI). The first build downloads ESP-IDF 5.2 and the toolchain, which takes a while.

```bash
pio run                  # build
pio run -t upload        # flash (board shows up as a USB serial port)
pio run -t monitor       # serial log at 115200
```

The project uses ESP-IDF with LVGL 8.4. ESP-IDF settings live in `sdkconfig.defaults`. After you change that file, delete the generated `sdkconfig.jc3248w535` so it gets rebuilt.

If an upload fails with `No serial data received` after the stub starts, unplug and replug the board, or flash with esptool's ROM loader, which is slower but more tolerant:

```bash
python ~/.platformio/packages/tool-esptoolpy/esptool.py --chip esp32s3 --port COM9 --baud 115200 --no-stub write_flash 0x10000 .pio/build/jc3248w535/firmware.bin
```

## Using it

1. **Prepare the card.** Format a microSD card as FAT32 (FAT16 is fine for small cards) and copy your tape files onto it. Folders are fine, for example `/Spectrum/Games/Manic Miner.tzx`. Long file names work.
   - UEF files can be copied as they are: most archive UEFs (Stairway to Hell and others) are gzip-compressed, and TouchDuino unpacks them in memory when you press play.
2. **Browse.** Tap a folder to open it, and ◀ (or `..`) to go back. ↻ re-reads the SD card: use it after swapping cards, since the board can't detect a card change by itself. It stops playback first.
3. **Play.** Tap a file to select it and see its preview, then tap again or press ▶. ▶ toggles pause while playing and ■ stops. While a tape is playing or paused, browsing is locked and the preview stays on that tape: press ■ to choose another file. The status line shows **End of tape** when it finishes.
4. **Skip blocks.** ◀◀ and ▶▶ jump between data blocks in TZX/TSX/CDT and Spectrum TAP files.
5. **Multi-load games.** Some games load in parts, such as days, levels or sides.
   - **TZX images** often contain "stop the tape" markers, and TouchDuino pauses there; press ▶ when the game asks. "Stop if 48K" markers are ignored unless you turn off **Skip TZX block 2A**.
   - **TAP files** have no such markers and play straight through. Pause after a part has loaded and resume when the game asks for the next one, as you would with a real cassette.
6. **Options.** The ⚙ screen (scroll it for more) holds:
   - **Baud:** the speed for MSX CAS, TSX and CDT files. 2400 is the fastest our MSX loads; 3600 and 3850 gave "Device I/O error". UEF files ignore it and always play at 1200, the speed a BBC or Electron expects.
   - **Motor: Auto REM:** on, the computer's REM line pauses and plays the tape; off, the tape plays straight through (Force run).
   - **REM invert:** off, a closed REM contact means play (correct for the MSX, BBC, Oric and CPC tested); turn it on if playback pauses when the motor should run.
   - **Invert output:** flips the tape signal on GPIO 17 (the speaker, border and self-check are unaffected). None of the tested machines needed it; try it if a machine never finds the tape.
   - **Onboard speaker**, **Speaker volume** and a **Test** beep.
   - **Shorten long gaps**, **Skip TZX block 2A** and the MaxDuino **Polarity / TSX accel / UEF parity** flag.
   - **USB file transfer** (see below).
7. **USB file transfer.** Instead of taking the card out, turn on **Options → USB file transfer**. TouchDuino restarts into a USB drive screen and the SD card appears on the PC as a drive called *TouchDuino SD card*: copy, rename and delete files and make folders as usual. Tape playback is off, and the COM port is gone, while the drive is attached. Eject the drive on the PC, then press **Exit**: TouchDuino restarts and reads the card again.
8. **Screenshots.** Press and hold the folder path at the top for about a second. The current screen is saved to the card as `screenshot.bmp`, and the header shows **✓ Saved screenshot.bmp**.

## How it works

The aim is that touching the screen can never disturb the tape timing.

- **Core 1:** the tape engine and its pulse timer. The timer drives the ESP32-S3 timer hardware directly from internal RAM (IRAM), so playback keeps running even while flash is busy.
- **Core 0:** the display, touch, SD browsing, cover-art decoding and the speaker task.

The display controller has to receive every update as a whole frame, starting from the top. To keep drawing cheap, LVGL redraws only the parts of the screen that changed into fast internal RAM, and these are merged into a full-frame copy that's streamed to the panel. A still screen costs nothing, and an animated border frame takes about 30 ms, mostly waiting on the display transfer.

The format code in `src/engine/` is copied from MaxDuino almost unchanged. Small compatibility layers stand in for the Arduino pieces it expects:

| Original MaxDuino | TouchDuino replacement |
| --- | --- |
| Arduino core | `Arduino.h` |
| SdFat | `file_utils.cpp` (standard C file reads with a cache) |
| AVR timers | `TimerCounter.cpp` |
| `MaxDuino.ino` main loop | `engine.cpp` |

See [CLAUDE.md](CLAUDE.md) for detailed developer notes.

| Path | Contents |
| --- | --- |
| `src/engine/` | MaxDuino engine plus ESP32 glue, the speaker output (`monitor.cpp`) and the public API (`tape_engine.h`) |
| `src/ui/` | LVGL touch UI and cover-art decoder |
| `src/app/` | SD card mounting and saved settings |
| `src/esp_bsp.*`, `esp_lcd_*`, `lv_port.*` | Board support for the display and touch |

## Credits

- **[MaxDuino](https://github.com/rcmolina/MaxDuino)** by Rafael Molina Chasserot and contributors, building on TZXDuino (Andrew Beer, Duncan Edwards) and CASDuino. TouchDuino's tape engine is their work.
- **[JC3248W535EN](https://github.com/NorthernMan54/JC3248W535EN)** by NorthernMan54, the ESP-IDF + LVGL base project for this board.
- **[LVGL](https://lvgl.io/)**, the graphics library.

MaxDuino doesn't include a licence file. Check with its authors before you redistribute builds of this firmware.
