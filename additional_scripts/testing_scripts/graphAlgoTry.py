import math

# YOLO output as given
yolo_output = [
    ["K", 10, 20, 50, 80],  # K (State ID)
    #["A", 60, 20, 100, 80],  # A (State ID)
    #["2", 110, 20, 150, 80],  # 5 (Zone number)
    #["1", 160, 20, 200, 80],  # 1 (Zone number)
#    ["M", 210, 20, 250, 80],  # M (Alphabet)
    ["G", 260, 20, 300, 80],  # G (Alphabet)
    ["4", 310, 40, 350, 100],  # 4 (Number)
 #   ["5", 360, 40, 400, 100],  # 5 (Number)
    ["5", 410, 40, 450, 100],  # 5 (Number)
    ["4", 460, 40, 500, 100]   # 4 (Number)
]

# Define the Node class
class Node:
    def __init__(self, label, x_center, y_center, node_type):
        self.label = label
        self.x_center = x_center
        self.y_center = y_center
        self.node_type = node_type  # 'number' or 'alphabet'

# Function to parse YOLO output into nodes
def parse_yolo_output(yolo_output):
    nodes = []
    for item in yolo_output:
        label, x_min, y_min, x_max, y_max = item
        x_center = (x_min + x_max) / 2
        y_center = (y_min + y_max) / 2
        node_type = 'number' if label.isdigit() else 'alphabet'
        nodes.append(Node(label, x_center, y_center, node_type))
    return nodes

# Create nodes from YOLO output
nodes = parse_yolo_output(yolo_output)

# Function to calculate Euclidean distance between nodes
def euclidean_distance(node1, node2):
    return math.sqrt((node1.x_center - node2.x_center) ** 2 + (node1.y_center - node2.y_center) ** 2)

# Function to create edges between nodes (if needed)
def create_edges(nodes):
    edges = []
    for i in range(len(nodes)):
        for j in range(i + 1, len(nodes)):
            if nodes[i].node_type == nodes[j].node_type:
                distance = euclidean_distance(nodes[i], nodes[j])
                edges.append((nodes[i], nodes[j], distance))
    return edges

# Create edges (if needed)
edges = create_edges(nodes)

# Function to organize number plate from nodes
def organize_number_plate(nodes, edges):
    state_ids = set(["AN", "AP", "AR", "AS", "BR", "CH", "DN", "DD", "DL", "GA", "GJ", "HR", "HP", "JK", "KA", "KL", "LD", "MP", "MH", "MN", "ML", "MZ", "NL", "OR", "PY", "PN", "RJ", "SK", "TN", "TR", "UP", "WB"])

    state_id = ""
    zone_number = ""
    alphabets = ""
    numbers = ""

    # Sort nodes by y_center first, then by x_center
    sorted_nodes = sorted(nodes, key=lambda node: (node.y_center, node.x_center))

    i = 0

    for node in sorted_nodes:
        print(node.label)

    for node in sorted_nodes:
        if i == 0:
            if node.node_type == 'alphabet':
                if len(state_id) < 2:
                    state_id += node.label
                else:
                    i += 1
            else:
                if len(state_id) == 2:
                    i += 1
                else:
                    state_id += '*'*(2 - len(state_id))
                    i += 1

        if i == 1:
            if node.node_type == 'number':
                if len(zone_number) < 2:
                    zone_number += node.label
                else:
                    i += 1
            else:
                if len(zone_number) == 2:
                    i += 1
                else:
                    zone_number += '*'*(2 - len(zone_number))
                    i += 1

        if i == 2:
            if node.node_type == 'alphabet':
                alphabets += node.label
            else:
                if len(alphabets) == 2:
                    i += 1
                else:
                    alphabets += '*'*(2 - len(alphabets))
                    i += 1

        if i == 3:
            if node.node_type == 'number':
                numbers += node.label
            else:
                if len(numbers) == 4:
                    i += 1
                else:
                    numbers += '*'*(4 - len(numbers))
                    i += 1

    # Ensure state_id is valid

    return f"{state_id}|{zone_number}|{alphabets}|{numbers}"

# Get final number plate
final_number_plate = organize_number_plate(nodes, edges)
print("Final Number Plate:", final_number_plate)
# Get final number plate
