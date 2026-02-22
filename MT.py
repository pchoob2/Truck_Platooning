# -*- coding: utf-8 -*-
"""
Created on Mon May 24 10:51:19 2021

@author: Pooria
"""

#import numpy as np
import networkx as nx
import pandas as pd
#pip install mip

#Creating the network

G = nx.Graph()
node_df = pd.read_excel (r'C:\Users\pchoob2\OneDrive - University of Illinois Chicago\Thesis Articles\1- Truck platooning stable matching with transferable utilities\Numerical Example\Large network\Nodes.xlsx')
edge_weight_df = pd.read_excel (r'C:\Users\pchoob2\OneDrive - University of Illinois Chicago\Thesis Articles\1- Truck platooning stable matching with transferable utilities\Numerical Example\Large network\Edges.xlsx')
Truck_info = pd.read_excel (r'C:\Users\pchoob2\OneDrive - University of Illinois Chicago\Thesis Articles\1- Truck platooning stable matching with transferable utilities\Numerical Example\Large network\Truck info\Trucks information-50.xlsx')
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
            

for i in range(len(Truck_info["Truck No"])):
    for j in range(3):
        for k in range(len(Truck_info["Truck No"])):
            for w in range(3):
                if is_path(G, commonpaths[i][j][k][w]) == False:
                    commonpaths[i][j][k][w] = []
                if len(commonpaths[i][j][k][w]) != 0:
                    if max(
                            Truck_info.iat[i, 3] + origintomerge(shortestpaths_df.iat[i, j], commonpaths[i][j][k][w], G, weight='weight'),
                            Truck_info.iat[k, 3] + origintomerge(shortestpaths_df.iat[k, w], commonpaths[i][j][k][w], G, weight='weight')
                            ) + path_weight(G, commonpaths[i][j][k][w], weight='weight') > min(
                                    Truck_info.iat[i, 4] - splittodest(shortestpaths_df.iat[i, j],
                                                  commonpaths[i][j][k][w], G, weight='weight'),
                                                  Truck_info.iat[k, 4] - splittodest(shortestpaths_df.iat[k, w],
                                                                commonpaths[i][j][k][w], G, weight='weight')
                                                  ):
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


alpha_l = 0.88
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
                Trucksutility3.append([])
            Trucksutility2.append(Trucksutility3)
        Trucksutility1.append(Trucksutility2)
    Trucksutility.append(Trucksutility1)

for i in range(len(Truck_info["Truck No"])):
    for j in range(3):
        for k in range(len(Truck_info["Truck No"])):
            for w in range(3):
                Trucksutility[i][j][k][w] = platoonop[i][j][k][w]*(
                        alpha_l +alpha_f
                        ) - (betha) * (
                                path_weight(
                                        G, shortestpaths_df.iat[i, j], weight = 'weight'
                                            )+ path_weight(
                                                    G, shortestpaths_df.iat[k, w], weight = 'weight'
                                                    ) - path_weight(
                                                            G, shortestpaths_df.iat[i, 0], weight = 'weight'
                                                            ) - path_weight(
                                                                    G, shortestpaths_df.iat[k, 0], weight = 'weight')
                                ) + (platoonop[i][j][k][w] * Truck_info.iat[k,5])
                if i==k:
                    Trucksutility[i][j][k][w] = 0




maxtruckutility = []
for i in range(len(Truck_info["Truck No"])):
    maxtruckutility1 = []
    for j in range(len(Truck_info["Truck No"])):
        maxtruckutility2 = []
        maxtruckutility1.append(maxtruckutility2)
    maxtruckutility.append(maxtruckutility1)



for i in range(len(Truck_info["Truck No"])):
    for j in range(len(Truck_info["Truck No"])):
        maxpath0 = max(Trucksutility[i][0][j])
        maxpath1 = max(Trucksutility[i][1][j])
        maxpath2 = max(Trucksutility[i][2][j])
        maxtruckutility[i][j] = max(maxpath0, maxpath1, maxpath2)


maxtruckutility_df = pd.DataFrame(maxtruckutility)

G_trucks = nx.Graph()

G_trucks.clear()
for i in range(len(Truck_info['Truck No'])):
    G_trucks.add_node(i)


for i in range(len(Truck_info['Truck No'])):
    for j in range(i+1, len(Truck_info['Truck No'])):
        G_trucks.add_edge(i, j, weight = max(maxtruckutility_df.iat[i, j], maxtruckutility_df.iat[j, i]))

truckslistofnodes = list(G_trucks.nodes())
truckslistofedges = list(G_trucks.edges())

#G_trucks[0][1]['weight']
#G_trucks[0][2]['weight']
#G_trucks[0][3]['weight']

from mip import Model, xsum, BINARY, CONTINUOUS

m = Model()

xset = [{j: m.add_var(var_type=BINARY) for j in list(G_trucks.adj[i]) if j>i} for i in truckslistofnodes]

pset = [m.add_var(name="pset({})".format(i), var_type=CONTINUOUS) for i in list(G_trucks.nodes())]

Bset = [{j: m.add_var(var_type=BINARY) for j in list(G_trucks.adj[i]) if j>i} for i in truckslistofnodes]


for i in truckslistofnodes:
    m.add_constr(xsum(xset[min(i, j)][max(i, j)] for j in G_trucks.adj[i]) <= 1)


for i in truckslistofnodes:
    for j in G_trucks.adj[i]:
        if j>i:
            m += pset[i] + pset[j] >= (G_trucks[i][j]['weight'])*(1- Bset[i][j])


