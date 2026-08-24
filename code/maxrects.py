import numpy as np
import pandas as pd
import copy
import re
from rectpack import newPacker, PackingMode, PackingBin, SORT_AREA
from rectpack.maxrects import MaxRectsBaf, MaxRectsBl, MaxRectsBlsf, MaxRectsBssf
import config
import maxrects

MAXRECTS_PACKING_STRATEGIES = [MaxRectsBaf, MaxRectsBssf, MaxRectsBlsf, MaxRectsBl]


def class_to_num(c):
    """
    Convert class label to numeric priority rank.
    Supports:
        - 'C1', 'C2', ..., 'C10', ...
        - 'A', 'B', 'C'
        - integer-like values such as 1, 2, 3
    Smaller number = higher priority.
    """
    if pd.isna(c):
        raise ValueError(f"Invalid class value: {c}")

    if isinstance(c, (int, np.integer)):
        return int(c)

    if isinstance(c, (float, np.floating)):
        if float(c).is_integer():
            return int(c)
        raise ValueError(f"Invalid class value: {c}")

    s = str(c).strip().upper()

    if s in {'A', 'B', 'C'}:
        return {'A': 1, 'B': 2, 'C': 3}[s]

    if s.isdigit():
        return int(s)

    m = re.fullmatch(r"C(\d+)", s)
    if m is not None:
        return int(m.group(1))

    raise ValueError(f"Invalid class value: {c}")


def add_class_num_column(df, class_col='class'):
    """
    Add or repair class_num column.
    class_num: smaller value = higher priority
    """
    df = df.copy()
    if 'class_num' not in df.columns:
        df['class_num'] = df[class_col].apply(class_to_num)
    else:
        missing_mask = df['class_num'].isna()
        if missing_mask.any():
            df.loc[missing_mask, 'class_num'] = df.loc[missing_mask, class_col].apply(class_to_num)
        df['class_num'] = pd.to_numeric(df['class_num'], errors='coerce')
        if df['class_num'].isna().any():
            df['class_num'] = df[class_col].apply(class_to_num)
    df['class_num'] = df['class_num'].astype(int)
    return df


def class_stack_feasible(lower_class, upper_class):
    """
    Check whether upper_class can be stacked on lower_class.

    Rule:
    smaller class number = higher priority
    higher-priority box cannot be above lower-priority box

    So feasible iff:
        upper_class_num >= lower_class_num
    """
    return class_to_num(upper_class) >= class_to_num(lower_class)


def item_orientations(item_row):
    """
    Return feasible 2D orientations for one item.
    Format:
        (eff_w, eff_d, rotation_flag)

    rotation = 1 : width along x, depth along y
    rotation = 0 : depth along x, width along y
    """
    w = float(item_row['width'])
    d = float(item_row['depth'])

    if abs(w - d) < 1e-9:
        return [(w, d, 1)]
    return [(w, d, 1), (d, w, 0)]


def footprint_overlap_area(superitem_w, superitem_d, box_w, box_d):
    """Return the overlap of aligned superitem and oriented-box footprints."""
    return min(superitem_w, box_w) * min(superitem_d, box_d)


def new_l(strategy):
    if strategy == 'Baf':
        n_l = maxrects.MaxRectsBaf(width=config.PALLET_WIDTH, height=config.PALLET_DEPTH, rot=True)
    elif strategy == 'Bl':
        n_l = maxrects.MaxRectsBl(width=config.PALLET_WIDTH, height=config.PALLET_DEPTH, rot=True)
    elif strategy == 'Blsf':
        n_l = maxrects.MaxRectsBlsf(width=config.PALLET_WIDTH, height=config.PALLET_DEPTH, rot=True)
    elif strategy == 'Bssf':
        n_l = maxrects.MaxRectsBssf(width=config.PALLET_WIDTH, height=config.PALLET_DEPTH, rot=True)
    return n_l


