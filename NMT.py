# -*- coding: utf-8 -*-
"""
Created on Tue May 25 15:49:30 2021

@author: Pooria
"""



#import numpy as np
import networkx as nx
import pandas as pd
#pip install mip

#Creating the network

G = nx.Graph()
node_df = pd.read_excel (
        r'C:\Users\Pooria\OneDrive - University of Illinois Chicago\Thesis Articles\1- Truck platooning stable matching with transferable utilities\Numerical Example\Large network\nodes.xlsx'
        )
edge_weight_df = pd.read_excel (
        r'C:\Users\Pooria\OneDrive - University of Illinois Chicago\Thesis Articles\1- Truck platooning stable matching with transferable utilities\Numerical Example\Large network\Edges.xlsx'
        )
Truck_info = pd.read_excel (
        r'C:\Users\Pooria\OneDrive - University of Illinois Chicago\Thesis Articles\1- Truck platooning stable matching with transferable utilities\Numerical Example\Large network\Truck info\Trucks information-900.xlsx'
        )
edge_vertex1_list = edge_weight_df['edge_vertex1'].tolist()
edge_vertex2_list = edge_weight_df['edge_vertex2'].tolist()
weight_list = edge_weight_df['Weight'].tolist()


def merge(list1, list2, list3):
      
    merged_list = [(list1[i], list2[i], {'weight': list3[i]}) for i in range(0, len(list1))]
    return merged_list

edge_weight_list = merge(edge_vertex1_list, edge_vertex2_list, weight_list)
G.clear()
node_list = node_df['node'].to_list()
G.add_nodes_from(node_list)
G.number_of_nodes()
G.add_edges_from(edge_weight_list)


#Defining functions for commonpaths


def is_path(G, path):
    """Returns whether or not the specified path exists

    Parameters
    ----------
    G : graph
        A NetworkX graph.

    path: list
        A list of node labels which defines the path to traverse

    Returns
    -------
    isPath: bool
        A boolean representing whether or not the path exists

    """
    for node, nbr in nx.utils.pairwise(path):
        if nbr not in G[node]:
            return False
    return True



def path_weight(G, path, weight):
    """Returns total cost associated with specified path and weight

    Parameters
    ----------
    G : graph
        A NetworkX graph.

    path: list
        A list of node labels which defines the path to traverse

    weight: string
        A string indicating which edge attribute to use for path cost

    Returns
    -------
    cost: int
        A integer representing the total cost with respect to the
        specified weight of the specified path

    Raises
    ------
    NetworkXNoPath
        If the specified edge does not exist.
    """
    multigraph = G.is_multigraph()
    cost = 0

#    if not nx.is_path(G, path):
#        raise nx.NetworkXNoPath("path does not exist")
    for node, nbr in nx.utils.pairwise(path):
        if multigraph:
            cost += min([v[weight] for v in G[node][nbr].values()])
        else:
            cost += G[node][nbr][weight]
    return cost



from itertools import islice
def k_shortest_paths(G, source, target, k, weight='weight'):
    return list(
        islice(nx.shortest_simple_paths(G, source, target, weight=weight), k)
    )

    # Python program to convert a list to string
def listToString(s): 
    
    # initialize an empty string
    str1 = "" 
    
    # traverse in the string  
    for ele in s: 
        str1 += ele  
    
    # return string  
    return str1 
      

# Python code to convert string to list character-wise
def Convert(string):
    list1=[]
    list1[:0]=string
    return list1
   
    
#LCS for paths: Takes two paths as lists and gives the list
def longestcommonpath(path1, path2):
    string1 = listToString(path1)
    string2 = listToString(path2)
    m = len(string1)
    n = len(string2)
    counter = [[0]*(n+1) for x in range(m+1)]
    longest = 0
    lcs_set = set()
    for i in range(m):
        for j in range(n):
            if string1[i] == string2[j]:
                c = counter[i][j] + 1
                counter[i+1][j+1] = c
                if c > longest:
                    lcs_set = set()
                    longest = c
                    lcs_set.add(string1[i-c+1:i+1])
                elif c == longest:
                    lcs_set.add(string2[i-c+1:i+1])
    set2list = list(lcs_set)
    list2str = listToString(set2list)
    str2list = Convert(list2str)
    commonpath = Convert(str2list)
    return commonpath

