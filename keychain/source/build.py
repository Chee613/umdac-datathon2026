"""Build the UMDAC keychain (Bambu Studio 3MF, A1 mini) into ../ . Adapted from reWatt-deck/qr-3d-print.

    python build.py [name filter]      (needs: numpy shapely manifold3d segno fonttools, Bambu Studio installed)

AMS files use four filaments: 1 white (QR face + rim), 2 black (body, seen through the QR), 3 purple (logo),
4 pink (logo, blended in from the right). "no-AMS" files are one filament with an
automatic pause where the colour changes: swap the spool, then resume.
"""
import json, pathlib, re, subprocess, sys, tempfile, zipfile
import numpy as np
import models as M
from shapes import mesh

OUT = pathlib.Path(__file__).resolve().parents[1]
BAMBU = pathlib.Path(r"C:\Program Files\Bambu Studio\bambu-studio.exe")
PROF = BAMBU.parent/"resources/profiles/BBL"
HEX = {"white": "#FFFFFF", "black": "#1A1A1C", "purple": "#8E44C8", "pink": "#F06BB4"}
EXTR = {"white": 1, "black": 2, "purple": 3, "pink": 4}
BED = 180.0
NS = "http://schemas.openxmlformats.org/package/2006"


def preset(kind, name):
    """A system preset with everything it inherits or includes, flattened."""
    d = json.loads((PROF/kind/f"{name}.json").read_text(encoding="utf-8"))
    base = preset(kind, d["inherits"]) if d.get("inherits") else {}
    for inc in d.get("include", []) or []:
        base.update(preset(kind, inc))
    base.update({k: v for k, v in d.items() if k not in ("inherits", "include")})
    return base


def settings(tmp):
    mc = preset("machine", "Bambu Lab A1 mini 0.4 nozzle")
    pr = preset("process", "0.20mm Standard @BBL A1M")
    fl = preset("filament", "Generic PLA @BBL A1M")
    pr.update({"wall_generator": "arachne", "enable_support": "0",       # arachne: crisp small letters
               "wipe_tower_x": ["15"], "wipe_tower_y": ["9"]})           # purge tower on the A1 mini's small bed
    out = []
    for n, d in (("machine", mc), ("process", pr)):
        d["from"] = "system"; p = tmp/f"{n}.json"; p.write_text(json.dumps(d), encoding="utf-8"); out.append(p)
    fils = {}
    for c, h in HEX.items():
        d = dict(fl, default_filament_colour=[h], filament_colour=[h]); d["from"] = "system"
        fils[c] = tmp/f"fil-{c}.json"; fils[c].write_text(json.dumps(d), encoding="utf-8")
    return out, fils