def update_rotation(items, packing_result):
    packing_result.sort_values(by='id', inplace=True)
    packing_result.index = np.arange(len(packing_result))

    for i in range(len(packing_result)):
        id_num = packing_result.loc[i, 'id']
        item_i = items[items['id'] == id_num]
        item_i.index = np.arange(len(item_i))

        if packing_result.loc[i, 'width'] != item_i.loc[0, 'width']:
            # change width and depth
            packing_result.loc[i, 'rotation'] = 0
            packing_result.loc[i, 'width'] = item_i.loc[0, 'width']
            packing_result.loc[i, 'depth'] = item_i.loc[0, 'depth']

    return packing_result


def update_z(packed_items):
    layers = list(packed_items['layer_id'].unique())
    layers.sort()

    for l in layers:
        if l == 0:
            mask = (packed_items['layer_id'] == l)
            min_l_z = min(packed_items.loc[mask, 'z'])
            gap = min_l_z - 0
            packed_items.loc[mask, 'z'] = packed_items.loc[mask, 'z'] - gap
        else:
            s_items = packed_items[packed_items['layer_id'] < l]
            upd_l_z = max(s_items['z'] + s_items['height'])
            mask = (packed_items['layer_id'] == l)
            old_l_z = min(packed_items.loc[mask, 'z'])
            gap = abs(old_l_z - upd_l_z)

            if old_l_z > upd_l_z:
                packed_items.loc[mask, 'z'] = packed_items.loc[mask, 'z'] - gap
            elif old_l_z < upd_l_z:
                packed_items.loc[mask, 'z'] = packed_items.loc[mask, 'z'] + gap

    return packed_items


def mr_packing(items):
    """
    Given some items, ignore the loading sequence of items to pack them into pallet
    """
    items = items.drop(columns=['SKU', 'weight'], errors='ignore')
    items = add_class_num_column(items)
    items.index = np.arange(len(items))

    generated_packing = []
    s_height = []

    for strategy in MAXRECTS_PACKING_STRATEGIES:
        packer = newPacker(
            mode=PackingMode.Offline,
            bin_algo=PackingBin.Global,
            pack_algo=strategy,
            sort_algo=SORT_AREA,
            rotation=True,
        )

        packer.add_bin(config.PALLET_WIDTH, config.PALLET_DEPTH, count=float("inf"))

        for i in range(len(items)):
            packer.add_rect(items.at[i, 'width'], items.at[i, 'depth'], rid=items.at[i, 'id'])

        packer.pack()

        packed_items = pd.DataFrame(packer.rect_list())
        packed_items.columns = ['layer_id', 'x', 'y', 'width', 'depth', 'id']

        hi = items[['id', 'height', 'class', 'class_num']]
        packed_items = pd.merge(packed_items, hi, on='id')

        packed_items['z'] = 0
        packed_items = update_z(packed_items)

        packed_items['rotation'] = 1
        packed_items = packed_items[['id', 'x', 'y', 'z', 'width', 'depth', 'height', 'layer_id', 'rotation', 'class', 'class_num']]

        generated_packing.append(packed_items)
        s_height.append(max(packed_items['height'] + packed_items['z']))

    min_index = s_height.index(min(s_height))
    packing_result = update_rotation(items, generated_packing[min_index])

    return packing_result, s_height[min_index]


def get_candi_items(items, s):
    l_c = new_l(s)
    c_items = []
    items.index = np.arange(len(items))

    for i in range(len(items)):
        i_fit = l_c.fitness(width=items.loc[i, 'width'], height=items.loc[i, 'depth'])
        if i_fit is None:
            break
        else:
            l_c.add_rect(
                width=items.loc[i, 'width'],
                height=items.loc[i, 'depth'],
                rid=items.loc[i, 'id']
            )
            c_items.append(items.loc[i, 'id'])

    items = items[items.id.isin(c_items)]
    return items