#for i in ['L', 'M', 'A', 'G', 'E', 'K', 'N', 'P']:
#    print("R", i, nx.shortest_path_length(G, 'R', i, weight = 'weight'))
#
#print("M", "A", nx.shortest_path_length(G, 'M', 'A', weight = 'weight'))


Truckspaths = []
for i in Truck_info["Truck No"]:
    row = k_shortest_paths(G, Truck_info.iat[i,1], Truck_info.iat[i,2], 3)
    Truckspaths.append(row)

shortestpaths_df = pd.DataFrame(Truckspaths)


def origintomerge(originalpath, commonpart, Graph, weight):
    origin1 = originalpath[0]
    origin2 = commonpart[0]
    path1 = nx.shortest_path(Graph, origin1, origin2, weight)
    cost1 = path_weight(Graph, path1, weight)
    return cost1




def splittodest(originalpath, commonpart, Graph, weight):
    dest1 = originalpath[len(originalpath)-1]
    dest2 = commonpart[len(commonpart)-1]
    path1 = nx.shortest_path(Graph, dest2, dest1, weight)
    cost1 = path_weight(Graph, path1, weight)
    return cost1



#Building the commonpaths data 

commonpaths = []

for i in range(len(Truck_info["Truck No"])):
    commonpaths1 = []
    for j in range(3):
        commonpaths2 = []
        for k in range(len(Truck_info["Truck No"])):
            commonpaths3 = []
            for w in range(3):
                commonpaths3.append(longestcommonpath(shortestpaths_df.iat[i, j], shortestpaths_df.iat[k, w]))
            commonpaths2.append(commonpaths3)
        commonpaths1.append(commonpaths2)
    commonpaths.append(commonpaths1)
            
path_incompatible = 0
time_incompatible = 0

for i in range(len(Truck_info["Truck No"])):
    for j in range(3):
        for k in range(len(Truck_info["Truck No"])):
            for w in range(3):
                if is_path(G, commonpaths[i][j][k][w]) == False:
                    path_incompatible += 1
                    commonpaths[i][j][k][w] = []
                if len(commonpaths[i][j][k][w]) != 0:
                    if max(
                            Truck_info.iat[i, 3] + origintomerge(shortestpaths_df.iat[i, j], commonpaths[i][j][k][w], G, weight='weight'),
                            Truck_info.iat[k, 3] + origintomerge(shortestpaths_df.iat[k, w], commonpaths[i][j][k][w], G, weight='weight')
                            ) + path_weight(G, commonpaths[i][j][k][w], weight='weight') > min(
                                    Truck_info.iat[i, 4] - splittodest(shortestpaths_df.iat[i, j], commonpaths[i][j][k][w], G, weight='weight'),
                                    Truck_info.iat[k, 4] - splittodest(shortestpaths_df.iat[k, w], commonpaths[i][j][k][w], G, weight='weight')):
                                    time_incompatible += 1
#                        print("Time Incompatible", i , j, k, w)
                                    commonpaths[i][j][k][w] = []
                

platoonop = []

for i in range(len(Truck_info["Truck No"])):
    platoonop1 = []
    for j in range(3):
        platoonop2 = []
        for k in range(len(Truck_info["Truck No"])):
            platoonop3 = []
            for w in range(3):
                platoonop3.append([])
            platoonop2.append(platoonop3)
        platoonop1.append(platoonop2)
    platoonop.append(platoonop1)



for i in range(len(Truck_info["Truck No"])):
    for j in range(3):
        for k in range(len(Truck_info["Truck No"])):
            for w in range(3):
                platoonop[i][j][k][w] = path_weight(G, commonpaths[i][j][k][w], weight='weight')
                
                
