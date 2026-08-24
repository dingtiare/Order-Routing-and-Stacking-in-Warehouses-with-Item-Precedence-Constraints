#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Thu May 25 18:01:53 2023

@author: dingtianrong
"""

import numpy as np
import copy
import get_dis_matrix
import maxrects
import gurobipy as grb
from itertools import permutations
import networkx as nx

def sort_items_by_path(path, instance):
    sorted_instance = copy.deepcopy(instance)
    # delete depot
    while 0 in path:
        path.remove(0)
    sorted_instance.sort_values(by='id', inplace = True)
    sorted_instance.index = np.arange(len(instance))
    sorted_instance = sorted_instance.loc[list(np.array(path)-1)]
    sorted_instance.index = np.arange(len(sorted_instance))
    return sorted_instance

def dis_two_node(l_coord, nl_coord):
    x_l = l_coord.x.values[0]
    y_l = l_coord.y.values[0]
    x_nl = nl_coord.x.values[0]
    y_nl = nl_coord.y.values[0]
    dis = get_dis_matrix.dis_x(x_l, x_nl) + get_dis_matrix.dis_y(x_l, x_nl, y_l, y_nl)
    return dis

def make_routing_model(picking_locations, model=None):
    """
    If no model is given, it returns a model with routing constraints.
    If a model is given, it adds routing constraints and returns it.
    """
    if model is None:
        model = grb.Model('Routing')

    NO_LOCS = len(picking_locations)
    distance_matrix = get_dis_matrix.get_distance_matrix(picking_locations)

    # routing variables
    sij = model.addVars(
        NO_LOCS, NO_LOCS,
        vtype=grb.GRB.BINARY,
        obj=distance_matrix,
        name='s'
    )

    # routing: exactly one outgoing arc from each node
    model.addConstrs(
        (sij.sum(i, '*') == 1 for i in range(NO_LOCS)),
        name='flow_out'
    )

    # routing: exactly one incoming arc to each node
    model.addConstrs(
        (sij.sum('*', j) == 1 for j in range(NO_LOCS)),
        name='flow_in'
    )

    # no self-loop
    model.addConstrs(
        (sij[i, i] == 0 for i in range(NO_LOCS)),
        name='node_routing'
    )

    Obj_dis = grb.quicksum(
        sij[i, j] * distance_matrix[i, j]
        for i in range(NO_LOCS)
        for j in range(NO_LOCS)
    )

    model._s = sij
    return model, Obj_dis

def add_group_route_cons(instance, model):
    """
    Add routing constraints so that classes are visited in nondecreasing order.
    Assumption:
    - instance['class'] is already numeric
    - customer ids are 1, 2, ..., NO_PICKS
    - depot is node 0
    """
    NO_PICKS = len(instance)

    # build id -> class lookup once
    class_map = instance.set_index('id')['class'].to_dict()

    min_class = min(class_map.values())
    max_class = max(class_map.values())

    # depot can only go to the minimum-class items
    # only maximum-class items can go back to depot
    for i in range(1, NO_PICKS + 1):
        class_i = class_map[i]

        if class_i != min_class:
            model.addConstr(model._s[0, i] == 0, name=f'depot_{0}_{i}')

        if class_i != max_class:
            model.addConstr(model._s[i, 0] == 0, name=f'depot_{i}_{0}')

    # class order: cannot go from higher class number priority? 
    # Here rule is: smaller class = earlier visit, so disallow going from larger class to smaller class.
    for i in range(1, NO_PICKS + 1):
        class_i = class_map[i]
        for j in range(1, NO_PICKS + 1):
            if i == j:
                continue

            class_j = class_map[j]

            # if i is later class than j, arc i->j is forbidden
            if class_i > class_j:
                model.addConstr(model._s[i, j] == 0, name=f'visit_class_{i}_{j}')

    return model

# Callback - use lazy constraints to eliminate sub-tours
def subtourelim(model, where):
    if where == grb.GRB.Callback.MIPSOL:
        # make a list of edges selected in the solution
        x_vals = model.cbGetSolution(model._s)
        selected = grb.tuplelist((i, j) for i, j in model._s.keys()
                        if x_vals[i, j] > 0.5)
        # find the shortest cycle in the selected edge list
        if selected:
            tour = subtour(selected)
            if tour and 0 not in tour:
                # add subtour elimination constr. for every pair of cities in tour
#                         print(f'tours: {selected} separating cycle {tour}')
                model.cbLazy(grb.quicksum(model._s[i, j]
                                         for i, j in permutations(tour, 2)) <= len(tour)-1)

def subtour(edges):
    G = nx.DiGraph()
    G.add_edges_from(edges)
    cycle = None
    min_length = len(edges)
    for this_cycle in nx.simple_cycles(G):
        b_ln = len(this_cycle) < min_length
        b_depot = 0 not in this_cycle
        if b_ln and b_depot:
            cycle = this_cycle
            min_length = len(this_cycle)
    return cycle


def get_path(mdl):
    path = []
    s = []
    path.append(0)
    
    NO_LOCS = int(np.sqrt(len(mdl._s)))
    for i in range(NO_LOCS):
        t=[]
        for j in range(NO_LOCS):
            if mdl._s[i, j].X > 0.1:
                t.append(j)
        s.append(t)
        if len(t)>1:
            print(t)
    
    next_l = s[0][0]
    while next_l != 0:
        path.append(next_l)
        next_l = s[next_l][0]
    path.append(0)
    
    return path


def get_feasible_route(mdl):
    if mdl.status in (3, 4):
        print('Model is infeasible. Computing IIS')
        mdl.computeIIS()
        mdl.write('inf.ilp')
        return 'infeasible model'
    elif mdl.status in (2, 9):
        # Print number of solution stored
        if mdl.SolCount == 0:
            return 'infeasible solution'
        else:
            path=get_path(mdl)
            return path


def gurobi_routing_group(instance, picking_locations):
    """
    Minimize picking distance including group constraints (ignore packing).
    """
    mdl = grb.Model('Routing_group')
    mdl.setParam('OutputFlag', 0)

    mdl, dis = make_routing_model(picking_locations, mdl)
    mdl = add_group_route_cons(instance, mdl)

    mdl.Params.lazyConstraints = 1
    mdl.optimize(subtourelim)

    status = mdl.Status

    if status == grb.GRB.OPTIMAL:
        path = get_feasible_route(mdl)
        return path, mdl.ObjVal, mdl.Runtime

    elif status == grb.GRB.INFEASIBLE:
        print("Model is infeasible. Computing IIS...")
        mdl.computeIIS()
        mdl.write("routing_group.ilp")
        return None, None, mdl.Runtime

    else:
        print(f"Optimization ended with status {status}.")
        return None, None, mdl.Runtime


def update_dis(dis, bd_locs, loc_coord, p_result):
    depot_coord = loc_coord[loc_coord['id'] == 0]
    for l_id in bd_locs:
        l_coord = loc_coord[loc_coord['id'] == l_id]
        nl_id = int(p_result[p_result['id'] == l_id].index.values)
        nl_id = p_result.loc[nl_id+1, 'id']        
        nl_coord = loc_coord[loc_coord['id'] == nl_id]                
        dis = dis - dis_two_node(l_coord, nl_coord) + dis_two_node(l_coord, depot_coord) + dis_two_node(nl_coord, depot_coord)    
    return dis

def mult_back_depot_dis(p_result, loc_coord, dis, bins_f_item):
    bd_locs = []
    if len(bins_f_item) == 1:
        return dis, bd_locs
    else:
        for i in range(1, len(bins_f_item)):
            nb_f_index = int(p_result[p_result['id'] == bins_f_item[i]].index.values)
            # You must return to depot to pick a new pallet before picking the first item in the pallet
            bd_locs.append(p_result.loc[nb_f_index-1,:].id) 
            # loc_coord = instance_generate.get_adjusted_coords(locations)
            new_dis = update_dis(dis, bd_locs, loc_coord, p_result)
    
    return new_dis, bd_locs
    
def Algorithm_1(instance, locations):
    path, dis, cpu_t = gurobi_routing_group(instance, locations)
    instance = sort_items_by_path(path, instance)
    p_result, u_h = maxrects.mr_ml_seq_stabi(instance)
    return p_result, dis, path, u_h
