#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Mon Mar 20 13:53:57 2023

@author: dingtianrong
"""

import pandas as pd
import numpy as np
import copy
import algorithm2
import algorithm1
import tabu_search_class

def DHL_loc_case_t(cases, t):
    case_t = copy.deepcopy(cases[cases['cases'] == t])
    case_t.sort_values(by='id',inplace=True)
    case_t.index=np.arange(len(case_t))
    # loc's info
    loc_t = pd.DataFrame(columns=['x','y','id'])
    depot_x = 2400
    depot_y = 561
    loc_t.loc[0] = [depot_x, depot_y, 0]
    loc_t = pd.concat([loc_t,case_t[['x','y','id']]])
    loc_t.index=np.arange(len(loc_t))
    case_t = case_t[['id', 'width', 'depth', 'height', 'volume', 'class', 'x', 'y']]
    case_t['volume'] = case_t['width']*case_t['depth']*case_t['height']
    case_t.index = np.arange(len(case_t))
    return case_t, loc_t
    
    
if __name__=="__main__":
    # >>> read cases
    cases = pd.read_excel('...')
    
    tasks = list(set(cases['cases']))
    for i in tasks:
        instance, p_locs = DHL_loc_case_t(cases, i)
        
        # >>> Algorithm 1
        stack_1, dis_1, path_1, uh_1 = algorithm1.Algorithm_1(instance, p_locs)
        print([i, 'Algorithm 1', np.round(dis_1*0.0254) + round(uh_1*0.0254*0.1, 3)])
        
        # >>> Algorithm 2
        stack_2, dis_2, uh_2 = algorithm2.Algorithm_2(p_locs, instance)
        print([i, 'Algorithm 2', np.round(dis_2*0.0254) + round(uh_2*0.0254*0.1, 3)])
        
        # >>> Tabu Search
        stack_Tabu, dis_Tabu, uh_Tabu, feasible = tabu_search_class.Algorithm_Tabu(p_locs, instance)
        print([i, 'Tabu Search', np.round(dis_Tabu*0.0254) + round(uh_Tabu*0.0254*0.1, 3)])
        