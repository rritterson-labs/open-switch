"""Local, offline integration test for an independently reviewed Sakana checkout.

Only use trusted source. No installer, SDK, hardware or network required.
"""
from hashlib import sha256
from pathlib import Path
import sys
import re

HASHES = {
    "app.py": "faf5a4771fed3e3b3ce46375d8715d7e03024edce994e31cafbc820cdf574dfd",
    "l2_features.py": "5b9093e63d3c914eebe0bfe5112efe60642fbefc2bfbaf13325f8fe508a53d80",
    "optics.py": "b7e4d253b8495387a2170290f2453d1eb1d1ee92d3a4c39a47de3c69c640faa6",
    "runtime_state.py": "4786f9f153b3454a82bf8d358767f999d36555ba4564c9bad4911ab3d9d7feac",
    "reference_original_6x100.cfg": "38c481b5d8035df14bc517735cd8e1c1ba9936fdc512fd18c849878fe323da98",
}


def verify(folder):
    for name, expected in HASHES.items():
        if sha256((folder / name).read_bytes()).hexdigest() != expected:
            raise ValueError(name)
    sys.path.append(str(folder.resolve()))
    import app
    base = (folder / "reference_original_6x100.cfg").read_text()
    choices = {g["key"]: (dict(layout="split", speeds=[25000]*4) if g["epl"] in (0, 1)
                          else dict(layout="bonded", speed=40000)) for g in app.GROUPS}
    rendered, parsed = app.generate_platform(base, choices)
    endpoints = app.topology_endpoints(parsed)
    enabled = {p["key"]: p["logical"] <= 8 for p in endpoints}
    up, down, optics = app.port_admin_plan(parsed, {"enabled": enabled})
    if (up, down, [m["mask"] for m in optics]) != (list(range(1, 9)), [9, 13, 17, 21], [255, 0]):
        raise ValueError((up, down, optics))
    if parsed["total"] != 380000 or "switch.0.cpuPort int 27" not in rendered:
        raise ValueError("unexpected port accounting")
    for p in up:
        prefix = f"portIndex.{p}."
        if (prefix+f'portMapping text "LOG={p} EPL={(p-1)//4} LANE={(p-1)%4}"' not in rendered
                or prefix+"ethernetMode text 25GBase-SR" not in rendered):
            raise ValueError(p)
    # Every unused front-panel endpoint has its own isolated VLAN.
    vlans = [{"id": 1}, {"id": 100, "untagged": [k for k in enabled if enabled[k]]}]
    vlans += [{"id": 200+p["logical"], "untagged": [p["key"]]}
              for p in endpoints if not enabled[p["key"]]]
    policy = app.validate_vlan_config({"vlans": vlans}, parsed)
    commands = app.vlan_commands(parsed, policy, reset=True)
    if [c for c in commands if c.startswith("add vlan port")] != [
            "add vlan port 100 1..8", "add vlan port 209 9", "add vlan port 213 13",
            "add vlan port 217 17", "add vlan port 221 21"]:
        raise ValueError("unintended VLAN membership")
    expected = ["set port config 1..8 pvid 100"]
    expected += [f"set port config {n} pvid {200+n}" for n in down]
    expected += ["set port config 1..9,13,17,21 "+s for s in (
        "max_frame_size 1536", "drop_bv on", "drop_untagged off", "drop_tagged on")]
    if commands[-9:] != expected:
        raise ValueError("unsafe ingress policy")
    # Alternative static-only allocation. Keep all logical IDs stable and
    # eliminate bandwidth reservations for future group resizing.
    for key in choices:
        if choices[key]["layout"] == "bonded":
            choices[key] = dict(layout="split", speeds=[10000]*4)
    all_split, _ = app.generate_platform(base, choices)
    pattern = re.compile(r"(?m)^(api\.platform\.config\.switch\.0\.portIndex\.(\d+)\.speed\s+int\s+)(\d+)")
    def fixed(match):
        port = int(match[2])
        return match[1]+str(25000 if port <= 8 else 10000) if 1 <= port <= 24 else match[0]
    static = pattern.sub(fixed, all_split)
    alternative = app.parse_platform_text(static)
    for text, expected_sum in [(rendered, 830000), (static, 380000)]:
        total = sum(int(m[3]) for m in pattern.finditer(text))
        if total != expected_sum:
            raise ValueError(total)
    selection = {"enabled": {p["key"]: p["logical"] <= 8
                             for p in app.topology_endpoints(alternative)}}
    if (app.port_admin_plan(alternative, selection) != (up, list(range(9,25)), optics)
            or alternative["total"] != 380000):
        raise ValueError("static allocation changed active channels")
    alt_vlans = vlans[:2] + [{"id": 200+p["logical"], "untagged": [p["key"]]}
                             for p in app.topology_endpoints(alternative) if p["logical"] > 8]
    alt_policy = app.validate_vlan_config({"vlans": alt_vlans}, alternative)
    alt_commands = app.vlan_commands(alternative, alt_policy, reset=True)
    if [c for c in alt_commands if c.startswith("add vlan port")] != (
            ["add vlan port 100 1..8"] + [f"add vlan port {200+n} {n}" for n in range(9,25)]):
        raise ValueError("static allocation quarantine failed")
    verify_mixed(app, base, pattern)
    print(up, down, optics)
    print([line for line in commands if line.startswith("add vlan port")])
    print(app.port_admin_commands(parsed, {"enabled": enabled}))