def build_multi_superitem(items, base_id, candidate_ids, layer_height):
    """
    Iteratively build one superitem starting from base_id.

    At each extension, evaluate both horizontal orientations r of every
    feasible candidate j and maximize

        min(W_s, w_j^r) * min(D_s, d_j^r).

    After selecting (j, r), update W_s and D_s using the oriented dimensions
    w_j^r and d_j^r. Equal-overlap alternatives are ordered by the smaller
    enlarged footprint and then the smaller resulting height. The enlarged
    superitem is used in the next extension, so the procedure can stack more
    than two boxes.

    Returns
    -------
    stack_info : dict
        {
            'members': [
                {
                    'id': ...,
                    'width': original width,
                    'depth': original depth,
                    'height': ...,
                    'class': ...,
                    'class_num': ...,
                    'rotation': ...,
                    'eff_w': effective width under chosen rotation,
                    'eff_d': effective depth under chosen rotation,
                    'z_offset': ...
                },
                ...
            ],
            'width': superitem footprint width,
            'depth': superitem footprint depth,
            'height': total stacked height
        }
    """
    items = add_class_num_column(items)
    items = items.copy()
    items.index = np.arange(len(items))

    base = items[items['id'] == base_id].iloc[0]

    best_stack = None
    best_score = None

    for bw, bd, brot in item_orientations(base):
        members = [{
            'id': base_id,
            'width': float(base['width']),
            'depth': float(base['depth']),
            'height': float(base['height']),
            'class': base['class'],
            'class_num': int(base['class_num']),
            'rotation': brot,
            'eff_w': bw,
            'eff_d': bd,
            'z_offset': 0.0
        }]

        current_w = bw
        current_d = bd
        current_h = float(base['height'])
        top_class = base['class']
        used_ids = {base_id}
        total_overlap_area = 0.0
        min_overlap_area = None

        improved = True
        while improved:
            improved = False
            best_next = None
            best_next_score = None

            cand_df = items[items['id'].isin(candidate_ids)]
            cand_df = cand_df[~cand_df['id'].isin(used_ids)]

            for _, row in cand_df.iterrows():
                if not class_stack_feasible(top_class, row['class']):
                    continue

                h_new = current_h + float(row['height'])
                if h_new > layer_height + 1e-9:
                    continue

                for oriented_w, oriented_d, rotation in item_orientations(row):
                    overlap_area = footprint_overlap_area(
                        current_w, current_d, oriented_w, oriented_d
                    )
                    new_w = max(current_w, oriented_w)
                    new_d = max(current_d, oriented_d)
                    candidate_score = (
                        overlap_area,
                        -(new_w * new_d),
                        -(new_w + new_d),
                        -h_new,
                    )

                    if (best_next_score is None or
                            candidate_score > best_next_score):
                        best_next_score = candidate_score
                        best_next = {
                            'id': row['id'],
                            'width': float(row['width']),
                            'depth': float(row['depth']),
                            'height': float(row['height']),
                            'class': row['class'],
                            'class_num': int(row['class_num']),
                            'rotation': rotation,
                            'eff_w': oriented_w,
                            'eff_d': oriented_d,
                            'new_w': new_w,
                            'new_d': new_d,
                            'new_h': h_new,
                            'overlap_area': overlap_area,
                        }

            if best_next is not None:
                members.append({
                    'id': best_next['id'],
                    'width': best_next['width'],
                    'depth': best_next['depth'],
                    'height': best_next['height'],
                    'class': best_next['class'],
                    'class_num': best_next['class_num'],
                    'rotation': best_next['rotation'],
                    'eff_w': best_next['eff_w'],
                    'eff_d': best_next['eff_d'],
                    'z_offset': current_h
                })
                used_ids.add(best_next['id'])
                current_w = best_next['new_w']
                current_d = best_next['new_d']
                current_h = best_next['new_h']
                top_class = best_next['class']
                total_overlap_area += best_next['overlap_area']
                if min_overlap_area is None:
                    min_overlap_area = best_next['overlap_area']
                else:
                    min_overlap_area = min(
                        min_overlap_area, best_next['overlap_area']
                    )
                improved = True

        score = (
            len(members),
            total_overlap_area,
            0.0 if min_overlap_area is None else min_overlap_area,
            -(current_w * current_d),
            -(current_w + current_d),
            -current_h,
        )

        if (best_score is None) or (score > best_score):
            best_score = score
            best_stack = {
                'members': members,
                'width': current_w,
                'depth': current_d,
                'height': current_h
            }

    return best_stack


