import math
import random
import time

import pandas as pd


EPS = 1e-9


def get_box_attr(box, attr, default=None):
    if isinstance(box, dict):
        return box.get(attr, default)
    return getattr(box, attr, default)


def _box_dimensions(box):
    return float(get_box_attr(box, "width")), float(get_box_attr(box, "depth"))


def _effective_dimensions(box, rotation):
    width, depth = _box_dimensions(box)
    if int(rotation) == 1:
        return width, depth
    return depth, width


def decode_sequence_pair(boxes, seq_p, seq_n, rotations):
    box_map = {get_box_attr(box, "id"): box for box in boxes}
    pos_n = {box_id: i for i, box_id in enumerate(seq_n)}

    x = {box_id: 0.0 for box_id in seq_p}
    y = {box_id: 0.0 for box_id in seq_p}
    eff_w = {}
    eff_d = {}

    for box_id in seq_p:
        eff_w[box_id], eff_d[box_id] = _effective_dimensions(
            box_map[box_id], rotations[box_id]
        )

    for i, left_id in enumerate(seq_p):
        for right_id in seq_p[i + 1:]:
            if pos_n[left_id] < pos_n[right_id]:
                x[right_id] = max(x[right_id], x[left_id] + eff_w[left_id])
            else:
                y[right_id] = max(y[right_id], y[left_id] + eff_d[left_id])

    used_width = max(x[box_id] + eff_w[box_id] for box_id in seq_p)
    used_depth = max(y[box_id] + eff_d[box_id] for box_id in seq_p)

    placements = []
    for box_id in seq_p:
        placements.append({
            "id": box_id,
            "x": x[box_id],
            "y": y[box_id],
            "width": float(get_box_attr(box_map[box_id], "width")),
            "depth": float(get_box_attr(box_map[box_id], "depth")),
            "rotation": int(rotations[box_id]),
            "eff_w": eff_w[box_id],
            "eff_d": eff_d[box_id],
        })

    return placements, used_width, used_depth


def check_inside_bin(placements, bin_width, bin_depth):
    for box in placements:
        if box["x"] < -EPS or box["y"] < -EPS:
            return False
        if box["x"] + box["eff_w"] > bin_width + EPS:
            return False
        if box["y"] + box["eff_d"] > bin_depth + EPS:
            return False
    return True


def check_no_overlap(placements):
    for i, a in enumerate(placements):
        for b in placements[i + 1:]:
            overlap_x = min(a["x"] + a["eff_w"], b["x"] + b["eff_w"]) - max(a["x"], b["x"])
            overlap_y = min(a["y"] + a["eff_d"], b["y"] + b["eff_d"]) - max(a["y"], b["y"])
            if overlap_x > EPS and overlap_y > EPS:
                return False
    return True


def evaluate_solution(placements, used_width, used_depth, bin_width, bin_depth):
    overflow = max(0.0, used_width - bin_width) + max(0.0, used_depth - bin_depth)
    if overflow <= EPS:
        objective = used_width * used_depth + 0.01 * (used_width + used_depth)
    else:
        objective = 1e6 * overflow + used_width * used_depth
    return objective, overflow


def _initial_states(box_ids, random_state):
    yield list(box_ids), list(box_ids)
    yield list(box_ids), list(reversed(box_ids))

    p = list(box_ids)
    n = list(box_ids)
    random_state.shuffle(p)
    random_state.shuffle(n)
    yield p, n


def _neighbor(seq_p, seq_n, rotations, allow_rotation, random_state):
    p = list(seq_p)
    n = list(seq_n)
    r = dict(rotations)
    size = len(p)

    if size < 2:
        if size == 1 and allow_rotation:
            box_id = p[0]
            r[box_id] = 1 - int(r[box_id])
        return p, n, r

    move_type = random_state.randrange(6 if allow_rotation else 5)

    if move_type == 0:
        i, j = random_state.sample(range(size), 2)
        p[i], p[j] = p[j], p[i]
    elif move_type == 1:
        i, j = random_state.sample(range(size), 2)
        n[i], n[j] = n[j], n[i]
    elif move_type == 2:
        i, j = random_state.sample(range(size), 2)
        p[i], p[j] = p[j], p[i]
        n[i], n[j] = n[j], n[i]
    elif move_type == 3:
        i, j = sorted(random_state.sample(range(size), 2))
        p[i:j + 1] = reversed(p[i:j + 1])
    elif move_type == 4:
        i, j = sorted(random_state.sample(range(size), 2))
        n[i:j + 1] = reversed(n[i:j + 1])
    else:
        box_id = random_state.choice(p)
        r[box_id] = 1 - int(r[box_id])

    return p, n, r


