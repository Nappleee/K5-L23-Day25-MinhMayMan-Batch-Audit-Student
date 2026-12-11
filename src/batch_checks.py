"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The three starter box rules are retained. Four lot rules implement audit_plan.md;
all measurements and insufficient-evidence statuses are retained even without an alert.
"""

import argparse
from collections import Counter
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0
MIN_BOXES = 20
MIN_FRAMES = 3
MIN_PEER_LOTS = 3
CAR_REFERENCE = dict(l=4.42, w=1.80, h=1.55)


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame."""

    def __init__(self, lot_dir, boxes):
        self.lot_dir = Path(lot_dir)
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}
        self._inside = {}
        self._ground = {}
        self.stats = {}
        self.peers = []

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        key = id(box)
        if key in self._inside:
            return self._inside[key]
        pts, u, v = self.footprint(box)
        self._inside[key] = pts[(u <= box["l"] / 2) & (v <= box["w"] / 2)
                                & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]
        return self._inside[key]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        key = id(box)
        if key in self._ground:
            return self._ground[key]
        self._ground[key] = self._estimate_ground(box)
        return self._ground[key]

    def _estimate_ground(self, box):
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def sufficient(boxes):
    return len(boxes) >= MIN_BOXES and len({b["frame"] for b in boxes}) >= MIN_FRAMES


def median_or_none(values):
    return float(statistics.median(values)) if values else None


def measure_classes(boxes, ctx):
    """Measure each class without turning missing evidence into a passing result."""
    result = {}
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        ground, offsets, vectors, vector_boxes, yaw_boxes = [], [], [], [], []
        angles, point_counts = [], []
        for box in group:
            g = ctx.ground_z(box)
            if g is not None:
                ground.append(box)
                offsets.append(base(box) - g)
            pts = ctx.points_in(box)
            point_counts.append(len(pts))
            if len(pts) >= MIN_BOXES:
                vectors.append(np.median(pts[:, :2], axis=0) - [box["x"], box["y"]])
                vector_boxes.append(box)
            if cls == "Cyclist":
                cars = [b for b in ctx.neighbors(box, 8) if b["label"] == "Car"]
                if cars:
                    car = min(cars, key=lambda b: (math.hypot(b["x"] - box["x"], b["y"] - box["y"]),
                                                   b["box_id"]))
                    angle = abs((box["yaw"] - car["yaw"] + math.pi) % math.tau - math.pi)
                    angles.append(angle)
                    yaw_boxes.append(box)
        vector = np.median(vectors, axis=0) if vectors else None
        norm = float(np.linalg.norm(vector)) if vector is not None else None
        aligned = (sum(float(np.dot(v, vector / norm)) > 0.30 for v in vectors) / len(vectors)
                   if norm is not None and norm > 0 else (0.0 if vectors else None))
        med_offset = median_or_none(offsets)
        same_sign = (sum(d > 0.30 if med_offset > 0 else d < -0.30 for d in offsets) / len(offsets)
                     if offsets else None)
        result[cls] = {
            "n": len(group), "frames": len({b["frame"] for b in group}), "eligible": sufficient(group),
            "median_dimensions": {k: median_or_none([b[k] for b in group]) for k in "lwh"},
            "outside_rate_by_edge": {k: sum(not lo <= b[k] <= hi for b in group) / len(group)
                                     for k, (lo, hi) in zip("lwh", SIZES[cls])},
            "inside_table_rate": sum(all(lo <= b[k] <= hi for k, (lo, hi) in zip("lwh", SIZES[cls]))
                                     for b in group) / len(group),
            "median_base": median_or_none([base(b) for b in group]), "reference_base": REF_BASE[cls],
            "ground": {"n": len(ground), "frames": len({b["frame"] for b in ground}),
                       "eligible": sufficient(ground), "median_offset": med_offset,
                       "same_sign_rate": same_sign},
            "centroid": {"n": len(vectors), "frames": len({b["frame"] for b in vector_boxes}),
                         "eligible": sufficient(vector_boxes),
                         "median_vector": vector.tolist() if vector is not None else None,
                         "norm": norm, "aligned_rate": aligned},
            "yaw": {"n": len(angles), "frames": len({b["frame"] for b in yaw_boxes}),
                    "eligible": sufficient(yaw_boxes),
                    "opposed_rate": sum(a > math.radians(135) for a in angles) / len(angles) if angles else None},
            "median_points": median_or_none(point_counts),
        }
    return result


