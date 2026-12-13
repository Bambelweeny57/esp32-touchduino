[← Back to the README](../README.md)

# Commodore 64 datasette adapter

The C64 has no audio tape input: its datasette port takes digital signals. TouchDuino drives it through a small adapter that plugs into the C64's datasette port and is powered by the C64. TouchDuino and the adapter each have a **3.5 mm stereo socket**, joined by a plain stereo lead with a plug at each end. On TouchDuino the socket is wired to the **1.0 mm 4-pin IO header**: **tip = IO17, ring = IO18, sleeve = GND** (leave the 3.3 V wire unconnected and insulated). The adapter has been built and tested on a real C64.

<img src="../images/c64-interface.png" alt="C64 datasette adapter schematic: IO17 through R1 1 kΩ into a 74HCT125 buffer to READ (D-4); the C64's MOTOR line (C-3) through R2 1.5 kΩ into a PC817 optocoupler whose transistor pulls IO18 to ground; SENSE (F-6) linked to GND (A-1); a power LED with R3 1 kΩ; everything powered from the C64's +5 V (B-2)" width="760">

| Part | Value | Job |
| --- | --- | --- |
| U1 | 74HCT125 (one gate used) | Buffers IO17's 3.3 V signal to a 5 V READ signal for the C64 |
| U2 | PC817 optocoupler | The C64's MOTOR line pulls IO18 low = play (REM) |
| R1 | 1 kΩ | Protects U1's input when the C64 is off, or if the lead goes into the audio jack |
| R2 | 1.5 kΩ | Current for the PC817's LED from the 6-9 V MOTOR line |
| R3 + LED | 1 kΩ + 3 mm LED (470 Ω for a blue or white LED) | Power LED: shows the adapter is powered, and marks the top |
| C1 | 100 nF | Decouples U1's supply |
| D1 | 1N4148 | Protects the PC817's LED from reverse voltage |
| J1 | 3.5 mm stereo PCB-mount jack socket | The lead from TouchDuino (tip IO17, ring IO18, sleeve GND) |
| Connector | 12-way 0.156" (3.96 mm) card-edge socket | The C64 datasette port |

| C64 pin | Signal | Adapter |
| --- | --- | --- |
| A-1 | GND | GND, and the stereo lead's sleeve |
| B-2 | +5 V | powers U1 and the LED |
| C-3 | MOTOR | R2 into the PC817 |
| D-4 | READ | U1's output |
| E-5 | WRITE | not connected |
| F-6 | SENSE | linked to A-1 (GND), so the C64 sees PLAY pressed |

## Stripboard layout

<img src="../images/c64-stripboard.png" alt="Stripboard layout for the C64 adapter on a 9-strip by 24-hole board, with the track cuts, wire links and off-board wires marked" width="760">

The stripboard layout fits a **9-strip x 24-hole** board, with the jack socket at the left-hand end and the four wires to the edge connector (READ, GND, MOTOR, +5 V) on the right. The resistors and the diode lie flat with 2 holes between their legs. U1's unused output pin 8 is tied to GND by strip 8 (it is held low anyway). `tools/draw_c64_stripboard.py` draws it and checks that its cuts and links join exactly the schematic's nets. This layout has been built and tested: Ghostbusters loads through it, with REM, exactly as it did through the first version of the board.

## Safety

- **The plug must only fit one way round.** Upside down reverses the pins and puts the C64's 6-9 V motor supply on U1's output. Key the connector, or put it in an enclosure that only fits one way. Plug and unplug with the C64 switched off.
- **Never plug the C64 lead into the LM386 audio jack**, and connect one computer at a time: both headers carry the same IO17 and IO18.
- **Before fitting the chips,** check with a meter that +5 V is not shorted to GND, and that MOTOR is not joined to READ or GND.
- **Use Auto REM** (REM invert off): see the C64 notes under [Machine notes](real-machine-tests.md#machine-notes).

## Enclosure

A 3D-printable enclosure for the stripboard is in [case/c64-adapter/](../case/c64-adapter/): `c64-adapter-bottom.stl` and `c64-adapter-top.stl`. It has been printed, built and tested on a real C64 (Cybernoid II loads through it).

- **Shape:** a T-shaped clamshell, split at the top of the stripboard. The wide front part goes into the cut-out in the back of the C64 and carries the edge connector. The connector is bolted to the case's front wall through its two ears, and lips with small hooks hold the top and bottom of its middle part. Behind that, the stripboard sits on ribs and the lid's corner tabs hold it down. The jack socket comes out of the far end and the LED shows through a hole in the lid.
- **Parts:** 2 x M3 x 10-12 screws and nuts for the connector's ears (the nuts sit in hex recesses in the back of the front wall). 4 x M3 x 14 pan-head screws and nuts to close the case (the heads sit in counterbores in the lid, the nuts in hex pockets underneath). A 3 mm LED (a flat-top LED sits neatly in the hole). Optional rubber feet: the underside sits about 4.6 mm above the desk when plugged in, so feet of about that height keep it level.
- **Wiring tip:** use thin, flexible wire from the stripboard to the edge connector, so the wires don't pull on the board, and run them under the PC817's socket (a round-pin socket stands a little above the board), which then takes the strain off the solder joints.
- **Printing** (PLA, 0.4 mm nozzle, 0.2 mm layers, tested on an Anycubic Kobra S1): print the bottom half as it is, flat side down. Flip the lid onto its roof and add support only under the front part that stands above the board section.
- **Changing it:** the STLs are made by `tools/c64_case.py`, a FreeCAD 1.0 script (`freecadcmd tools/c64_case.py`) that also writes a FreeCAD model, a STEP file and two small fit-test pieces of the front end. The measurements and clearances are at the top of the script (0.35 mm around fitted parts, 0.5 mm to the C64's cut-out).
