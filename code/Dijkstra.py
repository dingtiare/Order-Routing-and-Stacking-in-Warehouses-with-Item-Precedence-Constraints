#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Tue Aug 15 09:54:35 2023

@author: dingtianrong
"""

import networkx as nx

import numpy as np
import pandas as pd

import copy
import get_dis_matrix, instance_generate, TSP, config
max = 90000

def dijkstra(graph, startIndex, path, cost, max):
    """
    求解各节点最短路径，获取path，和cost数组，
    path[i] 表示vi节点的前继节点索引，一直追溯到起点。
    cost[i] 表示vi节点的花费
    """
    lenth = len(graph)
    v = [0] * lenth
    # 初始化 path，cost，V
    for i in range(lenth):
        if i == startIndex:
            v[startIndex] = 1
        else:
            cost[i] = graph[startIndex][i]
            path[i] = (startIndex if (cost[i] < max) else -1)
    # print v, cost, path
    for i in range(1, lenth):
        minCost = max
        curNode = -1
        for w in range(lenth):
            if v[w] == 0 and cost[w] < minCost:
                minCost = cost[w]
                curNode = w
        # for 获取最小权值的节点
        if curNode == -1: break
        # 剩下都是不可通行的节点，跳出循环
        v[curNode] = 1
        for w in range(lenth):
            if v[w] == 0 and (graph[curNode][w] + cost[curNode] < cost[w]):
                cost[w] = graph[curNode][w] + cost[curNode] # 更新权值
                path[w] = curNode # 更新路径
        # for 更新其他节点的权值（距离）和路径
    return None

def manhattan_distance(x_i, y_i, x_j, y_j):
    """Calculates the manhattan distance between points A and B"""
    return np.abs(x_j-x_i) + np.abs(y_j-y_i)

def node_network(p_locations):
    locations = instance_generate.get_adjusted_coords(p_locations)
    locations = TSP.add_endpoints(locations,
                                config.SHELF_ROWS+(config.HORIZ_AISLES-0.5)*config.HORIZ_AISLE_DEPTH, 
                                config.HORIZ_AISLE_DEPTH/2)
    dis_matrix =np.full((len(locations),len(locations)), max, dtype=float)
    locations['node_index'] = np.arange(len(locations))
    # link nodes in the same aisle
    x_aisles = pd.DataFrame(locations[['x']]).drop_duplicates()
    x_aisles.sort_values(by='x', inplace = True)
    x_aisles.index = np.arange(len(x_aisles))
    for i in range(len(x_aisles)):
        x_i = x_aisles.loc[i,'x']
        i_nodes = copy.deepcopy(locations[locations['x'] == x_i])
        i_nodes.sort_values(by='y', inplace = True)
        i_nodes.index = np.arange(len(i_nodes))
        for j in range(len(i_nodes)-1):
            dis = manhattan_distance(i_nodes.loc[j,'x'], i_nodes.loc[j,'y'], 
                               i_nodes.loc[j+1,'x'], i_nodes.loc[j+1,'y'])
            dis_matrix[i_nodes.loc[j,'node_index'], i_nodes.loc[j+1,'node_index']] = dis
            dis_matrix[i_nodes.loc[j+1,'node_index'], i_nodes.loc[j,'node_index']] = dis
    # link nodes in the cross aisle
    for i in range(len(x_aisles)-1):
        x_i = x_aisles.loc[i,'x']
        i_nodes = copy.deepcopy(locations[locations['x'] == x_i])
        ai_node = i_nodes[i_nodes['y'] == i_nodes['y'].max() ]
        bi_node = i_nodes[i_nodes['y'] == i_nodes['y'].min() ]
        bi_node = bi_node[bi_node['id']!= 0]
        
        x_ni = x_aisles.loc[i+1,'x']
        ni_nodes = copy.deepcopy(locations[locations['x'] == x_ni])
        ani_node = ni_nodes[ni_nodes['y'] == ni_nodes['y'].max() ]
        bni_node = ni_nodes[ni_nodes['y'] == ni_nodes['y'].min() ]
        bni_node = bni_node[bni_node['id']!= 0]
        
        
        a_dis = manhattan_distance(ai_node.x.values[0], ai_node.y.values[0], 
                                  ani_node.x.values[0], ani_node.y.values[0])
        dis_matrix[ai_node.node_index.values[0], ani_node.node_index.values[0]] = a_dis
        dis_matrix[ani_node.node_index.values[0], ai_node.node_index.values[0]] = a_dis
        
        b_dis = manhattan_distance(bi_node.x.values[0], bi_node.y.values[0], 
                                  bni_node.x.values[0], bni_node.y.values[0])
        dis_matrix[bi_node.node_index.values[0], bni_node.node_index.values[0]] = b_dis
        dis_matrix[bni_node.node_index.values[0], bi_node.node_index.values[0]] = b_dis
    
    return dis_matrix, locations

def dijkstra_distance(p_locations, start_node, end_node):
    dis_matrix, locations = node_network(p_locations)
    # locations = instance_generate.get_adjusted_coords(p_locations)
    # dis_matrix = get_dis_matrix.get_distance_matrix(p_locations)
    path = [0] * len(dis_matrix)
    cost = [0] * len(dis_matrix)
    dijkstra(dis_matrix, start_node, path, cost, max)
    return cost[end_node]

def build_G(p_locations):
    locations = instance_generate.get_adjusted_coords(p_locations)
    locations = TSP.add_endpoints(locations,
                                config.SHELF_ROWS+(config.HORIZ_AISLES-0.5)*config.HORIZ_AISLE_DEPTH, 
                                config.HORIZ_AISLE_DEPTH/2)
    # add node
    G = nx.Graph()
    for i in range(len(locations)):
        G.add_node(locations.loc[i,'id'],
                   pos=(locations.loc[i,'x'],locations.loc[i,'y']))
    # link nodes in the same aisle
    x_aisles = pd.DataFrame(locations[['x']]).drop_duplicates()
    x_aisles.sort_values(by='x', inplace = True)
    x_aisles.index = np.arange(len(x_aisles))
    for i in range(len(x_aisles)):
        x_i = x_aisles.loc[i,'x']
        i_nodes = copy.deepcopy(locations[locations['x'] == x_i])
        i_nodes.sort_values(by='y', inplace = True)
        i_nodes.index = np.arange(len(i_nodes))
        for j in range(len(i_nodes)-1):
            dis = manhattan_distance(i_nodes.loc[j,'x'], i_nodes.loc[j,'y'], 
                               i_nodes.loc[j+1,'x'], i_nodes.loc[j+1,'y'])
            G.add_edge(i_nodes.loc[j,'id'], 
                       i_nodes.loc[j+1,'id'], weight=dis) 
            
    # link nodes in the cross aisle
    for i in range(len(x_aisles)-1):
        x_i = x_aisles.loc[i,'x']
        i_nodes = copy.deepcopy(locations[locations['x'] == x_i])
        ai_node = i_nodes[i_nodes['y'] == i_nodes['y'].max() ]
        bi_node = i_nodes[i_nodes['y'] == i_nodes['y'].min() ]
        bi_node = bi_node[bi_node['id']!= 0] # remove depot
        
        x_ni = x_aisles.loc[i+1,'x']
        ni_nodes = copy.deepcopy(locations[locations['x'] == x_ni])
        ani_node = ni_nodes[ni_nodes['y'] == ni_nodes['y'].max() ]
        bni_node = ni_nodes[ni_nodes['y'] == ni_nodes['y'].min() ]
        bni_node = bni_node[bni_node['id']!= 0]
        
        a_dis = manhattan_distance(ai_node.x.values[0], ai_node.y.values[0], 
                                  ani_node.x.values[0], ani_node.y.values[0])
        G.add_edge(ai_node.id.values[0], 
                   ani_node.id.values[0], weight=a_dis)
        
        b_dis = manhattan_distance(bi_node.x.values[0], bi_node.y.values[0], 
                                  bni_node.x.values[0], bni_node.y.values[0])
        
        G.add_edge(bi_node.id.values[0], 
                   bni_node.id.values[0], weight=b_dis)

    return G

def deal_path(path):
    dealed_path = path.split(",")
    dealed_path[0] = 0
    dealed_path[len(dealed_path)-1] = 0
    dealed_path = list(map(int, dealed_path))
    return dealed_path

def get_path_dis(G, path):
    dealed_path = deal_path(path)
    check_dis = 0
    for i in range(len(dealed_path)-1):
        check_dis += nx.dijkstra_path_length(G,dealed_path[i], dealed_path[i+1])
    return check_dis
    
def check_path_dis(p_locations, path):
    G = build_G(p_locations)
    path.index=np.arange(len(path))
    BM_path = path.loc[0, 'class-based']
    G_path = path.loc[0, 'Gurobi']
    DP_path = path.loc[0, 'DP']
    dis = []
    dis.append(get_path_dis(G, BM_path))
    dis.append(get_path_dis(G, G_path))
    dis.append(get_path_dis(G, DP_path))
    return dis

if __name__ == "__main__":
    # locations = pd.read_excel('../../../../Data/Dataset/Dataset/IJOOlocations_18_0.3.xlsx') 
#     # paths = pd.read_excel('../../../../Data/Dataset/Dataset/path.xlsx')
#     # all_dis = []
#     # NO_CASES = 10
#     # for i in range(NO_CASES):
#     # # for i in range(3, 4):
#     #     p_locations = copy.deepcopy(locations[locations['case_id'] == i])
#     #     p_locations.drop(columns=['case_id'], inplace = True)
#     #     p_locations.index=np.arange(len(p_locations))
#     #     path_i = copy.deepcopy(paths[paths['i'] == i])
#     #     dis_i = check_path_dis(p_locations, path_i)
#     #     dis_i.append(i)
#     #     all_dis.append(dis_i)
#     # all_dis = pd.DataFrame(all_dis)
    
    
    
    # i = 4
    # p_locations = copy.deepcopy(locations[locations['case_id'] == i])
    # p_locations.drop(columns=['case_id'], inplace = True)
    # p_locations.index=np.arange(len(p_locations))
    G = build_G(p_locations)
    # print(nx.dijkstra_path_length(G, 11, 0))
    
    # # [0, 2, 5, 1, 7, 12, 10, 3, 6, 4, 13, 11, 16, 18, 17, 15, 9, 8, 14, 0]
    # # path = [0, 2, 5, 1, 7, 12, 10, 3, 6, 4, 13, 11, 16, 18, 17, 15, 9, 8, 14, 0] # i =1
    # # [0, 3, 8, 2, 5, 6, 1, 7, 12, 4, 10, 15, 16, 11, 18, 9, 14, 13, 17, 0] # i = 8
    # path = [0, 3, 8, 2, 5, 6, 1, 7, 12, 4, 12, 10, 15, 16, 11, 18, 9, 14, 13, 17, 0]
    path = [0, 8, 9, 14, 13, 15, 12, 11, 18, 16, 17, 10, 5, 6, 7, 1, 3, 2, 4, 0]
    check_dis = 0
    for i in range(len(path)-1):
        check_dis += nx.dijkstra_path_length(G,path[i], path[i+1])


    # path = nx.dijkstra_path(G,0,4)
    
    # dis = 0
    # for i in range(len(path)-1):
    #     dis += dis_matrix[path[i], path[i+1]]
    
    # nx.dijkstra_path_length(G,0,4)
    
    # #Get the network layout and location node numbers of the warehouse
    # node_index,warehouse_graph=get_warehouse_network(18,17,2) #location_len,location_wid,hor_aisle_len
    # #Small case
    # x_locations=[5,4,16,19,28,31]
    # y_locations=[18,10,2,13,6,13]
    # picking_locations = np.array( list(set(zip(x_locations, y_locations))) )
    # all_dis=Node_pair_distance(warehouse_graph)
    # location_dis=picking_locations_dis(all_dis,node_index,picking_locations)
    
#     import instance_generate
#     p_locations = instance_generate.generate_locations_randomly()
    
    
    # dijkstra(dis_matrix, startIndex, path, cost, max)
    
    
    
    # p_locations = list(set(zip(pl_aisle_x, pl_row_y, l_or_r)))