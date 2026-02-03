import heapq
import sys
from random import randrange


class Node(object):

    def __init__(self, color, name, value, connections = {}):
        self.color = color
        self.name = name
        self.value = value
        self.connections = list()

    def setConnections(self, connection_names, node_map):
        for cname in connection_names:
            if cname in node_map:
                connected_node = node_map[cname]
                self.connections.append(connected_node)
        return f"{self.name} connected to {[n.name for n in self.connections]}"

    def __str__(self):
        return "[{}]: color: {} value: {}".format(self.name, self.color, self.value)

def dfsCustom(nodes, currentNode, depth = 0):
    print(" "*depth + "[" + str(depth) + "] " + currentNode.name)
    if (currentNode.connections != {}):
        depth += 1
        for node in currentNode.connections:
            dfsCustom(nodes, node, depth)

def isCyclicUtil(adj, u, visited, recStack):
    if recStack[u]:
        return True
    if visited[u]:
        return False

    visited[u] = True
    recStack[u] = True

    for v in adj[u]:
        if isCyclicUtil(adj, v, visited, recStack):
            return True

    recStack[u] = False
    return False


def isCyclic(adj):
    V = len(adj)
    visited = [False] * V
    recStack = [False] * V

    for i in range(V):
        if not visited[i] and isCyclicUtil(adj, i, visited, recStack):
            return True
    return False

traverseNodeTrace = []
def traverse(node1, node2, curr, visited, nodeDict, sum, depth):
    print("[" + str(depth) + "] " + str(curr))

    depth+=1

    if(visited[nodeDict[curr.name]] == True or curr == node2):
        return
    visited[nodeDict[curr.name]] = True

    for connections in curr.connections:

        if(connections == node2):
            sum += curr.value
            print("FOUND")
            traverseNodeTrace.append([curr, connections, depth])
            return "FOUND"
        else:
            traverseNodeTrace.append([curr, connections, depth])
            sum += curr.value
            if(traverse(node1, node2, connections, visited, nodeDict, sum, depth)):
                break

import heapq
import sys

def dijkstra_shortest_path(adj, start, target, nodeDict, nodes):

    V = len(adj)
    start_idx = nodeDict[start.name]
    target_idx = nodeDict[target.name]

    index_to_name = {idx: name for name, idx in nodeDict.items()}

    dist = [sys.maxsize] * V
    prev = [None] * V

    dist[start_idx] = 0
    pq = [(0, start_idx)]

    while pq:
        d_u, u = heapq.heappop(pq)
        # print(u)
        for v in adj[u]:

            if not (0 <= v < V):
                continue

            v_name = list(nodeDict.keys())[v]
            v_node = nodes[v_name]
            weight = v_node.value

            if dist[v] > dist[u] + weight:
                dist[v] = dist[u] + weight
                prev[v] = u
                heapq.heappush(pq, (dist[v], v))


    path_indices = []
    cur = target_idx

    while cur is not None:
        path_indices.append(cur)
        cur = prev[cur]

    path_indices.reverse()
    path_nodes = [nodes[index_to_name[i]] for i in path_indices]

    return dist[target_idx], path_nodes


import networkx as nx
import matplotlib.pyplot as plt
import random

def hello_world() -> str:
    colors = {
        "red": (1, 0, 0),
        "green": (0, 1, 0),
        "yellow": (1, 1, 0),
        "orange": (1, 0.5, 0),
    }

    numNodes = 50
    weightRangeRandom = 100

    nodes = {f"node{i}": Node([list(colors.keys())[randrange(0,len(colors))]], f"node{i}", randrange(0,weightRangeRandom + 1)) for i in range(0, numNodes)}
    # configurable params
    startingNode = nodes["node49"]
    endingNode = nodes["node10"]

    max_children = 1  # max num of fwrd children
    loop_chance = 0.1  # prob of loop
    seed = 50
    hasBackConnections = True
    random.seed(seed)

    node_names = list(nodes.keys())

    # create connections
    for i, name in enumerate(node_names):
        #forward children
        num_children = random.randint(1, max_children)
        possible_forward = [n for n in node_names if n != name and n > name]
        if possible_forward:
            children = random.sample(possible_forward, min(num_children, len(possible_forward)))
            for child in children:
                nodes[name].setConnections({child}, nodes)
                # back connections
                if(hasBackConnections):
                    nodes[child].setConnections({name}, nodes)
        #back loops for cycles
        possible_back = [n for n in node_names if n != name and n < name]
        for prev_node in possible_back:
            if random.random() < loop_chance:
                nodes[name].setConnections({prev_node}, nodes)

    adj = []
    nodeDict = {}
    counter = 0
    for node in nodes:
        nodeDict[node] = counter
        counter += 1

    for node in nodes:
        connectionsList = []
        for connection in nodes[node].connections:
            connectionsList.append(nodeDict[connection.name])
        adj.append(connectionsList)

    # print(adj)

    print("-----------------------------------------------------------------------------------------")

    for name, node in nodes.items():
        print(
            f"{name} value: {node.value} color:{node.color} -> {[[n.name, n.value, n.color] for n in node.connections]}")

    print("-----------------------------------------------------------------------------------------")


    # print(adj)
    # finalTrace = traverse(startingNode, endingNode, startingNode, visited, nodeDict, 0, 0)
    # dist = dijkstra(adj, nodes, startingNode, nodeDict)
    dist, path = dijkstra_shortest_path(adj, startingNode, endingNode, nodeDict, nodes)
    # print(path)

    dijkstaListPath = []
    current = None
    prev = None
    for node in path:
        prev = node.name
        dijkstaListPath.append((current, prev))
        current = node.name

    G = nx.DiGraph()

    counter = 0
    for node in nodes:
        for edge in nodes[node].connections:
            G.add_edge(nodeDict[node], nodeDict[edge.name], weight=edge.value, color=nodes[node].color[0])
        counter += 1

    elarge = []
    esmall = [(u, v) for (u, v, d) in G.edges(data=True)]

    for curr, next in dijkstaListPath[1:]:
        elarge.append((nodeDict[nodes[curr].name], nodeDict[nodes[next].name]))

    max_weight = weightRangeRandom
    epsilon = 0.01

    for u, v, data in G.edges(data=True):
        w = data.get('weight', 1)
        data['spring_weight'] = (max_weight - w) + epsilon


    pos = nx.spring_layout(G, weight='spring_weight', seed=7)

    node_colors = []
    for n in G.nodes():
        node_colors.append(colors[nodes[list(nodeDict.keys())[n]].color[0]])

    nx.draw_networkx_nodes(G, pos, node_size=300, node_color=node_colors)

    nx.draw_networkx_edges(G, pos, edgelist=elarge, width=3)

    nx.draw_networkx_edges(
        G, pos, edgelist=esmall, width=1, alpha=0.5, edge_color="grey", style="dashed"
    )

    nx.draw_networkx_labels(G, pos, font_size=5, font_family="sans-serif")
    edge_labels = nx.get_edge_attributes(G, "weight")
    nx.draw_networkx_edge_labels(G, pos, edge_labels, font_size=5, font_family="sans-serif")

    ax = plt.gca()
    ax.margins(0.08)
    plt.axis("off")
    plt.tight_layout()
    plt.show()



    # print(isCyclic(adj))

    # for node in nodes:
    #     print(nodes[node], {(connection.name,connection.color, connection.value) for connection in nodes[node].connections})
        # dfsCustom(nodes, nodes["node1"])

if __name__ == "__main__":
    hello_world()