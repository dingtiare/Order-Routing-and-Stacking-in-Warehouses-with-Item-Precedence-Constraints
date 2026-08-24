#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Wed Oct 19 11:22:11 2022

@author: dingtianrong
"""

import numpy as np
import config
import pandas as pd

D = config.HORIZ_AISLES*config.HORIZ_AISLE_DEPTH + config.SHELF_ROWS*config.UNIT_SHELF_DEPTH

def dis_x(x_i, x_j):
    return np.abs(x_i-x_j)

def dis_y(x_i, x_j, y_i, y_j):
    if x_i == x_j:
        return np.abs(y_i-y_j)
    else:
        return min(y_i+y_j-config.UNIT_SHELF_DEPTH, 2*D-y_i-y_j-config.UNIT_SHELF_DEPTH)
    
def get_adjusted_coords(p_locations):
    x_aisle_1 = config.AISLE_WIDTH/2 + config.UNIT_SHELF_WIDTH
    step = config.UNIT_SHELF_WIDTH*config.TOUCH_SHELFS_X + config.AISLE_WIDTH
    pl_coord = []
    for i in range(len(p_locations)):
        pl_x = x_aisle_1 + (p_locations.loc[i,'aisle_x']-1)*step
        pl_y = config.HORIZ_AISLE_DEPTH/2 + p_locations.loc[i,'row_y']*config.UNIT_SHELF_DEPTH
        pl_coord.append([pl_x, pl_y]) 
        
    pl_coord = pd.DataFrame(pl_coord)
    pl_coord.columns=['x','y']
    pl_coord['id'] = np.arange(len(pl_coord))
    return pl_coord

def get_distance_matrix(picking_locations):
    dis_matrix=np.zeros((len(picking_locations),len(picking_locations)))
    if 'x' not in list(picking_locations.columns):
        adjusted_locations = get_adjusted_coords(picking_locations)
    else:
        adjusted_locations = picking_locations
    for i in range(len(adjusted_locations)):
        id_i = int(adjusted_locations.loc[i,'id'])
        x_i=adjusted_locations.loc[i,'x']
        y_i=adjusted_locations.loc[i,'y']
        for j in range(i+1,len(adjusted_locations)):
            id_j = int(adjusted_locations.loc[j,'id'])
            x_j=adjusted_locations.loc[j,'x']
            y_j=adjusted_locations.loc[j,'y']
            dis=dis_x(x_i, x_j) + dis_y(x_i, x_j, y_i, y_j)
            dis_matrix[id_i,id_j] = dis_matrix[id_j,id_i]=dis
    return dis_matrix


