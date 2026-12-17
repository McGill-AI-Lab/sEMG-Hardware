"""
==============================================================================
 bench.py  —  live helpers for fixing the clamshell wiring by hand
==============================================================================

Uses the normal suite firmware and the suite's own Python modules (Board,
register builder), so it talks to the board exactly like run_suite.py.

FOUR MODES
----------
  drdy : tests the DRDY wire (ADS1298 pin 47 -> ESP32 GPIO15) once per second
         and prints how many of ~50 expected edges arrived. Wiggle / replace
         the wire while it runs; "OK" = the wire works. Needs the firmware
         with the DRDYPROBE command (flashed 2026-11-22 or later).

  ref  : live estimate of the chip's real reference voltage, once per second,
         from its own supply monitor (CH2, AVDD/2) and the AVDD you measured
         with the multimeter (--avdd). Target 2.400 V. Change ONE connection
         at a time and watch the number. No probing needed.

  hold : keeps the chip converting in three load states (all channels off,
         CH1 only, all 8 on). Each state runs until you press Enter, so you
         can take multimeter readings at your own pace.

  in1  : one channel (--ch, default 1) on its real input pins, gain 1, printed
         once per second in mV. Feed it a voltage you measured with the
         multimeter to check the absolute scale. --vrefp adds a column
         corrected with your measured reference.

RUN (from this host folder, so the venv is used):
    .venv/bin/python bench.py drdy
    .venv/bin/python bench.py ref --avdd 3.29
    .venv/bin/python bench.py hold
    .venv/bin/python bench.py in1 --ch 2 --vrefp 2.400
Stop drdy / ref / in1 with Ctrl+C.
==============================================================================
"""
import argparse                                   # command-line options (mode, --port, --avdd ...)
import threading                                  # background thread that waits for Enter (hold mode)
import time                                       # time.sleep / time.monotonic for pauses and elapsed time

import numpy as np                                # array maths on the captured codes

from clamshell import ads1298 as ads              # register builder + constants
from clamshell.device import Board, DeviceError, find_port   # serial connection to the firmware

RATE = 500                                        # samples per second for every mode (slow, robust)
VREF_ASSUMED = 2.4                                # the value the suite assumes for VREFP - VREFN (volts)


def connect(port: str | None) -> Board:
    """Open the serial port (auto-detected if not given) and check the chip ID."""
    name = port or find_port()                                    # e.g. /dev/cu.usbserial-1140
    board = Board.open_serial(name, 2000000, log=print)           # 2 Mbaud = SERIAL_BAUD in the firmware
    chip_id = board.read_id()                                     # ID register, expect 0x92
    print(f"connected on {name}, ADS1298 ID = 0x{chip_id:02X}, "
          f"data ready from {board.info.get('drdy', '?')}")       # show it so a bad connection is obvious
    return board                                                  # hand the open board back


def configure(board: Board, chset: list[int], config2: int = 0x00):
    """Write CONFIG1..4 + CH1SET..CH8SET and stop if the chip did not take them."""
    values = [0x86, config2, 0xC0, 0x00] + chset                  # 500 SPS HR, CONFIG2, internal 2.4 V ref, continuous
    readback = board.configure(values)                            # firmware writes, then reads everything back
    problems = ads.readback_mismatches(values, readback)          # compare, ignoring read-only bits
    if problems:                                                  # any register wrong?
        raise SystemExit("register readback failed: " + "; ".join(problems))   # do not trust the data


def mode_drdy(board: Board):
    """Re-test the DRDY wire once per second and print the edge count."""
    if not board.probe_drdy():                                    # empty answer = firmware too old
        raise SystemExit("This firmware has no DRDYPROBE command. Flash the current firmware first "
                         "(cd firmware && ~/.platformio/penv/bin/pio run -t upload).")
    print("Testing ADS1298 pin 47 (DRDY) -> ESP32 GPIO15 once per second. Ctrl+C to stop.\n")
    try:
        while True:                                               # until Ctrl+C
            res = board.probe_drdy()                              # 0.1 s of conversions, edges counted on GPIO15
            edges = int(res.get("edges", 0))                      # how many arrived
            ok = "OK" if res.get("drdy") == "pin" else "--"       # firmware's own verdict (30..70 edges)
            bar = "#" * min(edges, 60)                            # tiny bar graph: easy to see while wiggling
            print(f"  {ok}  {edges:3d} of ~50 edges  {bar}")
            time.sleep(0.8)                                       # about one line per second
    except KeyboardInterrupt:                                     # Ctrl+C
        print("\nstopped (the firmware keeps the mode of the last test)")