def single_layer_3D(items, s):
    """
    Generate one feasible layer.

    Step 2 version:
    - superitem can contain arbitrarily many boxes
    - class comparison uses class_num logic
    """
    items = add_class_num_column(items)

    filt_items = get_candi_items(items, s)
    if len(filt_items) == 0:
        return new_l(s), [], {}

    layer_height = max(filt_items['height'])

    l_t = new_l(s)
    l_items = []
    superitems = {}

    work_items = copy.deepcopy(items)
    work_items.index = np.arange(len(work_items))

    while len(work_items) > 0:
        work_items.index = np.arange(len(work_items))
        i_id = work_items.loc[0, 'id']
        i_row = work_items.loc[0]

        i_fit = l_t.fitness(width=i_row['width'], height=i_row['depth'])
        if i_fit is None:
            break

        remaining_candidates = filt_items[~filt_items['id'].isin(l_items + [i_id])]

        stack_info = build_multi_superitem(
            work_items,
            base_id=i_id,
            candidate_ids=list(remaining_candidates['id']),
            layer_height=layer_height
        )

        if stack_info is None:
            l_t.add_rect(width=i_row['width'], height=i_row['depth'], rid=i_id)
            l_items.append(i_id)
            superitems[i_id] = {
                'members': [{
                    'id': i_id,
                    'width': float(i_row['width']),
                    'depth': float(i_row['depth']),
                    'height': float(i_row['height']),
                    'class': i_row['class'],
                    'class_num': int(i_row['class_num']),
                    'rotation': 1,
                    'eff_w': float(i_row['width']),
                    'eff_d': float(i_row['depth']),
                    'z_offset': 0.0
                }],
                'width': float(i_row['width']),
                'depth': float(i_row['depth']),
                'height': float(i_row['height'])
            }
        else:
            sw = stack_info['width']
            sd = stack_info['depth']

            if l_t.fitness(width=sw, height=sd) is not None:
                l_t.add_rect(width=sw, height=sd, rid=i_id)
                member_ids = [m['id'] for m in stack_info['members']]
                l_items.extend(member_ids)
                superitems[i_id] = stack_info
            else:
                # fallback to single item
                l_t.add_rect(width=i_row['width'], height=i_row['depth'], rid=i_id)
                l_items.append(i_id)
                superitems[i_id] = {
                    'members': [{
                        'id': i_id,
                        'width': float(i_row['width']),
                        'depth': float(i_row['depth']),
                        'height': float(i_row['height']),
                        'class': i_row['class'],
                        'class_num': int(i_row['class_num']),
                        'rotation': 1,
                        'eff_w': float(i_row['width']),
                        'eff_d': float(i_row['depth']),
                        'z_offset': 0.0
                    }],
                    'width': float(i_row['width']),
                    'depth': float(i_row['depth']),
                    'height': float(i_row['height'])
                }

        work_items = work_items[~work_items.id.isin(l_items)]

    return l_t, l_items, superitems