m += xsum(
        xsum(xset[i][j]*G_trucks[i][j]['weight'] for j in xset[i]) for i in truckslistofnodes
        ) == xsum(pset[i] for i in truckslistofnodes)

for i in truckslistofnodes:
    for j in G_trucks.adj[i]:
        if j>i:
            m += Bset[i][j] <= 1-xset[i][j]

for i in truckslistofnodes:
    m.add_constr(pset[i] <= xsum(xset[min(i, j)][max(i, j)]*G_trucks[i][j]['weight'] for j in G_trucks.adj[i]))


m.objective = xsum(Bset[i][j] for i in truckslistofnodes for j in list(G_trucks.adj[i]) if j>i)


import timeit

start = timeit.default_timer()

m.optimize()

stop = timeit.default_timer()

print('Time: ', stop - start)



#Number of solutions found during the MIP search
m.num_solutions
m.objective_values

m.check_optimization_results()

#m.num_cols

#xset[1][0].x

NumofMatched = 0
for i in truckslistofnodes:
    for j in G_trucks.adj[i]:
        if j>i:
#            print(i, j, xset[i][j].x)
            if xset[i][j].x >= 0.99:
#                print(i, j)
                NumofMatched += 2
#                print(i, j)
print("Number of Matched Trucks is", NumofMatched)

#SumUtility = 0
#for i in truckslistofnodes:
#    for j in G_trucks.adj[i]:
#        if j>i:
#            if xset[i][j].x >= 0.99:
#                SumUtility += max(maxtruckutility_df.iat[i, j], maxtruckutility_df.iat[j, i])
#print("Sum of Utility of Matched Trucks is", SumUtility)
#xset[1][2].x
SumUtility2 = 0
payofflist = []
for i in truckslistofnodes:
#    print(i, pset[i].x)
    SumUtility2 += pset[i].x
    payofflist.append(pset[i].x)

            
print("The Sum of Utility of Matched Trucks is", SumUtility2)

#for i in truckslistofnodes:
#    print("P of ", i, "=", float(pset[i]))

SumBP = 0
for i in truckslistofnodes:
    for j in G_trucks.adj[i]:
        if j>i:
            SumBP += Bset[i][j].x
#            print(i, j)
#            if bset[i][j].x >= 0.001:
#                print("Blocking value between", i, "and", j, "is", float(bset[i][j])) 
print("Number of Blocking Pairs is", SumBP)

SumPT = 0
for i in truckslistofnodes:
    for k in G_trucks.adj[i]:
        if k>i:
            if xset[i][k].x >= 0.99:
                if maxtruckutility[i][k] >= maxtruckutility[k][i]:
                    maxpathsj = [max(Trucksutility[i][0][k]), max(Trucksutility[i][1][k]), max(Trucksutility[i][2][k])]
                    j = maxpathsj.index(max(maxpathsj))
                    maxpathsw = [Trucksutility[i][j][k][0], Trucksutility[i][j][k][1], Trucksutility[i][j][k][2]]
                    w = maxpathsw.index(max(maxpathsw))
                    SumPT += 2*platoonop[i][j][k][w]
                    
                if maxtruckutility[i][k] < maxtruckutility[k][i]:
                    maxpathsw = [max(Trucksutility[k][0][i]), max(Trucksutility[k][1][i]), max(Trucksutility[k][2][i])]
                    w = maxpathsw.index(max(maxpathsw))
                    maxpathsj = [Trucksutility[k][w][i][0], Trucksutility[k][w][i][1], Trucksutility[k][w][i][2]]
                    j = maxpathsj.index(max(maxpathsj))
                    SumPT += 2*platoonop[k][w][i][j]
print("Sum of Platooning time between trucks is", SumPT)


SumtransferValue = 0
transferlist = []
for i in truckslistofnodes:
    for j in G_trucks.adj[i]:
        if j>i:
#            print(i, j, xset[i][j].x)
            if xset[i][j].x >= 0.99:
#                print(i, j)
                SumtransferValue += abs(pset[i].x - G_trucks[i][j]['weight'])
#                print(i, j)
                transferlist.append(abs(pset[i].x - G_trucks[i][j]['weight']))
print("Sum of transferring value is", SumtransferValue)


payofflist2 = []

for i in truckslistofnodes:
    for j in G_trucks.adj[i]:
        if j>i:
#            print(i, j, xset[i][j].x)
            if xset[i][j].x >= 0.99:
                payofflist2.append(pset[i].x)
                payofflist2.append(pset[j].x)

meanpf2 = sum(payofflist2) / len(payofflist2)
res = sum((i - meanpf2) ** 2 for i in payofflist2) / len(payofflist2)

print("The variance of payoffs is : " + str(res))               
#len(transferlist)
#len(payofflist)
len(payofflist2)

dftv = pd.DataFrame(transferlist)
dftv.to_excel(r'C:\Users\pchoob2\OneDrive - University of Illinois Chicago\Thesis Articles\1- Truck platooning stable matching with transferable utilities\Numerical Example\Large network\Truck info\MBPTU_transfervalue-50-2025-05-11.xlsx', index=False)

dfpayoff = pd.DataFrame(payofflist2)
dfpayoff.to_excel(r'C:\Users\pchoob2\OneDrive - University of Illinois Chicago\Thesis Articles\1- Truck platooning stable matching with transferable utilities\Numerical Example\Large network\Truck info\MBPTU_payoff-50-2025-05-11.xlsx', index=False)