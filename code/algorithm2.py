#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Apr 30 18:59:55 2023

@author: dingtianrong
"""

import TSP
import config
import maxrects
import algorithm1
import pandas as pd
import numpy as np
import networkx as nx
import itertools
import sequence_pair_sa

DIST_TOL = 1e-9

# Keep the layer-best rule, but allow several accepted moves within the same adjacent layer pair.
MOVE_LAYER_PAIR_MAX_ACCEPTS = 2
CLUSTER_EXCHANGE_MAX_ACCEPTS = 2
# Maximum number of distinct swap candidates receiving a preliminary
# picking-distance evaluation per adjacent-layer pair. The priority and spatial
# generation stages share this budget.
CLUSTER_EXCHANGE_MAX_PAIR_EVALS_PER_LAYER_PAIR = 23
# Maximum number of global swap candidates sent to pallet repacking per swap iteration.
CLUSTER_EXCHANGE_MAX_REPACKS = 4

def new_layer_locs(p_result, p_locs):
    # generate new id for locations
    new_loc = pd.merge(p_locs, p_result[['id', 'layer_id', 'class']], on='id', how='left')
    new_loc.loc[0, 'layer_id'] = -1
    new_loc = new_loc[['x', 'y', 'layer_id', 'class']].drop_duplicates()
    new_loc.sort_values(by='layer_id', inplace=True)
    new_loc['loc_id'] = np.arange(len(new_loc))
    loc_items = {}
    loc_class = {}
    p_add_loc = pd.merge(
        p_result[['id', 'layer_id', 'class']], p_locs, on='id', how='left')
    p_add_loc = pd.merge(p_add_loc, new_loc, on=[
                         'x', 'y', 'layer_id', 'class'], how='left')
    for loc_id, group in p_add_loc.groupby('loc_id', sort=False):
        loc_items[loc_id] = group['id'].tolist()
        loc_class[loc_id] = list(set(group['class']))
    add_end_locs = TSP.add_endpoints(new_loc[['x', 'y', 'loc_id']],
                                     config.SHELF_ROWS*config.UNIT_SHELF_DEPTH +
                                     (config.HORIZ_AISLES-0.5) *
                                     config.HORIZ_AISLE_DEPTH,
                                     config.HORIZ_AISLE_DEPTH/2)
    new_loc = pd.merge(
        add_end_locs, new_loc[['loc_id', 'layer_id']], on='loc_id', how='left')
    return new_loc, loc_items, loc_class


def start_end_loc(l, new_loc):
    if l == 0:  # start at depot
        start_locs = [0]
    else:
        start_locs = new_loc.loc[new_loc['layer_id'] == l - 1, 'loc_id'].tolist()

    if l == new_loc['layer_id'].max() + 1:  # last picking location back to depot
        end_locs = [0]
    else:
        end_locs = new_loc.loc[new_loc['layer_id'] == l, 'loc_id'].tolist()
    return start_locs, end_locs


def filt_locs_l(s_e_locs, end_locs, locs_coord):
    filt_locs = locs_coord[locs_coord.loc_id.isin(s_e_locs+end_locs)]
    aisle_endpoints = locs_coord[locs_coord.y.isin([
        config.HORIZ_AISLE_DEPTH / 2,
        config.SHELF_ROWS * config.UNIT_SHELF_DEPTH
        + (config.HORIZ_AISLES - 0.5) * config.HORIZ_AISLE_DEPTH,
    ])]
    aisle_endpoints = aisle_endpoints[
        aisle_endpoints.x.isin(filt_locs['x'])
    ]
    filt_locs = pd.concat([filt_locs, aisle_endpoints]).drop_duplicates()
    return filt_locs[['x', 'y', 'loc_id']].rename(
        columns={'loc_id': 'id'}
    ).reset_index(drop=True)


def _build_layer_links(p_locs, layer_id):
    start_locs, end_locs = start_end_loc(layer_id, p_locs)
    rows = []
    for start_loc in start_locs:
        filt_locs = filt_locs_l(
            [start_loc, end_locs[0]], end_locs, p_locs
        )
        for end_loc in end_locs:
            endpoints = [start_loc, end_loc]
            rows.append([TSP.get_dis(filt_locs, endpoints), start_loc, end_loc])
    return pd.DataFrame(rows, columns=['dis', 'parent_id', 'loc_id'])


def all_links_loc(p_result, p_locs):
    locs_coord, loc_items, loc_class = new_layer_locs(p_result, p_locs)
    all_links = []

    for layer_id in range(
            int(p_result['layer_id'].min()),
            int(p_result['layer_id'].max()) + 2):
        all_links.append(_build_layer_links(locs_coord, layer_id))
    return all_links, locs_coord, loc_items, loc_class


def get_optimal_dis(all_links, no_locs):
    graph = nx.DiGraph()
    target = no_locs + 1
    for layer_id, layer_edges in enumerate(all_links):
        is_last_layer = layer_id == len(all_links) - 1
        for edge in layer_edges.itertuples(index=False):
            graph.add_edge(
                edge.parent_id,
                target if is_last_layer else edge.loc_id,
                weight=edge.dis,
            )
    return nx.single_source_dijkstra(graph, 0, target)

def get_packing_dis(p_result, p_locs):
    all_links, p_locs, loc_items, loc_class = all_links_loc(p_result, p_locs)
    dis, path = get_optimal_dis(all_links, len(loc_items))
    return all_links, dis, path, p_locs, loc_items, loc_class


# single side(back layer)/double side(front and back layer)
def update_layers_links(all_links, p_locs, id_l, mode):
    if mode == 'double':
        layer_ids = range(id_l, id_l + 2)
    elif mode == 'single':  # update the later layer
        layer_ids = (id_l + 1,)

    for layer_id in layer_ids:
        all_links[int(layer_id)] = _build_layer_links(p_locs, layer_id)
    return all_links


def feas_stabi_vol(packing):
    min_layer = int(packing['layer_id'].min())
    max_layer = int(packing['layer_id'].max())
    for layer_id in range(min_layer, max_layer):
        layer = packing[packing['layer_id'] == layer_id]
        utilization = layer['volume'].sum() / (
            config.PALLET_WIDTH * config.PALLET_DEPTH * layer['height'].max()
        )
        if utilization <= config.VOL_LB:
            return False
    return True


def class_priority_rank(value):
    if pd.isna(value):
        return np.inf
    if isinstance(value, (int, float, np.integer, np.floating)):
        return int(value)

    text = str(value).strip().upper().replace(" ", "")
    if len(text) == 0:
        return np.inf
    if text.isdigit():
        return int(text)
    if text.startswith("C_") and text[2:].isdigit():
        return int(text[2:])
    if text.startswith("C") and text[1:].isdigit():
        return int(text[1:])

    letters = [ch for ch in text if ch.isalpha()]
    if len(letters) > 0:
        return ord(letters[0]) - ord('A') + 1
    return np.inf


def check_pack_class_feas(new_p):
    if new_p is None or len(new_p) == 0:
        return True

    priority_level_col = 'layer_id' if 'layer_id' in new_p.columns else 'z'
    class_rows = new_p[[priority_level_col, 'class']].copy()
    class_rows['_rank'] = class_rows['class'].map(class_priority_rank)
    if class_rows['_rank'].isna().any() or np.isinf(class_rows['_rank']).any():
        return False

    rows = class_rows[[priority_level_col, '_rank']].to_numpy(dtype=float)
    rows = rows[np.argsort(rows[:, 0], kind='stable')]
    levels = rows[:, 0]
    ranks = rows[:, 1]
    min_rank_suffix = np.minimum.accumulate(ranks[::-1])[::-1]
    for level, rank in rows:
        first_higher = np.searchsorted(
            levels, level + DIST_TOL, side='right'
        )
        if (
            first_higher < len(rows)
            and rank > min_rank_suffix[first_higher] + DIST_TOL
        ):
            return False
    return True


def sequence_pair_input_orders(items):
    ordered_items = []
    seen = set()

    def add_order(df):
        key = tuple(df['id'])
        if key in seen:
            return
        seen.add(key)
        ordered_items.append(df.reset_index(drop=True))

    add_order(items.sort_values(by=['id']))
    add_order(items)
    add_order(
        items.assign(_area=items['width'] * items['depth'])
        .sort_values(by=['_area', 'height', 'id'], ascending=[False, False, True])
        .drop(columns=['_area'])
    )
    add_order(
        items.assign(_long=items[['width', 'depth']].max(axis=1))
        .sort_values(by=['_long', 'id'], ascending=[False, True])
        .drop(columns=['_long'])
    )
    if 'class' in items.columns:
        add_order(items.sort_values(by=['class', 'id']))

    return ordered_items


def sequence_pair_pack_layer(items, layer_id, z_offset):
    result = None
    for ordered_items in sequence_pair_input_orders(items):
        for seed in (6, 2, 4, 1, 0, 3, 5):
            result = sequence_pair_sa.pack_layer_sequence_pair_sa(
                ordered_items,
                config.PALLET_WIDTH,
                config.PALLET_DEPTH,
                allow_rotation=True,
                time_limit=1.0,
                max_iter=8000,
                random_seed=seed,
            )
            if result is not None and result.get('success') is True:
                break
        if result is not None and result.get('success') is True:
            break

    if result is None or result.get('success') is not True:
        return None

    item_map = items.set_index('id').to_dict('index')
    rows = []
    for placed in result['placements']:
        item = item_map[placed['id']]
        row = {
            'id': placed['id'],
            **item,
            'x': placed['x'],
            'y': placed['y'],
            'z': z_offset,
            'width': float(item['width']),
            'depth': float(item['depth']),
            'height': float(item['height']),
            'layer_id': layer_id,
            'rotation': int(placed['rotation']),
        }
        rows.append(row)
    return pd.DataFrame(rows)


def _packing_is_feasible(packing):
    return bool(
        max(packing['z'] + packing['height']) <= config.PALLET_HEIGHT
        and check_pack_class_feas(packing)
        and feas_stabi_vol(packing)
    )


def first_infeasible_maxrects_layer(packing, z_offset):
    """Return the first local layer involved in an infeasible packing."""
    if packing is None or len(packing) == 0:
        return 0

    failing_layers = []
    min_layer = int(packing['layer_id'].min())
    max_layer = int(packing['layer_id'].max())

    over_height = packing.loc[
        packing['z'] + z_offset + packing['height']
        > config.PALLET_HEIGHT + DIST_TOL,
        'layer_id',
    ]
    if len(over_height) > 0:
        failing_layers.append(int(over_height.min()))

    for layer_id in range(min_layer, max_layer):
        layer = packing[packing['layer_id'] == layer_id]
        utilization = layer['volume'].sum() / (
            config.PALLET_WIDTH
            * config.PALLET_DEPTH
            * layer['height'].max()
        )
        if utilization <= config.VOL_LB:
            failing_layers.append(layer_id)
            break

    class_ranks = packing['class'].map(class_priority_rank)
    for layer_id in range(min_layer, max_layer + 1):
        current = class_ranks[packing['layer_id'] == layer_id]
        higher = class_ranks[packing['layer_id'] > layer_id]
        if len(higher) > 0 and current.max() > higher.min():
            failing_layers.append(layer_id)
            break

    return min(failing_layers) if failing_layers else min_layer


def repair_failed_maxrects_layer(
        upd_source, cand_seq, start_layer, z_offset, maxrects_packed):
    """Grow the failed-layer repair group until the full repack is feasible."""
    source_by_id = upd_source.set_index('id', drop=False)
    packed_ids = set(maxrects_packed['id'])
    remaining_ids = [
        item_id for item_id in cand_seq if item_id not in packed_ids
    ]

    if remaining_ids:
        retained_p = maxrects_packed.copy(deep=True)
        failed_layer = (
            int(retained_p['layer_id'].max()) + 1
            if len(retained_p) > 0
            else 0
        )
        used_height = (
            max(retained_p['z'] + retained_p['height'])
            if len(retained_p) > 0
            else 0
        )
        remaining = source_by_id.loc[remaining_ids].reset_index(drop=True)
        _, failed_ids = maxrects.best_single_layer(
            remaining, failed_layer, used_height
        )
        failed_count = max(1, len(failed_ids))
    else:
        failed_layer = first_infeasible_maxrects_layer(
            maxrects_packed, z_offset
        )
        retained_p = maxrects_packed[
            maxrects_packed['layer_id'] < failed_layer
        ].copy(deep=True)
        retained_ids = set(retained_p['id'])
        remaining_ids = [
            item_id for item_id in cand_seq if item_id not in retained_ids
        ]
        failed_count = max(
            1,
            int(
                (maxrects_packed['layer_id'] == failed_layer).sum()
            ),
        )
        used_height = (
            max(retained_p['z'] + retained_p['height'])
            if len(retained_p) > 0
            else 0
        )

    if not remaining_ids:
        return None

    base_area = config.PALLET_WIDTH * config.PALLET_DEPTH
    repair_ids = remaining_ids[:failed_count]
    repair_rows = source_by_id.loc[repair_ids]
    repair_area = sum(repair_rows['width'] * repair_rows['depth'])
    if repair_area > base_area + DIST_TOL:
        return None

    for item_id in remaining_ids[failed_count:]:
        item = source_by_id.loc[item_id]
        item_area = item['width'] * item['depth']
        if repair_area + item_area > base_area + DIST_TOL:
            break
        repair_ids.append(item_id)
        repair_area += item_area

    if len(retained_p) > 0:
        retained_p['layer_id'] = retained_p['layer_id'] + start_layer
        retained_p['z'] = retained_p['z'] + z_offset

    repair_layer = start_layer + failed_layer
    repair_z = z_offset + used_height
    for repair_size in range(failed_count, len(repair_ids) + 1):
        attempt_ids = repair_ids[:repair_size]
        repair_items = source_by_id.loc[attempt_ids].reset_index(drop=True)
        repair_p = sequence_pair_pack_layer(
            repair_items, repair_layer, repair_z
        )
        if repair_p is None or set(repair_p['id']) != set(attempt_ids):
            continue

        rest_ids = remaining_ids[repair_size:]
        packed_parts = [retained_p, repair_p]
        if rest_ids:
            rest_items = source_by_id.loc[rest_ids].reset_index(drop=True)
            rest_p, _ = maxrects.mr_ml_seq_stabi(rest_items)
            if set(rest_p['id']) != set(rest_ids):
                continue
            repair_height = max(repair_p['height'])
            rest_p['layer_id'] = (
                rest_p['layer_id'] + repair_layer + 1
            )
            rest_p['z'] = rest_p['z'] + repair_z + repair_height
            packed_parts.append(rest_p)

        candidate_p = pd.concat(packed_parts, ignore_index=True)
        if (
            set(candidate_p['id']) == set(upd_source['id'])
            and _packing_is_feasible(candidate_p)
        ):
            return candidate_p

    return None


def regenarate_pack_seq(dp_result, l, loc_seq, loc_items):
    orig_h = max(dp_result['z'] + dp_result['height'])
    keep_p = dp_result[dp_result['layer_id'] < l]
    upd_source = dp_result[dp_result['layer_id'] >= l].copy(deep=True)
    upd_ids = set(upd_source['id'])
    item_seq = [
        item_id
        for loc_id in loc_seq
        for item_id in loc_items.get(loc_id, ())
        if item_id in upd_ids
    ]
    missing_items = upd_source.loc[
        ~upd_source['id'].isin(item_seq), 'id'
    ].tolist()
    item_seq = missing_items + item_seq

    k_h = max(keep_p['z'] + keep_p['height']) if len(keep_p) > 0 else 0

    source_by_id = upd_source.set_index('id', drop=False)
    last_height = orig_h
    cand_seq = item_seq
    if len(cand_seq) == 0:
        return False, dp_result, 0

    maxrects_p = source_by_id.loc[cand_seq].reset_index(drop=True).copy()
    maxrects_p['z'] = 0
    maxrects_p, last_height = maxrects.mr_ml_seq_stabi(maxrects_p)

    if set(maxrects_p['id']) != upd_ids:
        sp_upd_p = repair_failed_maxrects_layer(
            upd_source, cand_seq, l, k_h, maxrects_p
        )
        if sp_upd_p is not None:
            new_p = pd.concat([keep_p, sp_upd_p])
            last_height = max(new_p['z'] + new_p['height'])
            if _packing_is_feasible(new_p):
                return True, new_p, orig_h - last_height
        return False, dp_result, orig_h - last_height

    upd_p = maxrects_p.copy(deep=True)
    upd_p['layer_id'] = upd_p['layer_id'] + l
    upd_p['z'] = upd_p['z'] + k_h
    new_p = pd.concat([keep_p, upd_p])
    last_height = max(new_p['z'] + new_p['height'])

    if _packing_is_feasible(new_p):
        return True, new_p, orig_h - last_height

    sp_upd_p = repair_failed_maxrects_layer(
        upd_source, cand_seq, l, k_h, maxrects_p
    )
    if sp_upd_p is not None:
        new_p = pd.concat([keep_p, sp_upd_p])
        last_height = max(new_p['z'] + new_p['height'])
        if _packing_is_feasible(new_p):
            return True, new_p, orig_h - last_height

    return False, dp_result, orig_h - last_height


def loc_primary_class(loc_id, loc_class):
    classes = loc_class.get(loc_id, [])
    if not classes:
        return None
    return min(classes, key=class_priority_rank)


def ordered_class_locs(layer_locs, target_class, loc_class):
    """Return class locations ordered by increasing x and then increasing y."""
    class_rows = layer_locs[
        layer_locs['loc_id'].map(
            lambda loc_id: loc_primary_class(loc_id, loc_class)
        ) == target_class
    ].drop_duplicates('loc_id')
    class_rows = class_rows.sort_values(
        by=['x', 'y'],
        kind='stable',
    )
    return tuple(class_rows['loc_id'])


def sliding_window_clusters(ordered_locs, size):
    for start in range(len(ordered_locs) - size + 1):
        yield tuple(ordered_locs[start:start + size])


def cluster_coordinate_key(cluster, coordinates):
    xs = [coordinates[loc_id][0] for loc_id in cluster]
    ys = [coordinates[loc_id][1] for loc_id in cluster]
    x_span = max(xs) - min(xs)
    y_span = max(ys) - min(ys)
    return len(set(xs)), x_span + y_span, x_span, y_span


def ordered_cluster_subsets(ordered_locs, size, coordinates):
    """Enumerate every subset, with compact coordinate windows first."""
    if size == 1:
        yield from ((loc_id,) for loc_id in ordered_locs)
        return

    windows = list(sliding_window_clusters(ordered_locs, size))
    windows.sort(key=lambda cluster: cluster_coordinate_key(
        cluster, coordinates
    ))
    yield from windows

    for span in range(size, len(ordered_locs)):
        for start in range(len(ordered_locs) - span):
            end = start + span
            for middle in itertools.combinations(
                    range(start + 1, end), size - 2):
                indices = (start,) + middle + (end,)
                yield tuple(ordered_locs[index] for index in indices)


def round_robin_candidates(candidate_generators):
    active_generators = list(candidate_generators)
    while active_generators:
        next_round = []
        for candidates in active_generators:
            try:
                yield next(candidates)
                next_round.append(candidates)
            except StopIteration:
                pass
        active_generators = next_round


def priority_cluster_exchange_pairs(l_locs, nl_locs, loc_class):
    """Generate all unequal-size high-/low-priority cluster patterns lazily."""
    lower_classes = {
        loc_primary_class(loc_id, loc_class)
        for loc_id in l_locs['loc_id']
    }
    upper_classes = {
        loc_primary_class(loc_id, loc_class)
        for loc_id in nl_locs['loc_id']
    }
    lower_classes.discard(None)
    upper_classes.discard(None)
    if not lower_classes or not upper_classes:
        return

    lower_class = max(lower_classes, key=class_priority_rank)
    upper_class = min(upper_classes, key=class_priority_rank)
    lower_locs = ordered_class_locs(l_locs, lower_class, loc_class)
    upper_locs = ordered_class_locs(nl_locs, upper_class, loc_class)
    lower_coordinates = {
        row.loc_id: (float(row.x), float(row.y))
        for row in l_locs.drop_duplicates('loc_id').itertuples()
    }
    upper_coordinates = {
        row.loc_id: (float(row.x), float(row.y))
        for row in nl_locs.drop_duplicates('loc_id').itertuples()
    }

    lower_count = l_locs['loc_id'].nunique()
    upper_count = nl_locs['loc_id'].nunique()
    max_lower_size = min(len(lower_locs), lower_count - 1)
    max_upper_size = min(len(upper_locs), upper_count - 1)
    if max_lower_size < 1 or max_upper_size < 1:
        return

    patterns = [
        (upper_size, lower_size)
        for upper_size in range(1, max_upper_size + 1)
        for lower_size in range(1, max_lower_size + 1)
        if upper_size != lower_size
    ]
    patterns.sort(key=lambda pattern: (
        pattern[0] + pattern[1],
        pattern[0],
        pattern[1],
    ))

    def iter_pattern(upper_size, lower_size):
        for upper_group in ordered_cluster_subsets(
                upper_locs, upper_size, upper_coordinates):
            for lower_group in ordered_cluster_subsets(
                    lower_locs, lower_size, lower_coordinates):
                yield {
                    'upper_to_lower': tuple(upper_group),
                    'lower_to_upper': tuple(lower_group),
                }

    yield from round_robin_candidates(
        iter_pattern(upper_size, lower_size)
        for upper_size, lower_size in patterns
    )


def spatial_cluster_exchange_pairs(l_locs, nl_locs, loc_class):
    """Generate same-class, equal-size spatial window exchanges lazily."""
    lower_classes = {
        loc_primary_class(loc_id, loc_class)
        for loc_id in l_locs['loc_id']
    }
    upper_classes = {
        loc_primary_class(loc_id, loc_class)
        for loc_id in nl_locs['loc_id']
    }
    shared_classes = sorted(
        lower_classes.intersection(upper_classes).difference({None}),
        key=class_priority_rank,
    )

    lower_count = l_locs['loc_id'].nunique()
    upper_count = nl_locs['loc_id'].nunique()
    candidate_generators = []
    for shared_class in shared_classes:
        lower_locs = ordered_class_locs(
            l_locs, shared_class, loc_class
        )
        upper_locs = ordered_class_locs(
            nl_locs, shared_class, loc_class
        )
        max_size = min(
            len(lower_locs),
            len(upper_locs),
            lower_count - 1,
            upper_count - 1,
        )
        for size in range(1, max_size + 1):
            def iter_spatial_pattern(
                    lower_locs=lower_locs,
                    upper_locs=upper_locs,
                    size=size):
                for lower_group in sliding_window_clusters(
                        lower_locs, size):
                    for upper_group in sliding_window_clusters(
                            upper_locs, size):
                        yield {
                            'upper_to_lower': upper_group,
                            'lower_to_upper': lower_group,
                        }

            candidate_generators.append(iter_spatial_pattern())

    yield from round_robin_candidates(candidate_generators)


def cluster_based_layer_exchange(p_result, p_locs, dis, all_links, loc_class, loc_items, init_locs):
    max_l = int(p_locs['layer_id'].max())
    if max_l <= 0:
        return p_result, p_locs, dis, all_links, loc_items, loc_class

    def build_candidate_pool():
        candidate_pool = []
        candidate_serial = 0
        for l in range(max_l):
            l_locs = p_locs[p_locs['layer_id'] == l]
            nl_locs = p_locs[p_locs['layer_id'] == l + 1]
            lower_ids = set(l_locs['loc_id'])
            upper_ids = set(nl_locs['loc_id'])
            if len(lower_ids) <= 1 or len(upper_ids) <= 1:
                continue

            seen_pairs = set()
            evaluated_count = 0

            def evaluate_candidates(exchange_pairs):
                nonlocal candidate_serial, evaluated_count
                for pair in exchange_pairs:
                    upper_to_lower = tuple(pair['upper_to_lower'])
                    lower_to_upper = tuple(pair['lower_to_upper'])
                    key = (
                        frozenset(upper_to_lower),
                        frozenset(lower_to_upper),
                    )
                    if key in seen_pairs:
                        continue
                    if (
                        not upper_to_lower
                        or not lower_to_upper
                        or not set(upper_to_lower).issubset(upper_ids)
                        or not set(lower_to_upper).issubset(lower_ids)
                        or len(upper_to_lower) >= len(upper_ids)
                        or len(lower_to_upper) >= len(lower_ids)
                    ):
                        continue

                    seen_pairs.add(key)
                    evaluated_count += 1
                    moved_locs = p_locs.copy(deep=True)
                    moved_locs.loc[
                        moved_locs['loc_id'].isin(upper_to_lower),
                        'layer_id',
                    ] = l
                    moved_locs.loc[
                        moved_locs['loc_id'].isin(lower_to_upper),
                        'layer_id',
                    ] = l + 1
                    _, moved_dis, moved_path = swap_clusters_dis(
                        moved_locs,
                        list(all_links),
                        l,
                        upper_to_lower,
                        lower_to_upper,
                    )
                    if moved_dis < dis - DIST_TOL:
                        candidate_pool.append((
                            moved_dis,
                            candidate_serial,
                            l,
                            pair,
                            moved_path,
                        ))
                        candidate_serial += 1
                    if evaluated_count >= CLUSTER_EXCHANGE_MAX_PAIR_EVALS_PER_LAYER_PAIR:
                        return True
                return False

            priority_limit_reached = evaluate_candidates(
                priority_cluster_exchange_pairs(
                    l_locs, nl_locs, loc_class
                )
            )
            if not priority_limit_reached:
                evaluate_candidates(
                    spatial_cluster_exchange_pairs(
                        l_locs, nl_locs, loc_class
                    )
                )

        candidate_pool.sort(key=lambda candidate: (
            candidate[0],
            len(candidate[3]['upper_to_lower'])
            + len(candidate[3]['lower_to_upper']),
            candidate[1],
        ))
        return candidate_pool

    def accept_candidate(candidate_pool):
        # Repack only the globally best preliminary candidates and accept the
        # first pallet-feasible candidate whose final distance is improving.
        for _, _, l, pair, moved_path in candidate_pool[:CLUSTER_EXCHANGE_MAX_REPACKS]:
            moved_locs = p_locs.copy(deep=True)
            moved_locs.loc[
                moved_locs['loc_id'].isin(pair['upper_to_lower']),
                'layer_id',
            ] = l
            moved_locs.loc[
                moved_locs['loc_id'].isin(pair['lower_to_upper']),
                'layer_id',
            ] = l + 1
            loc_seq = update_locs_seq(
                moved_locs, l, loc_class, moved_path
            )
            feas, moved_p, _ = regenarate_pack_seq(
                p_result, l, loc_seq, loc_items
            )
            if not feas:
                continue

            final_links, final_dis, _, final_locs, final_loc_items, final_loc_class = get_packing_dis(moved_p, init_locs)
            if final_dis >= dis - DIST_TOL:
                continue
            return moved_p, final_locs, final_dis, final_links, final_loc_items, final_loc_class
        return None

    # Generate priority candidates first. Spatial candidates use only the
    # remaining preliminary-evaluation budget for a layer pair. Both stages
    # share one global pool for exact pallet regeneration.
    candidate_pool = build_candidate_pool()
    accepted_solution = accept_candidate(candidate_pool)
    if accepted_solution is not None:
        return accepted_solution

    return p_result, p_locs, dis, all_links, loc_items, loc_class


def Algorithm_2(p_locs, instance):
    init_locs = p_locs.copy(deep=True)
    stacks = algorithm1.Algorithm_1(instance, p_locs)[0]
    all_links, dis, _, p_locs, loc_items, loc_class = get_packing_dis(stacks, p_locs)
    
    # >>> swap
    for _ in range(CLUSTER_EXCHANGE_MAX_ACCEPTS):
        previous_dis = dis
        stacks, p_locs, dis, all_links, loc_items, loc_class = cluster_based_layer_exchange(stacks, p_locs, dis, all_links, loc_class, loc_items, init_locs)
        if dis >= previous_dis - DIST_TOL:
            break
    
    # >>> move
    stacks, p_locs, dis, all_links, loc_items, loc_class = move_locs_down(stacks, p_locs, dis, all_links, loc_class, loc_items, init_locs)
    stacks, p_locs, dis, all_links, loc_items, loc_class = move_locs_up(stacks, p_locs, dis, all_links, loc_class, loc_items, init_locs)
    
    
    height = max(stacks['z'] + stacks['height'])
    
    return stacks, dis, height


def loc_first_pick(dealed_seq, l_index):
    del dealed_seq[max(l_index)]
    return dealed_seq


def loc_second_pick(dealed_seq, l_index):
    del dealed_seq[min(l_index)]
    return dealed_seq


def deal_locs_seq(loc_seq, loc_class, s_e_locs):
    dealed_seq = [0]
    for loc_id in loc_seq:
        if not isinstance(loc_id, str) and loc_id != dealed_seq[-1]:
            dealed_seq.append(loc_id)
    dealed_seq = [loc_id for loc_id in dealed_seq if loc_id != 0]
    for l in set(dealed_seq):
        while(dealed_seq.count(l) > 1):
            l_index = [a for a, b in enumerate(dealed_seq) if b == l]
            class_l = loc_class[l]

            if l == s_e_locs[0]:  # start node
                dealed_seq = loc_first_pick(dealed_seq, l_index)
            # end node
            elif l == s_e_locs[1] and class_l == loc_class[dealed_seq[max(l_index)-1]]:
                dealed_seq = loc_second_pick(dealed_seq, l_index)
            else:
                class_left = loc_class[dealed_seq[min(l_index)-1]]
                class_right = loc_class[dealed_seq[min(l_index)+1]]
                if class_l == class_left:
                    dealed_seq = loc_first_pick(dealed_seq, l_index)
                elif class_l != class_left and class_left == class_right:
                    dealed_seq = loc_second_pick(dealed_seq, l_index)
                elif class_l != class_left and class_l == class_right:
                    dealed_seq = loc_first_pick(dealed_seq, l_index)
                else:
                    if class_l <= class_right:
                        dealed_seq = loc_first_pick(dealed_seq, l_index)
                    else:
                        dealed_seq = loc_second_pick(dealed_seq, l_index)
    return dealed_seq


def update_locs_seq(p_locs, l, loc_class, path):
    loc_seq = []
    picked_locs = set()
    path = list(path)
    path[-1] = 0
    max_layer = int(p_locs['layer_id'].max())
    for layer_id in range(l, max_layer + 1):
        s_e_locs = [path[layer_id], path[layer_id + 1]]
        l_locs = p_locs.loc[
            p_locs['layer_id'] == layer_id, 'loc_id'
        ].tolist()
        filt_locs = filt_locs_l(s_e_locs, l_locs, p_locs)
        _, _, _, loc_seq_l = TSP.get_all_visit_sequence(
            filt_locs, s_e_locs)
        layer_locs = set(
            p_locs.loc[p_locs['layer_id'] == layer_id, 'loc_id']
        )
        for loc_id in deal_locs_seq(
            loc_seq_l[0], loc_class, s_e_locs
        ):
            if loc_id not in layer_locs or loc_id in picked_locs:
                continue
            loc_seq.append(loc_id)
            picked_locs.add(loc_id)
    return loc_seq


def move_locs_dis(moved_locs, moved_links, l):
    max_layer = int(moved_locs['layer_id'].max())
    if max_layer + 2 > len(moved_links):
        start_locs = moved_locs.loc[
            moved_locs['layer_id'] == max_layer, 'loc_id'
        ].tolist()
        l_links = []
        for start_loc in start_locs:
            endpoints = [start_loc, 0]
            filt_locs = filt_locs_l(endpoints, [0], moved_locs)
            route_dis = TSP.get_dis(filt_locs, endpoints)
            l_links.append([route_dis, start_loc, 0])
            
        moved_links.append(pd.DataFrame(l_links, columns=['dis', 'parent_id', 'loc_id']))
    moved_links = update_layers_links(moved_links, moved_locs, l, 'double')
    if max_layer >= l + 1:
        moved_links = update_layers_links(moved_links, moved_locs, l+1, 'single')
    else:
        del(moved_links[-1])
    no_locs = moved_locs.loc[
        moved_locs['layer_id'] >= 0, 'loc_id'
    ].nunique()
    dis, path = get_optimal_dis(moved_links, no_locs)
    return moved_links, dis, path


def update_changed_start_loc_links(
    all_links,
    swapped_locs,
    link_layer_id,
    removed_start_locs,
    added_start_locs,
):
    """Incrementally update links whose start locations changed after a swap."""
    removed_start_locs = set(removed_start_locs)
    added_start_locs = set(added_start_locs)
    layer_links = all_links[link_layer_id]
    layer_links = layer_links.loc[
        ~layer_links['parent_id'].isin(
            removed_start_locs.union(added_start_locs)
        )
    ].copy()

    _, end_locs = start_end_loc(link_layer_id, swapped_locs)
    new_rows = []
    for start_loc in added_start_locs:
        filt_locs = filt_locs_l(
            [start_loc, end_locs[0]], end_locs, swapped_locs
        )
        for end_loc in end_locs:
            endpoints = [start_loc, end_loc]
            new_rows.append([
                TSP.get_dis(filt_locs, endpoints),
                start_loc,
                end_loc,
            ])

    if new_rows:
        layer_links = pd.concat([
            layer_links,
            pd.DataFrame(
                new_rows,
                columns=['dis', 'parent_id', 'loc_id'],
            ),
        ], ignore_index=True)

    start_locs, end_locs = start_end_loc(link_layer_id, swapped_locs)
    start_order = {
        loc_id: index for index, loc_id in enumerate(start_locs)
    }
    end_order = {
        loc_id: index for index, loc_id in enumerate(end_locs)
    }
    layer_links['_start_order'] = layer_links['parent_id'].map(start_order)
    layer_links['_end_order'] = layer_links['loc_id'].map(end_order)
    layer_links.sort_values(
        by=['_start_order', '_end_order'],
        inplace=True,
    )
    layer_links.drop(
        columns=['_start_order', '_end_order'],
        inplace=True,
    )
    layer_links.reset_index(drop=True, inplace=True)
    all_links[link_layer_id] = layer_links
    return all_links


def swap_clusters_dis(
    swapped_locs,
    swapped_links,
    lower_layer,
    upper_to_lower,
    lower_to_upper,
):
    """Update routing distance for a cluster swap between adjacent layers."""
    upper_layer = lower_layer + 1

    # Rebuild the two link sets whose destination layers changed.
    swapped_links = update_layers_links(
        swapped_links,
        swapped_locs,
        lower_layer,
        'double',
    )

    # The following link set has the same destinations, but its start
    # locations changed from upper_to_lower to lower_to_upper. Update only
    # those rows, following the incremental calculation used by the old
    # single-location swap.
    swapped_links = update_changed_start_loc_links(
        swapped_links,
        swapped_locs,
        upper_layer + 1,
        upper_to_lower,
        lower_to_upper,
    )

    no_locs = swapped_locs.loc[
        swapped_locs['layer_id'] >= 0, 'loc_id'
    ].nunique()
    dis, path = get_optimal_dis(swapped_links, no_locs)
    return swapped_links, dis, path


def layer_locs_class(l_locs, loc_class):
    return {
        item_class
        for loc_id in l_locs['loc_id']
        for item_class in loc_class[loc_id]
    }


def move_locs_up(p_result, p_locs, dis, all_links, loc_class, loc_items, init_locs):
    max_layer = int(p_locs['layer_id'].max())
    if max_layer > 0:
        for layer_id in range(max_layer):
            accepted_moves = 0
            while accepted_moves < MOVE_LAYER_PAIR_MAX_ACCEPTS:
                layer_locs = p_locs[p_locs['layer_id'] == layer_id]
                if len(layer_locs) <= 1:
                    break

                layer_classes = layer_locs_class(layer_locs, loc_class)
                if not layer_classes:
                    break
                move_class = max(layer_classes)
                candidate_locs = [
                    loc_id for loc_id in layer_locs['loc_id']
                    if loc_class[loc_id][0] == move_class
                ]

                move_candidates = []
                for loc_id in candidate_locs:
                    moved_locs = p_locs.copy(deep=True)
                    moved_locs.loc[
                        moved_locs['loc_id'] == loc_id, 'layer_id'
                    ] = layer_id + 1
                    moved_links, moved_dis, moved_path = move_locs_dis(
                        moved_locs, list(all_links), layer_id
                    )
                    if moved_dis > dis + DIST_TOL:
                        continue
                    move_candidates.append((
                        moved_dis, moved_locs, moved_links, moved_path
                    ))

                move_candidates.sort(key=lambda candidate: candidate[0])
                move_accepted = False
                # Accept the first feasible move that reduces distance, or
                # preserves distance while reducing pallet height.
                for _, moved_locs, moved_links, moved_path in move_candidates:
                    loc_seq = update_locs_seq(
                        moved_locs, layer_id, loc_class, moved_path
                    )
                    feasible, moved_p, saved_h = regenarate_pack_seq(
                        p_result, layer_id, loc_seq, loc_items
                    )
                    if not feasible:
                        continue

                    final_links, final_dis, _, final_locs, final_loc_items, final_loc_class = get_packing_dis(moved_p, init_locs)
                    if final_dis > dis + DIST_TOL:
                        continue
                    if (
                        final_dis >= dis - DIST_TOL
                        and saved_h <= DIST_TOL
                    ):
                        continue

                    p_result = moved_p
                    p_locs = final_locs
                    dis = final_dis
                    all_links = final_links
                    loc_items = final_loc_items
                    loc_class = final_loc_class
                    accepted_moves += 1
                    move_accepted = True
                    break

                if not move_accepted:
                    break

    return p_result, p_locs, dis, all_links, loc_items, loc_class


def move_locs_down(p_result, p_locs, dis, all_links, loc_class, loc_items, init_locs):
    max_layer = int(p_locs['layer_id'].max())
    if max_layer > 0:
        for layer_id in range(max_layer):
            accepted_moves = 0
            while accepted_moves < MOVE_LAYER_PAIR_MAX_ACCEPTS:
                next_layer_locs = p_locs[p_locs['layer_id'] == layer_id + 1]
                if len(next_layer_locs) <= 1:
                    break
                
                layer_classes = layer_locs_class(next_layer_locs, loc_class)
                if not layer_classes:
                    break
                move_class = min(layer_classes)
                candidate_locs = [
                    loc_id for loc_id in next_layer_locs['loc_id']
                    if loc_class[loc_id][0] == move_class
                ]

                move_candidates = []
                for loc_id in candidate_locs:
                    moved_locs = p_locs.copy(deep=True)
                    moved_locs.loc[
                        moved_locs['loc_id'] == loc_id, 'layer_id'
                    ] = layer_id
                    moved_links, moved_dis, moved_path = move_locs_dis(
                        moved_locs, list(all_links), layer_id
                    )
                    if moved_dis > dis + DIST_TOL:
                        continue
                    move_candidates.append((
                        moved_dis, moved_locs, moved_links, moved_path
                    ))

                move_candidates.sort(key=lambda candidate: candidate[0])
                move_accepted = False
                # Accept the first feasible move that reduces distance, or
                # preserves distance while reducing pallet height.
                for _, moved_locs, moved_links, moved_path in move_candidates:
                    loc_seq = update_locs_seq(
                        moved_locs, layer_id, loc_class, moved_path
                    )
                    feasible, moved_p, saved_h = regenarate_pack_seq(
                        p_result, layer_id, loc_seq, loc_items
                    )
                    if not feasible:
                        continue

                    final_links, final_dis, _, final_locs, final_loc_items, final_loc_class = get_packing_dis(moved_p, init_locs)
                    if final_dis > dis + DIST_TOL:
                        continue
                    if (final_dis >= dis - DIST_TOL and saved_h <= DIST_TOL):
                        continue

                    p_result = moved_p
                    p_locs = final_locs
                    dis = final_dis
                    all_links = final_links
                    loc_items = final_loc_items
                    loc_class = final_loc_class
                    accepted_moves += 1
                    move_accepted = True
                    break

                if not move_accepted:
                    break

    return p_result, p_locs, dis, all_links, loc_items, loc_class