def best_single_layer(items, l, used_h):
    items = add_class_num_column(items)

    best_l_t = []
    best_l_items = []
    best_superitems = {}

    for s in ['Baf', 'Blsf', 'Bssf', 'Bl']:
        s_items = copy.deepcopy(items)
        l_t, l_items, superitems = single_layer_3D(s_items, s)

        if len(l_items) > len(best_l_items):
            best_l_t = l_t
            best_l_items = l_items
            best_superitems = superitems

    rects = pd.DataFrame(best_l_t.rect_list())
    if len(rects) == 0:
        return pd.DataFrame(), []

    rects.columns = ['x', 'y', 'width', 'depth', 'id']
    rects['z'] = used_h

    expanded_rows = []
    items_map = items.set_index('id').to_dict('index')

    tol = 1e-9

    for _, row in rects.iterrows():
        base_id = row['id']
        x = float(row['x'])
        y = float(row['y'])
        packed_w = float(row['width'])
        packed_d = float(row['depth'])

        stack_info = best_superitems[base_id]
        stack_w = float(stack_info['width'])
        stack_d = float(stack_info['depth'])

        # 判断 superitem 是否被 rectpack 整体旋转
        if abs(packed_w - stack_w) <= tol and abs(packed_d - stack_d) <= tol:
            superitem_rotated = False
        elif abs(packed_w - stack_d) <= tol and abs(packed_d - stack_w) <= tol:
            superitem_rotated = True
        else:
            raise ValueError(
                f"Superitem footprint mismatch for base_id={base_id}: "
                f"stack_info footprint=({stack_w}, {stack_d}), "
                f"packed footprint=({packed_w}, {packed_d})"
            )

        for member in stack_info['members']:
            item_raw = items_map[member['id']]

            member_rotation = int(member['rotation'])

            if not superitem_rotated:
                eff_w = float(member['eff_w'])
                eff_d = float(member['eff_d'])
            else:
                # 整个 superitem 旋转后，member footprint 也随之交换
                eff_w = float(member['eff_d'])
                eff_d = float(member['eff_w'])
                member_rotation = (member_rotation + 1) % 2

            # 安全检查：成员展开后的 footprint 必须被 packed superitem 容纳
            if eff_w > packed_w + tol or eff_d > packed_d + tol:
                raise ValueError(
                    f"Superitem expansion inconsistency for base_id={base_id}: "
                    f"member {member['id']} footprint ({eff_w}, {eff_d}) "
                    f"exceeds packed footprint ({packed_w}, {packed_d})."
                )

            packed_row = {
                'id': member['id'],
                **item_raw,
                'x': x,
                'y': y,
                'z': used_h + float(member['z_offset']),
                'width': float(item_raw['width']),
                'depth': float(item_raw['depth']),
                'height': float(item_raw['height']),
                'layer_id': l,
                'rotation': member_rotation,
                'class': item_raw['class'],
                'class_num': int(item_raw['class_num']),
                'volume': item_raw['volume'],
            }
            expanded_rows.append(packed_row)

    l_p = pd.DataFrame(expanded_rows)

    return l_p, best_l_items


def vol_feas(l_p):
    """
    Keep the original logic for now.
    """
    u_v = sum(l_p['volume']) / (config.PALLET_WIDTH * config.PALLET_DEPTH * max(l_p['height']))
    if u_v <= config.VOL_LB:
        return False
    else:
        return True


def mr_ml_seq_stabi(instance):
    """
    Given same items and the maximum dimensions to pack them into, try to fit
    the items into one pallet following the given sequence
    """
    items = copy.deepcopy(instance).drop(
        columns=['SKU', 'weight'], errors='ignore'
    )
    items = add_class_num_column(items)

    packing_columns = [
        'id', 'x', 'y', 'z', 'width', 'depth', 'height', 'layer_id',
        'rotation',
    ]
    packing_columns.extend([
        column for column in items.columns
        if column not in packing_columns
    ])
    p_result = pd.DataFrame(columns=packing_columns)

    l, u_h = 0, 0

    while len(items) > 0:
        l_p, l_items = best_single_layer(items, l, u_h)

        if l_p is None or len(l_p) == 0:
            break

        l_h = max(l_p['z'] + l_p['height']) - u_h

        if u_h + l_h > config.PALLET_HEIGHT:
            break
        else:
            p_result = pd.concat([p_result, l_p], ignore_index=True)

            items = items[~items.id.isin(p_result['id'])]

            l += 1
            u_h += l_h

    return p_result, u_h
