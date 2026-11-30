"""Mechanism-level diagnostics for the A/B/C gap (no new method, only ablations).

Question: why does the joint fit end up *worse* than the depth-box initialisation and a
category median? Each variant removes exactly one mechanism so the cause can be attributed.
All variants share the same scenes, factors, solver and metric; only the listed component
changes. Nothing here may be reported as a method result.
"""
import argparse
import copy
import json
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from geofactor import problem, solve  # noqa: E402
from geofactor.evaluate import sizes  # noqa: E402


def variant_scene(raw, variant, cfg):
    scene = copy.deepcopy(raw)
    if variant == "all":
        return scene
    if variant == "no_camera":
        scene["factors"] = [f for f in scene["factors"] if f["kind"] != "camera"]
        return scene
    if variant == "fix_pose":
        for f in scene["factors"]:
            if f["kind"] == "camera":
                f["sigma"] = [1e-4] * 3 + [1e-5] * 3
        return scene
    if variant.startswith("no_"):
        drop = {"no_silhouette": "silhouette", "no_points": "points", "no_plan": "plan_point",
                "no_prior": "size_prior", "no_floor": "floor"}.get(variant)
        if drop is None:
            raise ValueError(variant)
        scene["factors"] = [f for f in scene["factors"] if f["kind"] != drop]
        return scene
    if variant == "oracle_init":
        for o, g in zip(scene["objects"], scene["gt"]):
            q = np.asarray(o["q"], float)
            q[3:6] = np.log(g["size_m"]); q[:3] = g["center_m"]; q[6] = g["yaw_rad"]
            o["q"] = q.tolist()
        return scene
    raise ValueError(variant)


def run_variant(raw, cfg, variant):
    scene = variant_scene(raw, variant, cfg)
    p = problem.Problem(scene)
    ids = [f["id"] for f in p.factors]
    out = solve.fit(p, ids, cfg)
    pred = p.export(out.x)
    m = sizes(pred, scene["gt"])
    poses = np.array([p.pose(out.x, v["id"]) for v in p.views])
    poses0 = np.array([p.pose(p.x0, v["id"]) for v in p.views])
    return {"mape": m["mape"], "length": m["mape_length"], "width": m["mape_width"],
            "height": m["mape_height"], "within10": m["within10"],
            "camera_shift_m": float(np.abs(poses[:, :3] - poses0[:, :3]).mean()),
            "cost": float(out.cost), "success": bool(out.success)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", required=True)
    ap.add_argument("--config", default="configs/p0.json")
    ap.add_argument("--split", default="test")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--out", required=True)
    ap.add_argument("--variants", default="init,all,no_camera,fix_pose,no_silhouette,no_points,"
                                        "no_plan,no_prior,no_floor,oracle_init")
    args = ap.parse_args()
    cfg = json.loads(Path(args.config).read_text())
    ds = Path(args.dataset)
    manifest = json.loads((ds / "manifest.json").read_text())
    scenes = manifest["splits"][args.split]
    if args.limit:
        scenes = scenes[:args.limit]
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    variants = args.variants.split(",")
    table = {}
    for v in variants:
        rows = []
        for s in scenes:
            path = Path(s["dir"]) / "scene.json"
            if not path.exists():
                continue
            raw = json.loads(path.read_text(encoding="utf8"))
            try:
                if v == "init":
                    p = problem.Problem(raw)
                    m = sizes(p.export(p.x0), raw["gt"])
                    rows.append({"mape": m["mape"], "length": m["mape_length"], "width": m["mape_width"],
                                 "height": m["mape_height"], "within10": m["within10"],
                                 "camera_shift_m": 0.0, "cost": None, "success": True})
                else:
                    rows.append(run_variant(raw, cfg, v))
            except Exception as e:  # noqa: BLE001
                rows.append({"error": f"{type(e).__name__}: {e}"})
        ok = [r for r in rows if "error" not in r and r.get("mape") is not None]
        table[v] = {"n": len(ok),
                    **{k: (float(np.mean([r[k] for r in ok])) if ok else None)
                       for k in ("mape", "length", "width", "height", "within10", "camera_shift_m")},
                    "failures": sum(1 for r in rows if "error" in r), "rows": rows}
        print(f"{v:14s} n={table[v]['n']} MAPE={table[v]['mape'] and round(table[v]['mape']*100,2)} "
              f"L/W/H={table[v]['length'] and round(table[v]['length']*100,1)}/"
              f"{table[v]['width'] and round(table[v]['width']*100,1)}/"
              f"{table[v]['height'] and round(table[v]['height']*100,1)} "
              f"cam={table[v]['camera_shift_m'] and round(table[v]['camera_shift_m'],3)}m")
    (out / "diagnostics.json").write_text(json.dumps(table, indent=2, default=float))
    lines = ["| variant | n | MAPE | length | width | height | within10 | camera shift (m) |",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    for v, r in table.items():
        f = lambda k, sc=100: f"{r[k]*sc:.2f}" if r.get(k) is not None else "-"
        lines.append(f"| {v} | {r['n']} | {f('mape')} | {f('length')} | {f('width')} | "
                     f"{f('height')} | {f('within10')} | " +
                     (f"{r['camera_shift_m']:.3f}" if r.get('camera_shift_m') is not None else "-") + " |")
    (out / "table.md").write_text("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