def verify_mixed(app, base, pattern):
    """Exercise actual validation, topology, VLAN and optical control generators."""
    modes = {"L": dict(layout="split", speeds=[25000]*4),
             "H": dict(layout="bonded", speed=100000),
             "-": dict(layout="bonded", speed=40000)}
    for code, masks, active, total in (
            ("LLH---", [4095,0], list(range(1,10)), 440000),
            ("HHL---", [4095,0], [1,5,9,10,11,12], 440000),
            ("LLLH--", [4095,15], list(range(1,14)), 500000),
            ("LLLHHH", [4095,4095], list(range(1,14))+[17,21], 620000)):
        request = {g["key"]:modes[t] for g,t in zip(app.GROUPS, code)}
        try:
            app.validate_requested({}, {"groups": request})
        except app.ApiError:
            if total <= 600000:
                raise
        else:
            if total > 600000:
                raise ValueError("missing bandwidth warning")
        raw, parsed = app.generate_platform(base, request)
        # Fixed variant removes idle slot and future resize reservations.
        def limit(m):
            p = int(m[2])
            if not 1 <= p <= 24:
                return m[0]
            speed = 25000 if code[(p-1)//4]=="L" else (int(m[3]) if p%4==1 else 0)
            return m[1]+str(speed)
        fixed = pattern.sub(limit, raw)
        if sum(int(m[3]) for m in pattern.finditer(fixed)) != total:
            raise ValueError("fixed reservation mismatch")
        for obj in (parsed, app.parse_platform_text(fixed)):
            ep = app.topology_endpoints(obj)
            enabled = {p["key"]: p["logical"] in active for p in ep}
            up, down, optics = app.port_admin_plan(obj, {"enabled":enabled})
            if (obj["total"],up,[a["mask"] for a in optics]) != (total,active,masks):
                raise ValueError("mixed port allocation")
            vlans = [{"id":1},{"id":100,"untagged":[k for k,v in enabled.items() if v]}]
            vlans += [{"id":200+p["logical"],"untagged":[p["key"]]} for p in ep
                      if p["logical"] in down]
            v = app.validate_vlan_config({"vlans":vlans},obj)
            cmds = app.vlan_commands(obj,v,reset=True)
            if code=="LLH---" and ("add vlan port 100 1..9" not in cmds or
                    "set port config 1..9 pvid 100" not in cmds or down != [13,17,21]):
                raise ValueError("mixed VLAN")
        print(code, active, masks, total, sum(int(m[3]) for m in pattern.finditer(raw)))


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