def mode_ref(board: Board, avdd: float):
    """
    Live estimate of the chip's real reference voltage, once per second.

    THE TRICK
    The chip measures every voltage as a fraction of its reference, and the
    software assumes that reference is 2.400 V. So if the chip measures a
    voltage we already KNOW, the error tells us the real reference:

        real VREF = 2.400 V x (known voltage) / (voltage the chip reports)

    Known voltage: AVDD/2 through the chip's own supply monitor (MUX = 011)
    on CH2, with AVDD = your multimeter reading (--avdd). CH2 rather than
    CH5-8, because CH5-8 read their supply monitor several % off in past runs.
    The temperature sensor (CH1) is a second opinion: it should read close to
    room temperature once the reference is right.
    """
    chset = [0x81] * 8                                            # everything off ...
    chset[0] = 0x14                                               # ... CH1 = temperature sensor, gain 1
    chset[1] = 0x13                                               # ... CH2 = supply monitor (AVDD+AVSS)/2, gain 1
    scale = VREF_ASSUMED / ads.FULL_SCALE_CODES                   # volts per code at gain 1, as the suite assumes
    print(f"Live reference estimate (AVDD taken as {avdd:.3f} V). Target: 2.40 V. Ctrl+C to stop.\n")
    try:
        while True:                                               # until Ctrl+C
            configure(board, chset)                               # re-applied every second: survives a chip reseat
            raw = board.capture(RATE, 16, False, RATE)            # 1 s of data
            v_half = raw.codes[:, 1].mean() * scale               # what the chip thinks AVDD/2 is (volts)
            v_temp = raw.codes[:, 0].mean() * scale * 1e6         # temperature sensor in µV
            if v_half <= 0.1:                                     # nonsense reading (chip not seated, wire off)?
                print("  no sensible reading: is the chip seated and powered?")
                continue                                          # try again next second
            vref = VREF_ASSUMED * (avdd / 2) / v_half             # real reference from the known voltage
            temp = (v_temp - 145300.0) / 490.0 + 25.0             # datasheet formula (assumes 2.400 V)
            ok = "OK" if abs(vref - 2.4) < 0.024 else "--"        # within 1 % of 2.400 V?
            print(f"  {ok}  reference ≈ {vref:.3f} V   (temperature reads {temp:5.1f} °C)")
    except KeyboardInterrupt:                                     # Ctrl+C
        print("\nstopped")
        time.sleep(1.5)                                           # let the firmware finish its 1 s capture
    except DeviceError as e:                                      # e.g. a reply lost while you reseated the chip
        print(f"\nlost contact with the board ({e}). Unplug/replug USB and start again.")


def wait_for_enter() -> threading.Event:
    """
    Start a background thread that waits for Enter and then sets an Event.
    input() blocks the program, but the main loop must keep the chip
    converting while we wait, so the waiting happens in a second thread.
    daemon=True lets the program exit even if that thread is still waiting.
    """
    event = threading.Event()                                     # thread-safe true/false flag, starts "not set"
    threading.Thread(target=lambda: (input(), event.set()), daemon=True).start()   # Enter -> set the flag
    return event                                                  # the main loop polls this


