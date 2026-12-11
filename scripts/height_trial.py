"""Measure a class-wide height bias; write an unverified local trial, never delete boxes.

python scripts/height_trial.py data --lot lo6 --fixed local/t4-current --out-dir local/height-trial-1
All measurements use boxes within 50 m. Only the selected class is shifted in the trial.
"""

import argparse
from copy import deepcopy
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.batch_checks import LotContext, SIZES, base, find_lots, read_lot


def summary(rows, dz=0.0):
    values = [r['offset_m'] + dz for r in rows if r['offset_m'] is not None]
    return dict(n=len(values), frames=len({r['frame'] for r in rows if r['offset_m'] is not None}),
                median_offset_m=statistics.median(values) if values else None,
                median_abs_offset_m=statistics.median(map(abs, values)) if values else None,
                over_30cm=sum(abs(v) > 0.3 for v in values),
                over_30cm_rate=sum(abs(v) > 0.3 for v in values) / len(values) if values else None)


def estimate(rows, peers):
    """Fit on earlier frames, leave later frames out; equal weight for peer lots."""
    frames = sorted({r['frame'] for r in rows})
    training_frames = frames[:-2]
    train = [r for r in rows if r['frame'] in training_frames]
    validation = [r for r in rows if r['frame'] not in training_frames]
    train_stats = summary(train)
    reference = [summary(p) for p in peers]
    reference = [p for p in reference if p['n'] >= 20 and p['frames'] >= 3]
    ready = train_stats['n'] >= 20 and train_stats['frames'] >= 3 and len(reference) >= 3
    peer_median = statistics.median(p['median_offset_m'] for p in reference) if reference else None
    dz = peer_median - train_stats['median_offset_m'] if ready else None
    offsets = [r['offset_m'] for r in train if r['offset_m'] is not None]
    median = train_stats['median_offset_m']
    same_sign = (sum(v > 0.3 if median > 0 else v < -0.3 for v in offsets) / len(offsets)
                 if offsets else None)
    candidate = bool(ready and abs(median) > 0.3 and same_sign >= 0.6 and abs(dz) > 0.2)
    return dict(status='trial_candidate' if candidate else 'not_triggered' if ready else 'insufficient_evidence',
                proposed_dz_m=dz, peer_lots=len(reference), peer_median_offset_m=peer_median,
                training_frames=training_frames, validation_frames=frames[-2:],
                training_same_sign_rate=same_sign, training_before=train_stats,
                training_after=summary(train, dz) if candidate else None,
                validation_before=summary(validation),
                validation_after=summary(validation, dz) if candidate else None,
                per_frame_before={f: summary([r for r in rows if r['frame'] == f]) for f in frames})


def shifted_document(doc, cls, dz):
    result = deepcopy(doc)
    count = 0
    for boxes in result['frames'].values():
        for box in boxes:
            # The class-wide transform includes boxes outside the fitting radius too.
            if box['label'] == cls:
                box['z'] += dz
                count += 1
    return result, count


def measure(lot_dir, path):
    boxes = read_lot(path)
    ctx = LotContext(lot_dir, boxes)
    doc = json.loads(path.read_text(encoding='utf-8'))
    rows = []
    for b in boxes:
        g = ctx.ground_z(b)
        raw = doc['frames'][b['frame']][int(b['box_id'][1:]) - 1]
        score = b['score']
        # Unknown confidence stays unknown; it must not be silently treated as zero.
        score = float(score) if score is not None else None
        if score is not None and (not math.isfinite(score) or not 0 <= score <= 1):
            raise ValueError(f"Invalid confidence: {path}, {b['frame']}, {b['box_id']}")
        rows.append(dict(frame=b['frame'], box_id=b['box_id'], pp_id=raw.get('pp_id', ''),
                         class_name=b['label'], range_m=math.hypot(b['x'], b['y']),
                         confidence=score, point_count=len(ctx.points_in(b)),
                         offset_m=base(b) - g if g is not None else None))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('data', type=Path)
    parser.add_argument('--lot', required=True)
    parser.add_argument('--class', dest='cls', choices=tuple(SIZES), default='Car')
    parser.add_argument('--fixed', type=Path, help='Use latest saved lot JSONs from this directory')
    parser.add_argument('--out-dir', type=Path, required=True, help='New directory; existing files are never overwritten')
    parser.add_argument('--low-confidence', type=float, default=0.3)
    parser.add_argument('--few-points', type=int, default=5)
    args = parser.parse_args()
    try:
        if not 0 <= args.low_confidence <= 1 or args.few_points < 1:
            raise ValueError('Confidence must be 0..1 and few-points must be positive')
        if args.out_dir.exists():
            raise ValueError('Choose a new out-dir; outputs are not overwritten')
        lots = find_lots(args.data, args.fixed)
        if args.lot not in lots:
            raise ValueError('Requested lot was not found')
        measured = {name: measure(folder, path) for name, (folder, path) in lots.items()}
        own = [r for r in measured[args.lot] if r['class_name'] == args.cls]
        peers = [[r for r in rows if r['class_name'] == args.cls]
                 for name, rows in measured.items() if name != args.lot]
        report = estimate(own, peers)
        report.update(lot=args.lot, class_name=args.cls, range_m=50,
                      deleted_boxes=0, visual_verification='pending',
                      caveat='Ground estimator bias and occlusion remain; held-out frames are not ground truth.',
                      inputs={name: dict(path=str(path), sha256=hashlib.sha256(path.read_bytes()).hexdigest())
                              for name, (_, path) in lots.items()})
        suspects = [dict(lot=name, **r) for name, rows in measured.items() for r in rows
                    if r['confidence'] is not None and r['confidence'] < args.low_confidence
                    and r['point_count'] < args.few_points]
        report['suspect_filter'] = dict(confidence_below=args.low_confidence,
                                        point_count_below=args.few_points, count=len(suspects), action='review_only')
        args.out_dir.mkdir(parents=True)
        if report['status'] == 'trial_candidate':
            doc = json.loads(lots[args.lot][1].read_text(encoding='utf-8'))
            fixed, count = shifted_document(doc, args.cls, report['proposed_dz_m'])
            output = args.out_dir / f'{args.lot}_fixed.json'
            output.write_text(json.dumps(fixed, ensure_ascii=False, indent=2) + '\n', encoding='utf-8', newline='\n')
            report.update(trial_file=str(output), changed_boxes=count,
                          transform_scope='all boxes of selected class, including beyond 50 m; no other fields changed')
        (args.out_dir / 'height_report.json').write_text(json.dumps(report, ensure_ascii=False, indent=2) + '\n',
                                                       encoding='utf-8', newline='\n')
        with (args.out_dir / 'low_confidence_few_points.csv').open('w', encoding='utf-8-sig', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['lot', 'frame', 'box_id', 'pp_id', 'class_name', 'range_m',
                                                  'confidence', 'point_count', 'offset_m'], lineterminator='\n')
            writer.writeheader()
            writer.writerows(suspects)
        print(json.dumps({k: v for k, v in report.items() if k not in ('inputs', 'per_frame_before')},
                         ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f'{exc}\n')


if __name__ == '__main__':
    main()
