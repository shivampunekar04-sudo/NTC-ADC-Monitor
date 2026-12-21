"""Run KiCad checks and independently compare the electrical design with card.py."""
from pathlib import Path
import subprocess
import tempfile
import xml.etree.ElementTree as ET

from card import ROWS

HERE = Path(__file__).resolve().parent


def verify(netlist):
    root = ET.parse(netlist)
    actual = {net.get("name"): {(pin.get("ref"), int(pin.get("pin")))
                               for pin in net.findall("node")}
              for net in root.findall("./nets/net")}
    expected = {
        "/SENSE": {("J1", 1)} | {("J2", pin) for pin in range(1, 12, 2)},
        "/RETURN": {("J1", 2), ("J2", 12)} | {(f"R{i}", 2) for i in range(1, 6)}
    }
    components = {c.get("ref"): c.findtext("value") for c in root.findall("./components/comp")}
    if set(components) != {"J1", "J2", "R1", "R2", "R3", "R4", "R5"}:
        raise ValueError(f"unexpected component set {components}")
    for index, name in enumerate(("COLD", "ROOM", "CLEAR", "HOLD", "HOT"), start=1):
        ref = f"R{index}"
        expected["/" + name] = {("J2", 2 * index), (ref, 1)}
        whole, fraction = components[ref].split("k")
        ohms = 1000 * int(whole) + int(fraction.ljust(3, "0"))
        if ohms != ROWS[name]:
            raise ValueError(f"{ref} should be {ROWS[name]} ohms, found {ohms}")
    if actual != expected:
        raise ValueError(f"check connector pinout and return bus: {actual}")
    print("Matched 7 nets, 24 pin connections and 5 resistor values")


def run(*args):
    subprocess.run(["kicad-cli", *args], cwd=HERE, check=True)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as d:
        folder = Path(d)
        for section, action, source, extra in (
            ("sch", "erc", "card.kicad_sch", []),
            ("pcb", "drc", "card.kicad_pcb", ["--schematic-parity"])
        ):
            output = folder / (action + ".rpt")
            try:
                run(section, action, "--exit-code-violations", *extra, "-o", output, source)
            finally:
                if output.exists():
                    print(output.read_text())
        netlist = folder / "pins.xml"
        run("sch", "export", "netlist", "--format", "kicadxml", "-o", netlist, "card.kicad_sch")
        verify(netlist)