def mode_hold(board: Board):
    """Three load states, each held (chip converting) until you press Enter."""
    states = [                                                    # (name, CH1SET..CH8SET)
        ("all 8 channels powered DOWN", [0x81] * 8),              # 0x81 = powered down, inputs shorted
        ("only CH1 powered (shorted, gain 6)", [0x01] + [0x81] * 7),   # 0x01 = powered, gain 6, shorted
        ("all 8 channels powered (shorted, gain 6)", [0x01] * 8), # every modulator running
    ]
    print("Measure with the black probe on GND: VREFP (pin 24), VREFN (pin 25), "
          "AVDD (pin 22), DVDD (pin 48).")
    for i, (name, chset) in enumerate(states, start=1):           # go through the states in order
        configure(board, chset)                                   # apply this state's registers
        print(f"\nState {i}/3: {name}")
        print("  chip is converting. Take your time measuring; press Enter when done ...")
        done = wait_for_enter()                                   # background thread waits for the key
        t0 = time.monotonic()                                     # to show how long this state has run
        while not done.is_set():                                  # until Enter is pressed ...
            board.capture(RATE, 4, False, RATE)                   # ... keep converting in 1 s blocks
            print(f"\r  running {time.monotonic() - t0:5.0f} s", end="", flush=True)   # \r = overwrite the line
        print(f"\n  state {i} finished. Write down your readings.")
    configure(board, [0x01] * 8)                                  # leave the chip in a normal state
    print("\nFinished. Compare VREFP across the three states.")


def mode_in1(board: Board, vrefp: float | None, ch: int = 1):
    """
    One channel on its real input pins, gain 1, printed once per second.
    TQFP pins: INnN = pin 17 - 2n, INnP = pin 18 - 2n (CH1 -> 15/16, CH2 -> 13/14).
    """
    chset = [0x81] * 8                                            # every channel powered down ...
    chset[ch - 1] = 0x10                                          # ... except this one: powered, gain 1, MUX normal
    configure(board, chset)                                       # write + verify
    scale = VREF_ASSUMED / ads.FULL_SCALE_CODES                   # volts per code at gain 1, as the suite assumes
    print(f"CH{ch} = IN{ch}P (pin {18 - 2 * ch}) - IN{ch}N (pin {17 - 2 * ch}), gain 1. "
          "Values in mV 'as the suite computes them' (VREF assumed 2.400 V).")
    if vrefp:                                                     # user measured the real reference?
        print(f"Last column = corrected with your measured VREFP - VREFN = {vrefp:.4f} V.")
    print("Ctrl+C to stop.\n")
    try:
        while True:                                               # until Ctrl+C
            raw = board.capture(RATE, 16, False, RATE)            # 1 s of data, first 16 frames thrown away
            v = raw.codes[:, ch - 1].astype(float) * scale * 1e3  # this channel's codes -> mV
            lo, hi = np.percentile(v, [2, 98])                    # robust min/max (ignores single odd samples)
            line = f"mean {v.mean():9.3f} mV   min {lo:9.3f}   max {hi:9.3f}   p-p {hi - lo:8.3f} mV"
            if vrefp:                                             # add the corrected mean
                line += f"   corrected mean {v.mean() * vrefp / VREF_ASSUMED:9.3f} mV"
            print(line)
    except KeyboardInterrupt:                                     # Ctrl+C
        print("\nstopped")
        time.sleep(1.5)                                           # let the firmware finish its 1 s capture


def main():
    p = argparse.ArgumentParser(description="live helpers for fixing the clamshell wiring")
    p.add_argument("mode", choices=["drdy", "ref", "hold", "in1"])     # which helper
    p.add_argument("--port", default=None)                             # serial port (auto if omitted)
    p.add_argument("--avdd", type=float, default=3.29)                 # AVDD from the multimeter (ref)
    p.add_argument("--vrefp", type=float, default=None)                # measured VREFP - VREFN in volts (in1)
    p.add_argument("--ch", type=int, default=1, choices=range(1, 9))   # channel carrying the signal (in1)
    a = p.parse_args()
    board = connect(a.port)                                            # open the board
    try:
        if a.mode == "drdy":
            mode_drdy(board)
        elif a.mode == "ref":
            mode_ref(board, a.avdd)
        elif a.mode == "hold":
            mode_hold(board)
        else:
            mode_in1(board, a.vrefp, a.ch)
    finally:
        board.close()                                                  # always release the serial port


if __name__ == "__main__":
    main()
