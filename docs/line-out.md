[← Back to the README](../README.md)

# Line out: wiring the tape output

GPIO 17 on its own is too quiet for a real Spectrum: the loading tones were barely audible through its speaker. Like the ZAXON TZXduino, TouchDuino needs a small LM386 amplifier between the pin and the jack.

<img src="../images/line-out-lm386.png" alt="Line output with an LM386: IO17 through R1 1 kΩ, C1 10 nF to ground and C2 10 µF to a 10 kΩ volume pot; the wiper feeds LM386 pin 3; pin 5 drives the jack tip through C3 100 µF, with R3 10 Ω and C4 47 nF to ground; pin 6 to +5 V (VIN) with C6 100 nF; pins 2 and 4 to ground; optional C5 10 µF on pin 7" width="760">

| Part | Value | Job |
| --- | --- | --- |
| R1 | 1 kΩ | Limits current from the pin; with C1 it rounds off the sharp edges |
| C1 | 10 nF | Low-pass filter with R1 (about 16 kHz), so even the fastest turbo loaders pass |
| C2 | 10 µF electrolytic, **+ toward the board** | Blocks the DC level of the 0–3.3 V signal |
| VR1 | 10 kΩ pot | Volume. The middle setting loads on a 48K and a 128K Spectrum |
| U1 | LM386 | Amplifier, gain 20 (pins 1 and 8 not connected) |
| C6 | 100 nF | Supply decoupling on pin 6, close to the chip |
| C5 | 10 µF (optional) | Bypass on pin 7, reduces hum |
| R3 + C4 | 10 Ω + 47 nF in series, pin 5 to GND | Stops the LM386 oscillating |
| C3 | 100 µF electrolytic, **+ toward the LM386** | Output coupling to the jack |

- **Power:** the LM386 runs from **+5 V on the VIN pin of the UART connector** (USB power). Check it with a meter first; the 3.3 V pin is not enough.
- **Plug:** jack **tip** carries the signal and **sleeve** goes to GND. With a stereo cable, joining tip and ring is fine.
- **Volume:** start with VR1 low and turn it up until the computer loads reliably, like the volume on a tape deck.

## Easier option: a ready-made LM386 module

Instead of building the amplifier, you can use one of the cheap **LM386 amplifier module** boards sold for small speakers. They have the LM386, its capacitors and a volume pot on a small PCB. The ones used for TouchDuino are [these LM386 modules from Amazon UK](https://www.amazon.co.uk/dp/B09GM3KZHS) (any similar board should do).

- **Set the gain to 20:** most modules ship at gain 200, set by capacitor C1 and a 0 Ω link (marked R1) in series between pins 1 and 8 of the chip. Remove the 0 Ω link R1 to leave pins 1 and 8 open, which gives gain 20 as in the circuit above (C1 can stay: with R1 gone it does nothing). At 200 the signal is far too loud.
- **Connectors:** the pin header and the screw terminals can be removed so the wires solder straight to the pads. That makes the board thin enough to tape to the back of the display inside the case (see [Case](../README.md#case)).
- **Wiring:** module **VCC** to +5 V (VIN on the UART connector), **GND** to GND, the module **input** straight to IO17 (no filter needed in front), and the module **output** to the jack tip, with its ground to the sleeve.
- **Volume:** the module's own pot replaces VR1. The middle of its travel loaded every test game.
- Tested on a ZX Spectrum 48K (Manic Miner, Decathlon) and 128K (D.N.A. Warrior, Auf Wiedersehen Monty, Marauder).

## Notes

- **Without the amplifier:** the plain RC filter in [images/line-out.png](../images/line-out.png) (the same parts up to C2, with a 4.7 kΩ resistor to ground) is enough for a scope or a quiet test, but not for the Spectrum we tried.
- **Don't connect a speaker straight to GPIO 17.** Use the board's speaker connector to listen. Don't use the speaker connector as a line out either: the onboard amplifier is a bridged class-D output, so neither speaker terminal is ground.
- **Different machines need different leads:**
  - **ZX Spectrum:** the EAR socket.
  - **Amstrad CPC 664/6128:** the DIN tape socket. The CPC 464's built-in deck needs a cassette adaptor or a modification.
  - **BBC Micro and Oric-1 / Atmos:** the 7-pin DIN cassette socket (its motor relay pins give REM). One lead works for both: ours is sold as a "BBC and Oric" tape lead.
  - **MSX:** the 8-pin DIN cassette socket (EAR in, plus the REMOTE relay pins for REM).
  - **Commodore 64:** has no audio input, so it needs the [datasette-port adapter](c64-adapter.md) instead of this circuit.
- **Motor sense (optional):** the computer's REM output is a switch (a relay contact) that closes while the motor should run. Wire it between GPIO 18 and GND. The pin has a pull-up, so closed means play. Select **Auto REM** in Options. If a machine works the other way round (playback pauses when the motor should run), turn on **REM invert**: then an open contact means play.
- **Auto REM without a cable:** with nothing on GPIO 18, Auto REM keeps playback paused. That's why the default is Force run.