def write_3mf(path, objects, ams, pause_z=None, project=None):
    """objects = [(name, {part: (colour, Manifold)}, (x, y))], all on one plate."""
    res, build, cfg, oid = [], [], [], 1
    for name, parts, (px, py) in objects:
        comps, pcfg = [], []
        for pn, (col, man) in parts.items():
            v, f = mesh(man)
            vs = "".join(f'<vertex x="{a:.5f}" y="{b:.5f}" z="{c:.5f}"/>' for a, b, c in v)
            ts = "".join(f'<triangle v1="{a}" v2="{b}" v3="{c}"/>' for a, b, c in f)
            res.append(f'<object id="{oid}" type="model"><mesh><vertices>{vs}</vertices>'
                       f'<triangles>{ts}</triangles></mesh></object>')
            comps.append(f'<component objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 0 0 0"/>')
            pcfg.append(f'<part id="{oid}" subtype="normal_part"><metadata key="name" value="{pn}"/>'
                        f'<metadata key="extruder" value="{EXTR[col] if ams else 1}"/></part>')
            oid += 1
        res.append(f'<object id="{oid}" type="model"><components>{"".join(comps)}</components></object>')
        build.append(f'<item objectid="{oid}" transform="1 0 0 0 1 0 0 0 1 {px:.4f} {py:.4f} 0" printable="1"/>')
        cfg.append(f'<object id="{oid}"><metadata key="name" value="{name}"/><metadata key="extruder" value="1"/>'
                   f'{"".join(pcfg)}</object>')
        oid += 1
    head = '<?xml version="1.0" encoding="UTF-8"?>'
    model = (head + '<model unit="millimeter" xml:lang="en-US" '
             'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
             'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021">'
             + ('<metadata name="Application">BambuStudio-02.08.02.61</metadata>'
                '<metadata name="BambuStudio:3mfVersion">1</metadata>' if project else "") +
             f'<resources>{"".join(res)}</resources><build>{"".join(build)}</build></model>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", head + f'<Types xmlns="{NS}/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                   '<Default Extension="model" ContentType="application/vnd.ms-package.3dmanufacturing-3dmodel+xml"/></Types>')
        z.writestr("_rels/.rels", head + f'<Relationships xmlns="{NS}/relationships"><Relationship '
                   'Target="/3D/3dmodel.model" Id="rel-1" '
                   'Type="http://schemas.microsoft.com/3dmanufacturing/2013/01/3dmodel"/></Relationships>')
        z.writestr("3D/3dmodel.model", model)
        z.writestr("Metadata/model_settings.config", f'{head}<config>{"".join(cfg)}</config>')
        if project:
            z.writestr("Metadata/project_settings.config", project)
        if pause_z:
            z.writestr("Metadata/custom_gcode_per_layer.xml", pauses(pause_z if isinstance(pause_z, tuple) else (pause_z,)))


def pauses(zs):
    layers = "".join(f'<layer top_z="{z}" type="1" extruder="1" color="" extra="" gcode="M400 U1"/>' for z in zs)
    return ('<?xml version="1.0" encoding="utf-8"?><custom_gcodes_per_layer><plate><plate_info id="1"/>'
            f'{layers}<mode value="SingleExtruder"/></plate></custom_gcodes_per_layer>')


def center(parts, at):
    bb = np.array([m.bounding_box() for _, m in parts.values()])
    return (at[0] - (bb[:, 0].min() + bb[:, 3].max())/2, at[1] - (bb[:, 1].min() + bb[:, 4].max())/2)


def jobs():
    """(folder, file name, objects, AMS?, pause at the first layer of the new colour)"""
    def put(n, p, at=(BED/2, BED/2)): return n, p, center(p, at)
    yield ".", "umdac-keychain_AMS", [put("umdac-keychain", M.keychain_one_piece())], True, None
    yield ".", "umdac-keychain_no-AMS", [put("umdac-keychain", M.keychain_no_ams())], False, (1.0, 3.0)


def bambu(args, cwd):
    return subprocess.run([str(BAMBU), *map(str, args)], capture_output=True, text=True, errors="replace", cwd=cwd)


def project_settings(tmp, mach, proc, fl):
    """Let Bambu Studio itself write the complete project settings, from a small stand-in print."""
    seed = tmp/f"seed-{len(fl)}-{fl[0].stem}.3mf"
    if not seed.exists():
        stand_in = M.keychain_one_piece()
        write_3mf(tmp/"stand-in.3mf", [("stand-in", stand_in, center(stand_in, (90, 110)))], len(fl) > 1)
        bambu(["--load-settings", f"{mach};{proc}", "--load-filaments", ";".join(map(str, fl)),
               "--slice", "0", "--outputdir", tmp, "--export-3mf", seed.name, tmp/"stand-in.3mf"], tmp)
    return json.loads(zipfile.ZipFile(seed).read("Metadata/project_settings.config"))


def pause_at(g):
    """Heights of the layers that begin with our pause, read back from the sliced G-code."""
    out, z = [], 0.0
    for line in g.splitlines():
        if line.startswith("; Z_HEIGHT:"): z = float(line.split(":")[1])
        if line.startswith("M400 U1") and 0 < z: out.append(z)
    return out


if __name__ == "__main__":
    only = sys.argv[1] if len(sys.argv) > 1 else ""
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        tmp = pathlib.Path(t); (mach, proc), fils = settings(tmp)
        for folder, name, objs, ams, pause in jobs():
            if only not in name: continue
            (OUT/folder).mkdir(exist_ok=True)
            sliced = tmp/f"{name}-sliced.3mf"
            dst = OUT/folder/f"{name}.3mf"
            # what the spool holds when a no-AMS print starts
            first = "black" if "city" in folder or name == "stand-base" else "white"
            fl = [fils[c] for c in (tuple(HEX) if ams else (first,))]
            cfg = project_settings(tmp, mach, proc, fl)
            if "booth" in name: cfg.update({"enable_prime_tower": "0"})   # no room: the A1 mini purges into its chute
            else: cfg.update({"wipe_tower_x": ["5" if "plate" in name else "15"]})
            cfg.update({
                        **({} if "booth" in name else {"wipe_tower_y": ["75" if "plate" in name else "9"]}), "curr_bed_type": "Textured PEI Plate", "filament_colour": [HEX[c] for c in (tuple(HEX) if ams else (first,))]})
            # the project file that gets delivered, sliced exactly as it will be opened
            write_3mf(dst, objs, ams, pause, json.dumps(cfg, indent=1))
            r = bambu(["--slice", "0", "--outputdir", tmp, "--export-3mf", sliced.name, dst], tmp)
            if not sliced.exists():
                print(name, "SLICE FAILED", r.returncode, (tmp/"result.json").read_text()[:200], flush=True); continue
            z = zipfile.ZipFile(sliced); g = z.read("Metadata/plate_1.gcode").decode(errors="replace")
            info = z.read("Metadata/slice_info.config").decode()
            mins = int(re.search(r'key="prediction" value="(\d+)"', info)[1])//60
            print(f"{name}: {mins} min, {re.search(r'key=.weight. value=.([0-9.]+)', info)[1]} g,"
                  f" filament loads {len(re.findall(r'^M620 S[0-9]+A', g, re.M))}, pause before z {pause_at(g)},"
                  f" used {re.findall(r'<filament id=.([0-9]+)[^>]*used_g=.([0-9.]+)', info)},"
                  f" warnings {re.findall('<warning[^>]*', info)}", flush=True)
