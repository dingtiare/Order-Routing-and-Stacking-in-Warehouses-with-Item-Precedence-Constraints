#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Fri Apr 21 23:45:25 2023

@author: dingtianrong
"""

import pandas as pd
import numpy as np
import copy

def add_endpoints(picking_locations, a_y, b_y):
    locations = copy.deepcopy(picking_locations)
    locations.index = np.arange(len(locations))
    set_aisles = pd.DataFrame(locations['x']).drop_duplicates()
    set_aisles.sort_values(by='x', inplace = True)
    set_aisles.index = np.arange(len(set_aisles))
    for i in range(len(set_aisles)):
        locations.loc[len(locations)] = [set_aisles.loc[i, 'x'],
                                                         a_y, 'a_' + str(i+1)]
        locations.loc[len(locations)] = [set_aisles.loc[i, 'x'],
                                                         b_y, 'b_' + str(i+1)]
    return locations

def get_class_id(degr_aj, degr_bj, connect):
    if degr_aj=='0' and degr_bj=='0' and connect=='0':
        selected_class_id = 1
    elif degr_aj=='0' and degr_bj=='0' and connect=='1':
        selected_class_id = 2
    elif degr_aj=='E' and degr_bj=='0' and connect=='1':
        selected_class_id = 3
    elif degr_aj=='0' and degr_bj=='E' and connect=='1':
        selected_class_id = 4
    elif degr_aj=='E' and degr_bj=='E' and connect=='1':
        selected_class_id = 5
    elif degr_aj=='U' and degr_bj=='U' and connect=='1':
        selected_class_id = 6
    elif degr_aj=='E' and degr_bj=='E' and connect=='2':
        selected_class_id = 7
    elif degr_aj=='U' and degr_bj=='U' and connect=='2':
        selected_class_id = 8
    elif degr_aj=='U' and degr_bj=='0' and connect=='1':
        selected_class_id = 9
    elif degr_aj=='0' and degr_bj=='U' and connect=='1':
        selected_class_id = 10
    elif degr_aj=='U' and degr_bj=='E' and connect=='1':
        selected_class_id = 11
    elif degr_aj=='E' and degr_bj=='U' and connect=='1':
        selected_class_id = 12
    elif degr_aj=='U' and degr_bj=='E' and connect=='2':
        selected_class_id = 13
    elif degr_aj=='E' and degr_bj=='U' and connect=='2':
        selected_class_id = 14
    return selected_class_id

def transf_class_vertical(equiv_class_id, arc_config):
    if equiv_class_id == 1:
        if arc_config == 1:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('E', '0', '1')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('0', 'E', '1')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('0', '0', '0')
        elif arc_config == 7:
            id_aft_transf = get_class_id('U', '0', '1')
        elif arc_config == 8:
            id_aft_transf = get_class_id('0', 'U', '1')
        elif arc_config == 9:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config == 12:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config == 13:
            id_aft_transf = get_class_id('U', 'U', '2')         
        elif arc_config == 18:
            id_aft_transf = get_class_id('0', '0', '1')           

    elif equiv_class_id == 2:
        if arc_config == 6:
            id_aft_transf = get_class_id('0', '0', '1')
        else:
            id_aft_transf = 'None'
       
    elif equiv_class_id == 3:
        if arc_config == 1:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('E', '0', '1')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('E', 'E', '2')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('E', '0', '1')
        elif arc_config == 7:
            id_aft_transf = get_class_id('U', '0', '1')
        elif arc_config == 8:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config == 9:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config == 12:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config == 13:
            id_aft_transf = get_class_id('U', 'U', '2')         
        elif arc_config == 18:
            id_aft_transf = 'None' 
            
    elif equiv_class_id == 4:
        if arc_config == 1:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('0', 'E', '1')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('0', 'E', '1')
        elif arc_config == 7:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config == 8:
            id_aft_transf = get_class_id('0', 'U', '1')
        elif arc_config == 9:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config == 12:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config == 13:
            id_aft_transf = get_class_id('U', 'U', '2')         
        elif arc_config == 18:
            id_aft_transf = 'None' 
            
    elif equiv_class_id == 5:
        if arc_config == 1:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('E', 'E', '1')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 7:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 8:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 9:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 12:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 13:
            id_aft_transf = get_class_id('U', 'U', '1')         
        elif arc_config == 18:
            id_aft_transf = 'None' 

    elif equiv_class_id == 6:
        if arc_config == 1:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('U', 'U', '1')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 7:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 8:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 9:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 12:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 13:
            id_aft_transf = get_class_id('E', 'E', '1')         
        elif arc_config == 18:
            id_aft_transf = 'None' 

    elif equiv_class_id == 7:
        if arc_config == 1:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('E', 'E', '2')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config == 7:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config == 8:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config == 9:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config == 12:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config == 13:
            id_aft_transf = get_class_id('U', 'U', '2')         
        elif arc_config == 18:
            id_aft_transf = 'None' 
            
    elif equiv_class_id == 8:
        if arc_config == 1:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('U', 'U', '2')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('U', 'U', '2')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('U', 'U', '2')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('U', 'U', '2')
        elif arc_config == 7:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config == 8:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config == 9:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config == 12:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config == 13:
            id_aft_transf = get_class_id('E', 'E', '2')         
        elif arc_config == 18:
            id_aft_transf = 'None'     
   
    elif equiv_class_id == 9:
        if arc_config == 1:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('U', '0', '1')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('U', 'E', '2')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('U', '0', '1')
        elif arc_config == 7:
            id_aft_transf = get_class_id('E', '0', '1')
        elif arc_config == 8:
            id_aft_transf = get_class_id('U', 'U', '2')
        elif arc_config == 9:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config == 12:
            id_aft_transf = get_class_id('U', 'U', '2')
        elif arc_config == 13:
            id_aft_transf = get_class_id('E', 'U', '2')         
        elif arc_config == 18:
            id_aft_transf = 'None' 
 
    elif equiv_class_id == 10:
        if arc_config == 1:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('0', 'U', '1')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('0', 'U', '1')
        elif arc_config == 7:
            id_aft_transf = get_class_id('U', 'U', '2')
        elif arc_config == 8:
            id_aft_transf = get_class_id('0', 'E', '1')
        elif arc_config == 9:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('U', 'U', '2')
        elif arc_config == 12:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config == 13:
            id_aft_transf = get_class_id('U', 'E', '2')         
        elif arc_config == 18:
            id_aft_transf = 'None'    
 
    elif equiv_class_id == 11:
        if arc_config == 1:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('U', 'E', '1')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 7:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 8:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 9:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 12:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 13:
            id_aft_transf = get_class_id('E', 'U', '1')         
        elif arc_config == 18:
            id_aft_transf = 'None'  

    elif equiv_class_id == 12:
        if arc_config == 1:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('E', 'U', '1')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 7:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 8:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 9:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 12:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 13:
            id_aft_transf = get_class_id('U', 'E', '1')         
        elif arc_config == 18:
            id_aft_transf = 'None'  

    elif equiv_class_id == 13:
        if arc_config == 1:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('U', 'E', '2')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('U', 'E', '2')
        elif arc_config == 7:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config == 8:
            id_aft_transf = get_class_id('U', 'U', '2')
        elif arc_config == 9:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config == 12:
            id_aft_transf = get_class_id('U', 'U', '2')
        elif arc_config == 13:
            id_aft_transf = get_class_id('E', 'U', '2')         
        elif arc_config == 18:
            id_aft_transf = 'None' 

    elif equiv_class_id == 14:
        if arc_config == 1:
            id_aft_transf = get_class_id('U', 'E', '1')
        elif arc_config in [2, 14]:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config in [3, 15]:
            id_aft_transf = get_class_id('E', 'U', '2')        
        elif arc_config in [4, 16]:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config in [5, 17]:
            id_aft_transf = get_class_id('E', 'U', '1')
        elif arc_config == 6:
            id_aft_transf = get_class_id('E', 'U', '2')
        elif arc_config == 7:
            id_aft_transf = get_class_id('U', 'U', '2')
        elif arc_config == 8:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config == 9:
            id_aft_transf = get_class_id('U', 'U', '1')
        elif arc_config == 10:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 11:
            id_aft_transf = get_class_id('U', 'U', '2')
        elif arc_config == 12:
            id_aft_transf = get_class_id('E', 'E', '2')
        elif arc_config == 13:
            id_aft_transf = get_class_id('U', 'E', '2')         
        elif arc_config == 18:
            id_aft_transf = 'None' 
   
    return id_aft_transf

def transf_class_horizontal(equiv_class_id, arc_config):
    if equiv_class_id == 1:
        if arc_config == 5:
            id_aft_transf = get_class_id('0', '0', '0')
        else:
            id_aft_transf = 'None'
            
    elif equiv_class_id == 2:
        if arc_config == 5:
            id_aft_transf = get_class_id('0', '0', '1')
        else:
            id_aft_transf = 'None'
            
    elif equiv_class_id == 3:
        if arc_config == 2:
            id_aft_transf = get_class_id('E', '0', '1')
        elif arc_config == 5:
            id_aft_transf = get_class_id('0', '0', '1')
        else:
            id_aft_transf = 'None'
            
    elif equiv_class_id == 4:
        if arc_config == 3:
            id_aft_transf = get_class_id('0', 'E', '1')
        elif arc_config == 5:
            id_aft_transf = get_class_id('0', '0', '1')
        else:
            id_aft_transf = 'None'
            
    elif equiv_class_id == 5:
        if arc_config == 2:
            id_aft_transf = get_class_id('E', '0', '1')
        elif arc_config == 3:
            id_aft_transf = get_class_id('0', 'E', '1')
        elif arc_config == 4:
            id_aft_transf = get_class_id('E', 'E', '1')
        elif arc_config == 5:
            id_aft_transf = get_class_id('0', '0', '1')
        else:
            id_aft_transf = 'None'
            
    elif equiv_class_id == 6:
        if arc_config == 1:
            id_aft_transf = get_class_id('U', 'U', '1')
        else:
            id_aft_transf = 'None'
       
    elif equiv_class_id == 7:
        if arc_config == 4:
            id_aft_transf = get_class_id('E', 'E', '2')
        else:
            id_aft_transf = 'None'
        
    elif equiv_class_id == 8:
        if arc_config == 1:
            id_aft_transf = get_class_id('U', 'U', '2')
        else:
            id_aft_transf = 'None'

    elif equiv_class_id == 9:
        if arc_config == 6:
            id_aft_transf = get_class_id('U', '0', '1')
        else:
            id_aft_transf = 'None'

    elif equiv_class_id == 10:
        if arc_config == 7:
            id_aft_transf = get_class_id('0', 'U', '1')
        else:
            id_aft_transf = 'None'

    elif equiv_class_id == 11:
        if arc_config == 6:
            id_aft_transf = get_class_id('U', '0', '1')
        elif arc_config == 8:
            id_aft_transf = get_class_id('U', 'E', '1')
        else:
            id_aft_transf = 'None'

    elif equiv_class_id == 12:
        if arc_config == 7:
            id_aft_transf = get_class_id('0', 'U', '1')
        elif arc_config == 9:
            id_aft_transf = get_class_id('E', 'U', '1')
        else:
            id_aft_transf = 'None'

    elif equiv_class_id == 13:
        if arc_config == 8:
            id_aft_transf = get_class_id('U', 'E', '2')
        else:
            id_aft_transf = 'None'            

    elif equiv_class_id == 14:
        if arc_config == 9:
            id_aft_transf = get_class_id('E', 'U', '2')
        else:
            id_aft_transf = 'None'

    return id_aft_transf

def vertical_dis_zero(arc_config, aisle_j_nodes):
    aisle_j_nodes.sort_values(by='y', ascending=False, inplace = True)
    aisle_j_nodes.index = np.arange(len(aisle_j_nodes))
    
    if arc_config == 1:
        dis = abs(aisle_j_nodes.loc[0, 'y']-aisle_j_nodes.loc[len(aisle_j_nodes)-1, 'y'])
    
    elif arc_config == 2:
        dis = (aisle_j_nodes.loc[0, 'y']-aisle_j_nodes.loc[len(aisle_j_nodes)-2,'y'])*2
    
    elif arc_config == 3:
        dis = (aisle_j_nodes.loc[1, 'y']-aisle_j_nodes.loc[len(aisle_j_nodes)-1,'y'])*2
    
    elif arc_config == 4:
        max_gap, max_gap_point = get_max_gap(aisle_j_nodes)
        if max_gap_point == 0 or max_gap_point == len(aisle_j_nodes)-2: # equivalent to config 3 or 4
            dis = 'Failed'
       
        else:
            dis = 2*(aisle_j_nodes.loc[0, 'y']-aisle_j_nodes.loc[len(aisle_j_nodes)-1, 'y']-max_gap)
    
    elif arc_config == 5:
        dis = 2*(aisle_j_nodes.loc[0, 'y']-aisle_j_nodes.loc[len(aisle_j_nodes)-1, 'y'])
    
    elif arc_config == 6:
        dis = 0
    
    return dis
    
def vertical_dis_one(arc_config, aisle_j_nodes, end_node_id):
    aisle_j_nodes.sort_values(by='y', ascending=False, inplace = True)
    aisle_j_nodes.index = np.arange(len(aisle_j_nodes))
    end_node_index = aisle_j_nodes[aisle_j_nodes['id']==end_node_id[0]].index[0]
    
    a_j_y = aisle_j_nodes.loc[0, 'y']
    b_j_y = aisle_j_nodes.loc[len(aisle_j_nodes)-1,'y']
    
    if arc_config == 7:
        dis = (a_j_y-aisle_j_nodes.loc[len(aisle_j_nodes)-2,'y'])*2 - (a_j_y-aisle_j_nodes.loc[end_node_index,'y'])
    
    elif arc_config == 8:
        dis = (aisle_j_nodes.loc[1, 'y'] - b_j_y)*2 - (aisle_j_nodes.loc[end_node_index,'y']-b_j_y)
                
    elif arc_config == 9:
        dis = (a_j_y - b_j_y)*2 - (a_j_y - aisle_j_nodes.loc[end_node_index,'y'])
    
    elif arc_config == 10:
        dis = (a_j_y - b_j_y)*2 - (aisle_j_nodes.loc[end_node_index,'y']-b_j_y)
    
    elif arc_config == 11:
        max_gap, max_gap_point = get_max_gap(aisle_j_nodes)
        if end_node_index <= max_gap_point < len(aisle_j_nodes)-2:
            dis = (a_j_y - b_j_y)*2 - max_gap*2 - (a_j_y - aisle_j_nodes.loc[end_node_index,'y'])

        else:
            dis = 'Failed'
    
    elif arc_config == 12:
        max_gap, max_gap_point = get_max_gap(aisle_j_nodes)
        if 1 <= max_gap_point < end_node_index:
            dis = (a_j_y - b_j_y)*2 - max_gap*2 - (aisle_j_nodes.loc[end_node_index,'y'] - b_j_y)

        else:
            dis = 'Failed'
            
    return dis

def vertical_dis_two(arc_config, aisle_j_nodes, end_nodes_id):
    aisle_j_nodes.sort_values(by='y', ascending=False, inplace = True)
    aisle_j_nodes.index = np.arange(len(aisle_j_nodes))
    end_nodes_index = copy.deepcopy(aisle_j_nodes[aisle_j_nodes.id.isin(end_nodes_id)])
    end_nodes_index.sort_values(by='y', ascending=False, inplace = True)
    end_nodes_index = list(end_nodes_index.index)
    
    a_j_y = aisle_j_nodes.loc[0, 'y']
    b_j_y = aisle_j_nodes.loc[len(aisle_j_nodes)-1,'y']
    
    if arc_config == 13:
        max_gap, max_gap_point = get_max_gap(aisle_j_nodes)
        if end_nodes_index[0] <= max_gap_point < end_nodes_index[1]:
            dis = a_j_y - b_j_y - max_gap*2 + (aisle_j_nodes.loc[end_nodes_index[0], 'y']-aisle_j_nodes.loc[end_nodes_index[1],'y'])
            
        else:
            dis = 'Failed'
    
    elif arc_config == 14:
        dis = 2*(a_j_y - aisle_j_nodes.loc[len(aisle_j_nodes)-2,'y']) - (aisle_j_nodes.loc[end_nodes_index[0], 'y']-aisle_j_nodes.loc[end_nodes_index[1],'y'])
        
    elif arc_config == 15:
        dis = 2*(aisle_j_nodes.loc[1, 'y']- b_j_y) - (aisle_j_nodes.loc[end_nodes_index[0], 'y']-aisle_j_nodes.loc[end_nodes_index[1],'y']) 
            
    elif arc_config == 16:
        max_gap, max_gap_point = get_max_gap(aisle_j_nodes)
        # 16a
        if end_nodes_index[1] <= max_gap_point < len(aisle_j_nodes)-2:
            a_dis = 2*(a_j_y - b_j_y) - max_gap*2 - abs(aisle_j_nodes.loc[end_nodes_index[0], 'y']-aisle_j_nodes.loc[end_nodes_index[1],'y'])
            
        else:
            a_dis = 'Failed'
            
        # 16b
        if 1 <= max_gap_point < end_nodes_index[0]:
            b_dis = 2*(a_j_y - b_j_y) - max_gap*2 - abs(aisle_j_nodes.loc[end_nodes_index[0], 'y']-aisle_j_nodes.loc[end_nodes_index[1],'y'])
            
        else:
            b_dis = 'Failed'
                        
        # get the set of edges with minimum distance  
        if a_dis == 'Failed' and b_dis == 'Failed' :
            dis = 'Failed'
        else:
            if a_dis == 'Failed':
                dis = b_dis
            elif b_dis == 'Failed':
                dis = a_dis
            else:
                if a_dis < b_dis:
                    dis = a_dis
                else:
                    dis = b_dis
            
    elif arc_config == 17:
        dis = 2*(a_j_y - b_j_y) - abs(aisle_j_nodes.loc[end_nodes_index[0], 'y']-aisle_j_nodes.loc[end_nodes_index[1],'y'])
        
    elif arc_config == 18:
        dis = 2*abs(aisle_j_nodes.loc[1, 'y']-aisle_j_nodes.loc[len(aisle_j_nodes)-2,'y']) - abs(aisle_j_nodes.loc[end_nodes_index[0], 'y']-aisle_j_nodes.loc[end_nodes_index[1],'y'])
        
    return dis

def get_max_gap(aisle_j_nodes):
    max_gap = 0
    max_gap_point = 0
    for i in range(len(aisle_j_nodes)-1):
        gap_i = aisle_j_nodes.loc[i,'y']-aisle_j_nodes.loc[i+1,'y']
        if gap_i > max_gap:
            max_gap = gap_i
            max_gap_point = i
    return max_gap, max_gap_point

def get_vertical_edges(arc_config, aisle_j_nodes, end_nodes_id):
    aisle_j_nodes.sort_values(by='y', ascending=False, inplace = True)
    aisle_j_nodes.index = np.arange(len(aisle_j_nodes))
    end_nodes_index = copy.deepcopy(aisle_j_nodes[aisle_j_nodes.id.isin(end_nodes_id)])
    end_nodes_index.sort_values(by='y', ascending=False, inplace = True)
    end_nodes_index = list(end_nodes_index.index)
    edges_list = []
    
    if arc_config == 1:
        for i in range(len(aisle_j_nodes)-1):
            edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
    
    elif arc_config == 2:
        for i in range(len(aisle_j_nodes)-2):
            edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
            edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
    
    elif arc_config == 3:
        for i in range(1,len(aisle_j_nodes)-1):
            edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
            edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
    
    elif arc_config == 4:
        max_gap, max_gap_point = get_max_gap(aisle_j_nodes)
        if max_gap_point == 0 or max_gap_point == len(aisle_j_nodes)-2: # equivalent to config 3 or 4
            edges_list = 'Failed'
        else:
            for i in range(len(aisle_j_nodes)-1):
                if i != max_gap_point:
                    edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                    edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
    
    elif arc_config == 5:
        for i in range(len(aisle_j_nodes)-1):
            edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
            edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
    
    elif arc_config == 6:
        edges_list = []
    
    elif arc_config == 7:
        for i in range(len(aisle_j_nodes)-2):
            if i < end_nodes_index[0]:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
            else:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
    
    elif arc_config == 8:
        for i in range(1,len(aisle_j_nodes)-1):
            if i >= end_nodes_index[0]:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
            else:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
                
    elif arc_config == 9:
        for i in range(len(aisle_j_nodes)-1):
            if i < end_nodes_index[0]:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
            else:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
    
    elif arc_config == 10:
        for i in range(len(aisle_j_nodes)-1):
            if i >= end_nodes_index[0]:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
            else:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
    
    elif arc_config == 11:
        max_gap, max_gap_point = get_max_gap(aisle_j_nodes)
        if end_nodes_index[0] <= max_gap_point < len(aisle_j_nodes)-2:
            for i in range(end_nodes_index[0]):
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
            for i in range(end_nodes_index[0],len(aisle_j_nodes)-1):
                if i != max_gap_point:
                    edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                    edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
        else:
            edges_list = 'Failed'

    elif arc_config == 12:
        max_gap, max_gap_point = get_max_gap(aisle_j_nodes)
        if 1 <= max_gap_point < end_nodes_index[0]:
            for i in range(end_nodes_index[0],len(aisle_j_nodes)-1):
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
            for i in range(end_nodes_index[0]):
                if i != max_gap_point:
                    edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                    edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
        else:
            edges_list = 'Failed'

    if arc_config == 13:
        max_gap, max_gap_point = get_max_gap(aisle_j_nodes)
        if end_nodes_index[0] <= max_gap_point < end_nodes_index[1]:
            for i in range(len(aisle_j_nodes)-1):
                if i < end_nodes_index[0] or i >= end_nodes_index[1]:
                    edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
                else:
                    if i != max_gap_point:
                        edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                        edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
        else:
            edges_list = 'Failed'
    
    elif arc_config == 14:
        for i in range(len(aisle_j_nodes)-2):
            if end_nodes_index[0] <= i < end_nodes_index[1]:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
            else:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
        
    elif arc_config == 15:
        for i in range(1,len(aisle_j_nodes)-1):
            if end_nodes_index[0] <= i < end_nodes_index[1]:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
            else:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
            
    elif arc_config == 16:
        max_gap, max_gap_point = get_max_gap(aisle_j_nodes)
        # 16a
        if end_nodes_index[1] <= max_gap_point < len(aisle_j_nodes)-2:
            a_dis = 2*(aisle_j_nodes.loc[0, 'y']-aisle_j_nodes.loc[len(aisle_j_nodes)-1,'y']) - max_gap*2 - (aisle_j_nodes.loc[end_nodes_index[0], 'y']-aisle_j_nodes.loc[end_nodes_index[1],'y'])
            a_edges_list = []
            for i in range(len(aisle_j_nodes)-1):
                if i != max_gap_point:
                    if end_nodes_index[0] <= i < end_nodes_index[1]:
                        a_edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
                    else:
                        a_edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                        a_edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
        else:
            a_dis, a_edges_list = 'Failed', 'Failed'
                   
        # 16b
        if 1 <= max_gap_point < end_nodes_index[0]:
            b_dis = 2*(aisle_j_nodes.loc[0, 'y']-aisle_j_nodes.loc[len(aisle_j_nodes)-1,'y']) - max_gap*2 - (aisle_j_nodes.loc[end_nodes_index[0], 'y']-aisle_j_nodes.loc[end_nodes_index[1],'y'])
            b_edges_list = []
            for i in range(len(aisle_j_nodes)-1):
                if i != max_gap_point:
                    if end_nodes_index[0] <= i < end_nodes_index[1]:
                        b_edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
                    else:
                        b_edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                        b_edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
        else:
            b_dis, b_edges_list = 'Failed', 'Failed'
                        
        # get the set of edges with minimum distance
        if a_dis == 'Failed':
            edges_list = copy.deepcopy(b_edges_list)
        elif b_dis == 'Failed':
            edges_list = copy.deepcopy(a_edges_list)
        elif a_dis < b_dis and a_dis != 'Failed' and b_dis != 'Failed':
            edges_list = copy.deepcopy(a_edges_list)
        else:
            edges_list = copy.deepcopy(b_edges_list)            
            
    elif arc_config == 17:
        for i in range(len(aisle_j_nodes)-1):
            if end_nodes_index[0] <= i < end_nodes_index[1]:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
            else:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
            
    elif arc_config == 18:
        for i in range(1, len(aisle_j_nodes)-2):
            if end_nodes_index[0] <= i < end_nodes_index[1]:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'single'])
            else:
                edges_list.append([aisle_j_nodes.loc[i,'id'], aisle_j_nodes.loc[i+1,'id'], 'pair'])
                edges_list.append([aisle_j_nodes.loc[i+1,'id'], aisle_j_nodes.loc[i,'id'], 'pair'])
        
    return edges_list

def get_horizontal_dis(arc_config, aisle_j_number, aisle_jplus1_number, delta_x):
    if arc_config in [1, 2, 3]:
        dis = delta_x*2
        
    elif arc_config == 4:
        dis = delta_x*4
        
    elif arc_config == 5:
        dis = 0

    elif arc_config in [6, 7]:
        dis = delta_x
        
    elif arc_config in [8, 9]:
        dis = delta_x*3

    return dis

def get_horizontal_edges(arc_config, aisle_j_number, aisle_jplus1_number, delta_x):
    edges_list = []
    if arc_config == 1:
        edges_list.append(['a_' + str(aisle_j_number), 'a_' + str(aisle_jplus1_number), 'single'])
        edges_list.append(['b_' + str(aisle_j_number), 'b_' + str(aisle_jplus1_number), 'single'])
        
    elif arc_config == 2:
        edges_list.append(['a_' + str(aisle_j_number), 'a_' + str(aisle_jplus1_number), 'pair'])
        edges_list.append(['a_' + str(aisle_jplus1_number), 'a_' + str(aisle_j_number), 'pair'])
        
    elif arc_config == 3:
        edges_list.append(['b_' + str(aisle_j_number), 'b_' + str(aisle_jplus1_number), 'pair'])
        edges_list.append(['b_' + str(aisle_jplus1_number), 'b_' + str(aisle_j_number), 'pair'])
        
    elif arc_config == 4:
        edges_list.append(['a_' + str(aisle_j_number), 'a_' + str(aisle_jplus1_number), 'pair'])
        edges_list.append(['a_' + str(aisle_jplus1_number), 'a_' + str(aisle_j_number), 'pair'])
        edges_list.append(['b_' + str(aisle_j_number), 'b_' + str(aisle_jplus1_number), 'pair'])
        edges_list.append(['b_' + str(aisle_jplus1_number), 'b_' + str(aisle_j_number), 'pair'])
        
    elif arc_config == 5:
        edges_list = []

    elif arc_config == 6:
        edges_list.append(['a_' + str(aisle_j_number), 'a_' + str(aisle_jplus1_number), 'single'])

    elif arc_config == 7:
        edges_list.append(['b_' + str(aisle_j_number), 'b_' + str(aisle_jplus1_number), 'single'])
        
    elif arc_config == 8:
        edges_list.append(['a_' + str(aisle_j_number), 'a_' + str(aisle_jplus1_number), 'single'])
        edges_list.append(['b_' + str(aisle_j_number), 'b_' + str(aisle_jplus1_number), 'pair'])
        edges_list.append(['b_' + str(aisle_jplus1_number), 'b_' + str(aisle_j_number), 'pair'])

    elif arc_config == 9:
        edges_list.append(['a_' + str(aisle_j_number), 'a_' + str(aisle_jplus1_number), 'pair'])
        edges_list.append(['a_' + str(aisle_jplus1_number), 'a_' + str(aisle_j_number), 'pair'])
        edges_list.append(['b_' + str(aisle_j_number), 'b_' + str(aisle_jplus1_number), 'single'])

    return edges_list

def init_L1plus(aisle_i_nodes, end_nodes_id):
    # init the L1+
    no_end_nodes = aisle_i_nodes[aisle_i_nodes.id.isin(end_nodes_id)]
    L1plus=[]
    
    if len(no_end_nodes) == 0:
        if len(aisle_i_nodes) == 2:
            for arc_config in range(1,7):
                dis = vertical_dis_zero(arc_config, aisle_i_nodes)
                id_aft_transf = transf_class_vertical(1, arc_config)
                L1plus.append([dis, 'None', arc_config, id_aft_transf])
        else:
            for arc_config in range(1,6):
                dis = vertical_dis_zero(arc_config, aisle_i_nodes)
                id_aft_transf = transf_class_vertical(1, arc_config)
                L1plus.append([dis, 'None', arc_config, id_aft_transf])
            
    elif len(no_end_nodes) == 1: 
        for arc_config in range(7,13):
            dis = vertical_dis_one(arc_config, aisle_i_nodes, list(no_end_nodes['id']))
            id_aft_transf = transf_class_vertical(1, arc_config)
            L1plus.append([dis, 'None', arc_config, id_aft_transf])        

    elif len(no_end_nodes) == 2:
        for arc_config in range(13,19):
            dis = vertical_dis_two(arc_config, aisle_i_nodes, list(no_end_nodes['id']))
            id_aft_transf = transf_class_vertical(1, arc_config)
            L1plus.append([dis, 'None', arc_config, id_aft_transf])          
            
    L1plus = pd.DataFrame(L1plus)
    L1plus.columns = ['dis', 'parent_TPS', 'arc_config', 'equiv_class']
    L1plus.drop(L1plus[(L1plus['dis']=='Failed')].index, inplace = True)
    L1plus.sort_values(by='equiv_class', inplace = True)
    L1plus.index = np.arange(len(L1plus))
    return L1plus

def expand_horizontal_aisle(equiv_classes, aisle_j_number, aisle_jplus1_number, delta_x):
    """
    Transformation of the equivalence classes from L_{j}^+ to L_{j+1}^-
    """
    candidate_transfs = []
    for i in range(len(equiv_classes)):
        candidate_transfs.extend(
            candi_transfs_horizontal(equiv_classes.loc[i,'equiv_class'], 
                                      aisle_j_number, aisle_jplus1_number, delta_x, 
                                      equiv_classes.loc[i,'dis']))
    return deal_candi_transfs(candidate_transfs)

def candi_transfs_horizontal(equiv_clas_id, aisle_j_number, aisle_jplus1_number, delta_x, pre_dis):
    candidate_transfs=[]
    for arc_config in range(1,10):
        if arc_config != 5:
            dis = get_horizontal_dis(arc_config, aisle_j_number, aisle_jplus1_number, delta_x)
            id_aft_transf = transf_class_horizontal(equiv_clas_id, arc_config)
            candidate_transfs.append([dis+pre_dis, equiv_clas_id, arc_config, id_aft_transf])
    return candidate_transfs

def deal_candi_transfs(candidate_transfs):
    # delete None equivalence class
    candidate_transfs = pd.DataFrame(candidate_transfs)
    candidate_transfs.columns = ['dis', 'parent_TPS', 'arc_config', 'equiv_class']
    candidate_transfs = candidate_transfs[candidate_transfs['equiv_class'] != 'None' ]
    # select the equivalence classes with minimum distance
    class_ids = candidate_transfs['equiv_class'].unique()
    for i in range(len(class_ids)):
        temp = candidate_transfs[candidate_transfs['equiv_class'] == class_ids[i]]
        temp = temp[temp['dis'] == temp['dis'].min()]
        if i == 0:
            dealed_candidate_transfs = temp
        else:
            dealed_candidate_transfs = pd.concat([dealed_candidate_transfs, temp])
    dealed_candidate_transfs.drop_duplicates(inplace = True)
    dealed_candidate_transfs.sort_values(by='equiv_class', inplace = True)
    dealed_candidate_transfs.index = np.arange(len(dealed_candidate_transfs))
    return dealed_candidate_transfs

def candi_transfs_vertical(equiv_clas_id, aisle_j_nodes, start_end_nodes_id, pre_dis):
    end_nodes_j = aisle_j_nodes[aisle_j_nodes.id.isin(start_end_nodes_id)]
    candidate_transfs=[]
    
    if len(end_nodes_j) == 0:
        for arc_config in range(1,6):
            dis = vertical_dis_zero(arc_config, aisle_j_nodes)
            id_aft_transf = transf_class_vertical(equiv_clas_id, arc_config)
            if dis != 'Failed':
                candidate_transfs.append([dis+pre_dis, equiv_clas_id, arc_config, id_aft_transf])
                
    elif len(end_nodes_j) == 1 and len(aisle_j_nodes) == 2: 
        arc_config = 6
        dis = vertical_dis_one(arc_config, aisle_j_nodes, list(end_nodes_j['id']))
        id_aft_transf = transf_class_vertical(equiv_clas_id, arc_config)
        if dis != 'Failed':
            candidate_transfs.append([dis+pre_dis, equiv_clas_id, arc_config, id_aft_transf])  
            
    elif len(end_nodes_j) == 1 and len(aisle_j_nodes) > 2: 
        for arc_config in range(7,13):
            dis = vertical_dis_one(arc_config, aisle_j_nodes, list(end_nodes_j['id']))
            id_aft_transf = transf_class_vertical(equiv_clas_id, arc_config)
            if dis != 'Failed':
                candidate_transfs.append([dis+pre_dis, equiv_clas_id, arc_config, id_aft_transf])    

    elif len(end_nodes_j) == 2:
        for arc_config in range(13,19):
            dis = vertical_dis_two(arc_config, aisle_j_nodes, list(end_nodes_j['id']))
            id_aft_transf = transf_class_vertical(equiv_clas_id, arc_config)
            if dis != 'Failed':
                candidate_transfs.append([dis+pre_dis, equiv_clas_id, arc_config, id_aft_transf])        
    
    return candidate_transfs


# equiv_classes, aisle_j_nodes, start_end_nodes_id = present_classes, aisle_i_nodes, start_end_nodes_id
def expand_vertical_aisle(equiv_classes, aisle_j_nodes, start_end_nodes_id):
    """
    Transformation of the equivalence classes from Lj- to Lj+
    """
    candidate_transfs = []
    for i in range(len(equiv_classes)):
        candidate_transfs.extend(
            candi_transfs_vertical(equiv_classes.loc[i,'equiv_class'],
                                aisle_j_nodes,start_end_nodes_id,
                                equiv_classes.loc[i,'dis']))
    return deal_candi_transfs(candidate_transfs)

def class_change_process(locations,start_end_nodes_id):
    set_aisles = pd.DataFrame(locations['x']).drop_duplicates()
    set_aisles.sort_values(by='x', inplace = True)
    set_aisles.index = np.arange(len(set_aisles))
    results = []
    # start from aisle 1
    aisle_i_nodes = copy.deepcopy(locations[locations['x'] == set_aisles.loc[0,'x']])
    L1plus = init_L1plus(aisle_i_nodes, start_end_nodes_id)
    results.append(L1plus)
    for i in range(1, len(set_aisles)):
        aisle_i_nodes = copy.deepcopy(locations[locations['x'] == set_aisles.loc[i,'x']])
        # expand by horizontal aisle
        present_classes = results[len(results)-1]
        results.append(expand_horizontal_aisle(present_classes, i, i+1, set_aisles.loc[i,'x']-set_aisles.loc[i-1,'x']))
        # expand by vertical aisle
        present_classes = results[len(results)-1]
        results.append(expand_vertical_aisle(present_classes, aisle_i_nodes, start_end_nodes_id))
    return results

def optimal_transfors(class_change_proc):
    min_dis_class = class_change_proc[len(class_change_proc)-1]
    min_dis_class = min_dis_class[min_dis_class.equiv_class.isin([2,3,4,5])]
    min_dis_class = min_dis_class.drop(min_dis_class[min_dis_class['dis'] > min_dis_class['dis'].min() ].index)
    class_change_proc[len(class_change_proc)-1] = min_dis_class
    # remove intermediate classes that are not in the optimal path
    for i in range(len(class_change_proc)-2,-1,-1):
        dealed_classes = copy.deepcopy(class_change_proc[i])
        dealed_classes = dealed_classes[dealed_classes['equiv_class'].isin(class_change_proc[i+1]['parent_TPS'].tolist())]
        dealed_classes.index = np.arange(len(dealed_classes))
        class_change_proc[i] = dealed_classes
    return class_change_proc

def graph_arc_configs(class_change_proc):
    # trace back
    if len(class_change_proc) > 1:
        graph = pd.DataFrame()
        for i in range(len(class_change_proc)):
            if i == 0:
                l_trans = class_change_proc[i]
                l_trans.index = np.arange(len(l_trans))
                graph['arc'+str(i+1)] = [l_trans.loc[0,'arc_config']]
                # graph.append(l_trans.loc[0,'arc_config'])
                parent_TPS = l_trans.loc[0,'equiv_class']
            else:
                l_trans = class_change_proc[i]
                l_trans = l_trans[l_trans['parent_TPS'] == parent_TPS]
                l_trans.index = np.arange(len(l_trans))
                graph['arc'+str(i+1)] = [l_trans.loc[0,'arc_config']]
                # graph.append(l_trans.loc[0,'arc_config'])
                parent_TPS = l_trans.loc[0,'equiv_class']
      
        # for i in range(len(class_change_proc)-1,0,-1):
        #     print(i)
        #     current_class = class_change_proc[i]
        #     current_class = current_class[['arc_config', 'parent_TPS']]
        #     current_class.columns = ['arc'+str(i+1), 'merge_id'+str(i)]
        #     parent_class = class_change_proc[i-1]
        #     parent_class = parent_class[['arc_config', 'equiv_class']]
        #     parent_class.columns = ['arc'+str(i), 'merge_id'+str(i)]
        #     merged_data = pd.merge(current_class, parent_class, on = 'merge_id'+str(i))
        #     merged_data.drop(['merge_id'+str(i)], axis=1, inplace=True)
        #     global all_graphs
        #     if i == len(class_change_proc)-1 :
        #         all_graphs = merged_data
        #     else:
        #         all_graphs = pd.merge(all_graphs, merged_data, on = 'arc'+str(i+1) )
        # all_graphs.drop_duplicates(inplace = True)
        # all_graphs.index = np.arange(len(all_graphs))
        # # reverse columns
        # df_columns = all_graphs.columns.to_list()
        # df_columns.reverse()
        # all_graphs = all_graphs[df_columns]
    else:
        graph = class_change_proc[0]['arc_config']
        graph = pd.DataFrame(graph)
        graph.columns = ['arc1']
    return graph

def all_min_graphs(class_change_proc):
    # only keep the equivalence classes with the minimum distance in the last aisle
    class_change_proc = optimal_transfors(class_change_proc)
    # arc configs in the optimal route
    all_graphs = graph_arc_configs(class_change_proc)
    return all_graphs

def get_aisle_number(aisle_i_nodes):
    aisle_i_nodes.index = np.arange(len(aisle_i_nodes))
    for i in range(len(aisle_i_nodes)):
        location_id = str(aisle_i_nodes.loc[i, 'id'])
        if not location_id.isdigit():
            location_id = list(location_id)
            if len(location_id)>3:
                return int(location_id[2])*10+int(location_id[3])
            else:
                return int(location_id[2])

def min_graph_edges(graph_config, locations, end_nodes_id):
    set_aisles = pd.DataFrame(locations['x']).drop_duplicates()
    set_aisles.sort_values(by='x', inplace = True)
    set_aisles.index = np.arange(len(set_aisles))
    edges_list = []
    
    for i in range(len(set_aisles)):
        aisle_i_nodes = copy.deepcopy(locations[locations['x'] == set_aisles.loc[i,'x']])
        end_nodes_i = aisle_i_nodes[aisle_i_nodes.id.isin(end_nodes_id)]
        if i > 0:
            # expand by horizontal aisle
            aisle = get_aisle_number(aisle_i_nodes)
            last_aisle = copy.deepcopy(locations[locations['x'] == set_aisles.loc[i-1,'x']])
            last_aisle = get_aisle_number(last_aisle)
            horiz_edges = get_horizontal_edges(graph_config[i*2-1], last_aisle, aisle, set_aisles.loc[i,'x']-set_aisles.loc[i-1,'x'])
            edges_list.extend(horiz_edges)
            
        # expand by vertical aisle
        verti_edges = get_vertical_edges(graph_config[i*2], aisle_i_nodes, list(end_nodes_i['id']))
        edges_list.extend(verti_edges)
        
    return edges_list

def get_adjacent_nodes(current_vertex, edges_list):
    selected_edges = edges_list[(edges_list['node_i'] == current_vertex) | (edges_list['node_j'] == current_vertex)]
    adjacent_nodes = list(set(selected_edges['node_i']).union(set(selected_edges['node_j'])))
    while current_vertex in adjacent_nodes:
        adjacent_nodes.remove(current_vertex)
    edges_count = []
    for i in range(len(adjacent_nodes)):
        edges = selected_edges[(selected_edges['node_i'] == adjacent_nodes[i]) | (selected_edges['node_j'] == adjacent_nodes[i])]
        edges_count.append(len(edges))
    adjacent_nodes = list(zip(adjacent_nodes,edges_count))
    adjacent_nodes = pd.DataFrame(adjacent_nodes)
    adjacent_nodes.columns = ['node_id', 'no_edges']
    adjacent_nodes.sort_values(by='no_edges', ascending=False, inplace = True)
    adjacent_nodes.index = np.arange(len(adjacent_nodes))
    return adjacent_nodes

def drop_expanded_edge(df_edges_list, current_vertex, expanded_vertex):
    drop_edge = df_edges_list[(df_edges_list['node_i'] == current_vertex) & (df_edges_list['node_j'] == expanded_vertex)]
    if len(drop_edge) > 0:
        df_edges_list.drop(drop_edge.index, inplace = True)
    else:
        drop_edge = df_edges_list[(df_edges_list['node_i'] == expanded_vertex) & (df_edges_list['node_j'] == current_vertex)]
        df_edges_list.drop(drop_edge.index, inplace = True)
    return df_edges_list

def visit_sequence(edges_list, start_node_id):
    edges_list = pd.DataFrame(edges_list)
    edges_list.columns = ['node_i', 'node_j', 'edge_type']
    current_vertex = start_node_id
    vertex_sequence = []
    vertex_sequence.append(current_vertex)
    
    while len(edges_list) > 0:
        adjacent_nodes = get_adjacent_nodes(current_vertex, edges_list)
        # visit a pair of parallel unvisited edges firstly
        if (adjacent_nodes['no_edges'] >= 2).any():
            candi_nodes = list(adjacent_nodes[adjacent_nodes['no_edges'] >= 2].node_id)
            # candi_nodes = list(set(unvisited_nodes).intersection(set(candi_nodes)))
            edges_list = drop_expanded_edge(edges_list, current_vertex, candi_nodes[0])
            current_vertex = candi_nodes[0]
        else:
            part_1 = edges_list[edges_list.node_i.isin(adjacent_nodes.node_id) & edges_list.node_j.isin([current_vertex])]
            part_2 = edges_list[edges_list.node_j.isin(adjacent_nodes.node_id) & edges_list.node_i.isin([current_vertex])]
            selected_edges = pd.concat([part_1, part_2])
            # then, visit unused single edges
            if (selected_edges['edge_type'] == 'single').any():
                candi_nodes = selected_edges[selected_edges['edge_type'] == 'single' ]
                candi_nodes = list(set(candi_nodes['node_i']).union(set(candi_nodes['node_j'])))
                candi_nodes.remove(current_vertex)
                edges_list = drop_expanded_edge(edges_list, current_vertex, candi_nodes[0])
                current_vertex = candi_nodes[0]
            else:
                # use the unused edge from the pair of parallel edges to go to the next vertex
                candi_nodes = list(set(selected_edges['node_i']).union(set(selected_edges['node_j'])))
                candi_nodes.remove(current_vertex)
                edges_list = drop_expanded_edge(edges_list, current_vertex, candi_nodes[0])
                current_vertex = candi_nodes[0]
        vertex_sequence.append(current_vertex)
        
    return vertex_sequence


def get_all_visit_sequence(locations, start_end_nodes_id):
    class_change_proc = class_change_process(locations,start_end_nodes_id)
    optimal_proc = optimal_transfors(class_change_proc)
    all_graphs = graph_arc_configs(optimal_proc)
    # all_graphs = all_min_graphs(optimal_proc)
    all_edges_list = []
    all_vertex_sequence = []
    if len(all_graphs) > 1:
        print(len(all_graphs))
    # for i in range(len(all_graphs)):
    for i in range(1):
        edges_list = min_graph_edges(all_graphs.loc[i], locations, start_end_nodes_id)
        vertex_sequence = visit_sequence(edges_list, start_end_nodes_id[0])
        all_edges_list.append(edges_list)
        all_vertex_sequence.append(vertex_sequence)
    dis = list(optimal_proc[len(optimal_proc)-1].dis)[0]
    return dis, all_graphs, all_edges_list, all_vertex_sequence

def get_dis(locations, start_end_nodes_id):
    class_change_proc = class_change_process(locations,start_end_nodes_id)
    optimal_proc = optimal_transfors(class_change_proc)
    dis = list(optimal_proc[len(optimal_proc)-1].dis)[0]
    return dis
    
    
    