def comparison(ctx, cls, metric=None):
    """Compare only with other lots having sufficient evidence for this metric."""
    own = ctx.stats.get(cls)
    own = own.get(metric) if own and metric else own
    peers = []
    for stats in ctx.peers:
        item = stats.get(cls)
        item = item.get(metric) if item and metric else item
        if item and item["eligible"]:
            peers.append(item)
    ready = bool(own and own["eligible"] and len(peers) >= MIN_PEER_LOTS)
    return own, peers, ready


def screening_result(kind, triggered, ready, **evidence):
    return {"flag": bool(triggered), "type": kind if triggered else "L-NONE",
            "evidence": dict(status="candidate_needs_review" if triggered else
                             "not_triggered" if ready else "insufficient_evidence", **evidence)}


def batch_rule_base(lot, ctx):
    own, peers, ready = comparison(ctx, "Car", "ground")
    peer = median_or_none([p["median_offset"] for p in peers])
    delta = abs(own["median_offset"] - peer) if ready else None
    flag = ready and abs(own["median_offset"]) > 0.30 and own["same_sign_rate"] >= 0.60 and delta > 0.20
    return screening_result("L-Z", flag, ready, class_name="Car", peer_lots=len(peers),
                       peer_median=peer, peer_delta=delta)


def batch_rule_size(lot, ctx):
    own, peers, ready = comparison(ctx, "Car")
    edges = {}
    for k in "lwh":
        peer = median_or_none([p["median_dimensions"][k] for p in peers])
        med = own["median_dimensions"][k] if own else None
        ref_delta = abs(med / CAR_REFERENCE[k] - 1) if own else None
        peer_delta = abs(med / peer - 1) if own and peer else None
        flag = bool(ready and ref_delta > 0.15 and peer_delta > 0.10 and own["outside_rate_by_edge"][k] >= 0.60)
        edges[k] = dict(reference_delta=ref_delta, peer_delta=peer_delta, peer_median=peer, triggered=flag)
    return screening_result("L-SIZE", any(v["triggered"] for v in edges.values()), ready,
                       class_name="Car", peer_lots=len(peers), edges=edges)


def batch_rule_yaw(lot, ctx):
    own, peers, ready = comparison(ctx, "Cyclist", "yaw")
    peer = median_or_none([p["opposed_rate"] for p in peers])
    delta = own["opposed_rate"] - peer if ready else None
    flag = ready and own["opposed_rate"] >= 0.60 and delta >= 0.20
    return screening_result("L-YAW", flag, ready, class_name="Cyclist", peer_lots=len(peers),
                       peer_median=peer, peer_delta=delta, camera_reviews_required=2)


def batch_rule_centroid(lot, ctx):
    own, peers, ready = comparison(ctx, "Car", "centroid")
    peer = median_or_none([p["norm"] for p in peers])
    delta = own["norm"] - peer if ready else None
    flag = ready and own["norm"] > 0.30 and own["aligned_rate"] >= 0.60 and delta > 0.15
    return screening_result("L-XY", flag, ready, class_name="Car", peer_lots=len(peers),
                       peer_median=peer, peer_delta=delta, limitation="Occlusion can bias the visible point centroid")


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    report, flags, table = [], [], []
    measured = {}
    # Compute all lots before evaluating rules so each comparison excludes its own lot.
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        ctx = LotContext(lot_dir, boxes)
        ctx.stats = measure_classes(boxes, ctx)
        measured[name] = (boxes, ctx)
    for name, (boxes, ctx) in measured.items():
        ctx.peers = [other.stats for key, (_, other) in measured.items() if key != name]
        codes = {cls: Counter() for cls in ctx.stats}
        for box in boxes:
            box_codes = set()
            for rule_name, rule in box_rules:
                found = rule(box, ctx)
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name) for code in found)
                box_codes.update(found)
            codes[box["label"]].update(box_codes)
        for cls, stats in ctx.stats.items():
            stats["box_flags"] = {f"E{i}": {"count": codes[cls][f"E{i}"] if i in (2, 3, 6) else None,
                                                 "total": stats["n"],
                                                 "rate": codes[cls][f"E{i}"] / stats["n"] if i in (2, 3, 6) else None,
                                                 "implemented": i in (2, 3, 6)} for i in range(1, 9)}
        results = {}
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            results[rule_name] = result
        evidence = {"class_stats": ctx.stats, "rules": results, "range_m": MAX_RANGE,
                    "screening_only": True, "minimum_boxes": MIN_BOXES, "minimum_frames": MIN_FRAMES}
        if "Car" in ctx.stats:
            evidence["median_base_car"] = ctx.stats["Car"]["median_base"]
        entries = [{"lot": name, "flag": True, "type": r["type"], "evidence": evidence, "rule": n}
                   for n, r in results.items() if r["flag"]]
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": evidence}])
        table.extend(class_table(name, boxes))
    return report, flags, table


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle, lineterminator="\n")
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