platoonop_df = pd.DataFrame(platoonop)


alpha_l = 0.78
alpha_f = 2.03
betha = 78.12



Trucksutility = []
for i in range(len(Truck_info["Truck No"])):
    Trucksutility1 = []
    for j in range(3):
        Trucksutility2 = []
        for k in range(len(Truck_info["Truck No"])):
            Trucksutility3 = []
            for w in range(3):
                Trucksutility4 = []
                for l in range(2):
                    Trucksutility4.append([])
                Trucksutility3.append(Trucksutility4)
            Trucksutility2.append(Trucksutility3)
        Trucksutility1.append(Trucksutility2)
    Trucksutility.append(Trucksutility1)

for i in range(len(Truck_info["Truck No"])):
    for j in range(3):
        for k in range(len(Truck_info["Truck No"])):
            for w in range(3):
                Trucksutility[i][j][k][w][0] = alpha_l*platoonop[i][j][k][w] - betha*(
                        path_weight(G, shortestpaths_df.iat[i, j], weight = 'weight'
                                    )-path_weight(G, shortestpaths_df.iat[i, 0], weight = 'weight'))
                Trucksutility[i][j][k][w][1] = alpha_f*platoonop[i][j][k][w] +  Truck_info.iat[i,5]*platoonop[i][j][k][w] - betha*(
                        path_weight(G, shortestpaths_df.iat[i, j], weight = 'weight'
                                    )-path_weight(G, shortestpaths_df.iat[i, 0], weight = 'weight'))
               
                if i==k:
                    Trucksutility[i][j][k][w][0] = 0
                    Trucksutility[i][j][k][w][1] = 0

xmsm = []
for i in range(len(Truck_info["Truck No"])):
    xmsm1 = []
    for j in range(3):
        xmsm2 = []
        for k in range(len(Truck_info["Truck No"])):
            xmsm3 = []
            for w in range(3):
                xmsm4 = []
                for l in range(2):
                    xmsm4.append([])
                xmsm3.append(xmsm4)
            xmsm2.append(xmsm3)
        xmsm1.append(xmsm2)
    xmsm.append(xmsm1)

B = []
for i in range(len(Truck_info["Truck No"])):
    B1 = []
    for j in range(3):
        B2 = []
        for k in range(len(Truck_info["Truck No"])):
            B3 = []
            for w in range(3):
                B4 = []
                for l in range(2):
                    B4.append([])
                B3.append(B4)
            B2.append(B3)
        B1.append(B2)
    B.append(B1)



Trucksutility[0][2][3][1][1]
xmsm[0][2][3][1][1]
#import itertools as it

# Initialize counter for situations satisfying the criteria
count_situations = 0

# Iterate through the nested loops to evaluate Trucksutility conditions
for i in range(len(Truck_info["Truck No"])):
    for j in range(3):  # Assuming j iterates over 3 paths
        for k in range(len(Truck_info["Truck No"])):
            for w in range(3):  # Assuming w iterates over 3 paths
                for l in range(2):  # l can be 0 or 1
                    # Condition 1: Both are >= 0
                    condition_1 = (
                        Trucksutility[i][j][k][w][l] >= 0 and
                        Trucksutility[k][w][i][j][1 - l] >= 0
                    )
                    
                    # Condition 2: At least one is > 0
                    condition_2 = (
                        Trucksutility[i][j][k][w][l] > 0 or
                        Trucksutility[k][w][i][j][1 - l] > 0
                    )
                    
                    # Count if both conditions are met
                    if condition_1 and condition_2:
                        count_situations += 1

# Output the result
# print(f"Number of situations satisfying the criteria: {count_situations}")
print(f"Number of undominated edges: {count_situations}")
print(f"Number of edges removed by route incompatibility: {path_incompatible}")
print(f"Number of edges removed by time incompatibility: {time_incompatible}")