def pack_layer_sequence_pair_sa(
    boxes,
    bin_width,
    bin_depth,
    allow_rotation=True,
    time_limit=2.0,
    max_iter=5000,
    random_seed=None,
):
    if isinstance(boxes, pd.DataFrame):
        box_records = boxes.to_dict("records")
    else:
        box_records = list(boxes)

    if len(box_records) == 0:
        return {
            "success": True,
            "placements": [],
            "used_width": 0.0,
            "used_depth": 0.0,
            "utilization": 0.0,
            "objective": 0.0,
            "method": "sequence_pair_sa",
        }

    box_ids = [get_box_attr(box, "id") for box in box_records]
    random_state = random.Random(random_seed)

    for box in box_records:
        width, depth = _box_dimensions(box)
        fits_normal = width <= bin_width + EPS and depth <= bin_depth + EPS
        fits_rotated = depth <= bin_width + EPS and width <= bin_depth + EPS
        if not fits_normal and not (allow_rotation and fits_rotated):
            return {
                "success": False,
                "placements": [],
                "used_width": float("inf"),
                "used_depth": float("inf"),
                "utilization": 0.0,
                "objective": float("inf"),
                "method": "sequence_pair_sa",
            }

    start_t = time.process_time()
    best = None
    best_feasible = None
    restart = 0

    while time.process_time() - start_t <= time_limit:
        if restart < 3:
            seq_p, seq_n = list(_initial_states(box_ids, random_state))[restart]
        else:
            seq_p = list(box_ids)
            seq_n = list(box_ids)
            random_state.shuffle(seq_p)
            random_state.shuffle(seq_n)

        rotations = {}
        for box in box_records:
            box_id = get_box_attr(box, "id")
            width, depth = _box_dimensions(box)
            if allow_rotation and depth <= bin_width + EPS and width <= bin_depth + EPS:
                rotations[box_id] = random_state.randrange(2)
            else:
                rotations[box_id] = 1

        placements, used_width, used_depth = decode_sequence_pair(
            box_records, seq_p, seq_n, rotations
        )
        objective, overflow = evaluate_solution(
            placements, used_width, used_depth, bin_width, bin_depth
        )

        current = (seq_p, seq_n, rotations, placements, used_width, used_depth, objective, overflow)
        temperature = 100.0

        for _ in range(max_iter):
            if time.process_time() - start_t > time_limit:
                break

            cand_p, cand_n, cand_r = _neighbor(
                current[0], current[1], current[2], allow_rotation, random_state
            )
            cand_placements, cand_w, cand_d = decode_sequence_pair(
                box_records, cand_p, cand_n, cand_r
            )
            cand_obj, cand_overflow = evaluate_solution(
                cand_placements, cand_w, cand_d, bin_width, bin_depth
            )

            if cand_obj < current[6] or random_state.random() < math.exp(
                (current[6] - cand_obj) / max(temperature, EPS)
            ):
                current = (
                    cand_p, cand_n, cand_r,
                    cand_placements, cand_w, cand_d,
                    cand_obj, cand_overflow,
                )

            if best is None or current[6] < best[6]:
                best = current

            if current[7] <= EPS:
                if best_feasible is None or current[6] < best_feasible[6]:
                    best_feasible = current
                break

            temperature *= 0.997

        restart += 1

        if best_feasible is not None:
            break

    selected = best_feasible if best_feasible is not None else best
    if selected is None:
        return None

    placements = selected[3]
    used_width = selected[4]
    used_depth = selected[5]
    objective = selected[6]
    overflow = selected[7]
    success = (
        overflow <= EPS
        and check_inside_bin(placements, bin_width, bin_depth)
        and check_no_overlap(placements)
    )
    utilization = sum(box["eff_w"] * box["eff_d"] for box in placements) / (
        float(bin_width) * float(bin_depth)
    )

    return {
        "success": success,
        "placements": placements if success else [],
        "used_width": used_width,
        "used_depth": used_depth,
        "utilization": utilization,
        "objective": objective,
        "method": "sequence_pair_sa",
    }
