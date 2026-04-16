    # -*- coding: utf-8 -*-
"""
Created on Fri May 10 03:05:38 2024

@author: chetan kukreja
"""
import os
import numpy as np
import cv2
from datetime import datetime, timedelta, date
import base64
import json
import pymongo
from collections import OrderedDict
from utils import *
import stat
import torch
from pymongo import MongoClient
from sklearn.cluster import KMeans
import matplotlib.pyplot as plt
import numpy as np
import cv2
from collections import Counter
from skimage.color import rgb2lab, deltaE_cie76
import os
import math
from ultralytics import YOLO
model = YOLO(r'D:\\semesters\\semester-4\\DP\\code\\final_script\\my_final\\sir_show\\runs\\detect\\train4\\weights\\best.pt')
model.conf = 0.5

# Set the overlap threshold for NMS
model.overlap = 0.3

# Define the Node class
class Node:
    def __init__(self, label, x_center, y_center, node_type):
        self.label = label
        self.x_center = x_center
        self.y_center = y_center
        self.node_type = node_type  # 'number' or 'alphabet'

# Function to parse YOLO output into nodes
def parse_yolo_output(yolo_output):
    if yolo_output==[]:
        return False,"**********"
    nodes = []
    for item in yolo_output:
        label, x_min, y_min, x_max, y_max = item
        x_center = (x_min + x_max) / 2
        y_center = (y_min + y_max) / 2
        node_type = 'number' if label.isdigit() else 'alphabet'
        nodes.append(Node(label, x_center, y_center, node_type))
    return True,nodes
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
def image_to_base64(image):
    retval, buffer = cv2.imencode('.jpg', image)
    base64_image = base64.b64encode(buffer).decode('utf-8')
    return base64_image

def create_folder_for_next_day(output_folder, today=False):
    if today:
        target_date = date.today()
    else:
        target_date = date.today() + timedelta(days=1)

    folder_name = target_date.strftime("%Y-%m-%d")
    folder_path = os.path.join(output_folder, folder_name)

    if not os.path.exists(folder_path):
        os.makedirs(folder_path)
        print(f"Created folder: {folder_path}")
    else:
        print(f"Folder {folder_path} already exists.")

    return folder_path

class LRUSet:
    def __init__(self, max_size):
        self.max_size = max_size
        self.data = OrderedDict()

    def add(self, element, image1=None, image2=None, value=None, car_type=None, number_plate_cutout=None, number_plate_type=None, max_area_numb_plate=0, timestamp=None):
        if element in self.data:
            self.data.move_to_end(element)
        else:
            if len(self.data) >= self.max_size:
                self.data.popitem(last=False)
            self.data[element] = [timestamp, timestamp, image1, image2, value, car_type, number_plate_cutout, number_plate_type, max_area_numb_plate,timestamp]

    def __len__(self):
        return len(self.data)

    def __iter__(self):
        return iter(self.data)

    def __contains__(self, element):
        return element in self.data

    def get_creation_time(self, element):
        return self.data[element][1] if element in self.data else None

    def get_last_queried_time(self, element):
        return self.data[element][0] if element in self.data else None

    def get_auxiliary_data(self, element):
        return self.data[element][2:] if element in self.data else (None, None, None, None, None, None,0, None)

    def remove(self, element):
        if element in self.data:
            del self.data[element]
def get_vehicle_class_name(class_id, vehicle_classes=[1, 2, 3, 5]):
    """
    Maps the vehicle class ID to its corresponding class name.

    Args:
        class_id (int): The ID of the vehicle class.
        vehicle_classes (list): A list of vehicle class IDs to map. Default is [1, 2, 3, 5].

    Returns:
        str: The name of the vehicle class corresponding to the provided class ID.
             If the class ID is not found in the `vehicle_classes` list, it returns "Unknown".
    """
    vehicle_class_names = {
        1: "bicycle",
        2: "car",
        3: "motorcycle",
        5: "bus",
        # Add more class ID mappings if needed
    }

    if class_id in vehicle_classes:
        return vehicle_class_names.get(class_id, "Unknown")
    else:
        return "Unknown"
def map_number_to_plate_type(number):
    # Map the detected numbers to the corresponding number plate type
    if number == 0:
        return "Non Transport Vehicles"
    elif number == 1:
        return "Transport Vehicles"
    elif number == 2:
        return "Vehicles registered under Ministry of Defence"
    elif number == 3:
        return "Rental vehicles"
    elif number == 4:
        return "Electric Non Transport Vehicles"
    elif number == 5:
        return "Electric Transport Vehicles"
    elif number == 6:
        return "Consulate / Diplomat Vehicles"
    elif number == 7:
        return "Temporary Registration"
    elif number == 8:
        return "Trade Certificate"
    elif number == 9:
        return "The President of India / Governors of States"
    else:
        return None

def first_thing_doer(lru_set, imgdecode, folder_path, model_for_car, polygon_points, vehicle_classes):
    results = apply_yolov8_model(model_for_car, imgdecode, filter_classes=vehicle_classes, filter=True)

    for result in results:
        if result.boxes.id is not None and len(result.boxes.id) > 0:
            track_id = result.boxes.id[0].item()
            bbox = result.boxes.xyxy[0].int()
            class_name = result.boxes.cls[0].item()
            area_car = (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])
            center_x = (bbox[0] + bbox[2]) // 2
            center_y = (bbox[1] + bbox[3]) // 2

            if is_inside_polygon((center_x, center_y), polygon_points):
                if track_id not in lru_set:
                    create_track_id_folders(track_id, folder_path)

                aux_data = lru_set.get_auxiliary_data(track_id)

                # Maximize the area of the car
                if aux_data[2] is None or aux_data[2] < area_car:
                    car_type = vehicle_classes.index(class_name)
                    lru_set.add(track_id, imgdecode.copy(), imgdecode[bbox[1]:bbox[3], bbox[0]:bbox[2]].copy(), area_car, car_type, None, None, 0, datetime.now())

                else:
                    lru_set.add(track_id, aux_data[0], aux_data[1], aux_data[2], aux_data[3], aux_data[4], aux_data[5], aux_data[6], aux_data[7])

    terminated_track_data = {}
    for track_id in list(lru_set):
        last_queried_time = lru_set.get_last_queried_time(track_id)
        if last_queried_time and datetime.now() - last_queried_time > timedelta(seconds=10):
            aux_data = lru_set.get_auxiliary_data(track_id)
            terminated_track_data[track_id] = aux_data
            lru_set.remove(track_id)

    return terminated_track_data

client = pymongo.MongoClient("mongodb://localhost:27017/")
#MONGO_DB = "test"
MONGO_DB = "gote"
MONGO_COLLECTION = "numberplates"
#MONGO_COLLECTION = "numberplates"
db = client[MONGO_DB]
collection = db[MONGO_COLLECTION]

def second_thing_doer(terminated_track_data, folder_path, vehicle_classes, camera_id, number_plate_model):
    # Connect to MongoDB

    for track_id, aux_data in terminated_track_data.items():
        # Create a folder for the track_id
        track_folder = os.path.join(folder_path, f"track_id_{int(track_id)}")

        # Save the entire frame
        frame = aux_data[0]
        frame_path = os.path.join(track_folder, 'entire_frame.jpg')
        cv2.imwrite(frame_path, frame)

        # Save the car cutout
        car_cutout = aux_data[1]
        car_cutout_path = os.path.join(track_folder, 'car_cutout.jpg')
        cv2.imwrite(car_cutout_path, car_cutout)

        # Detect number plate on the car cutout
        results_numb = detect_number_plates(number_plate_model, car_cutout)
        if len(results_numb) > 0:
            for result in results_numb:
                class_number_plate = result.boxes.cls

                if result.boxes is not None and result.boxes.xyxy.size(0) > 0:
                    bbox = result.boxes.xyxy[0].int()
                    numb_plate_cutout = car_cutout[bbox[1]:bbox[3], bbox[0]:bbox[2]].copy()

                    # Save the number plate cutout
                    numb_plate_cutout_path = os.path.join(track_folder, 'numb_plate_cutout.jpg')
                    cv2.imwrite(numb_plate_cutout_path, numb_plate_cutout)

                    numb_plate_cutout_base64 = "data:image/jpeg;base64," + image_to_base64(numb_plate_cutout)
                    result_char=model(numb_plate_cutout)
                    # Parse YOLO output and organize number plate
                    yolo_output = []
                    print(result_char)
                    for result in result_char:
                        if result.boxes is not None and result.boxes.xyxy.size(0) > 0:
                            temp=True
                            x1, y1, x2, y2 = result.boxes.xyxy[0].int()
                            conf = result.boxes.conf[0]
                            cls = result.boxes.cls[0]
                            label = model.names[int(cls)]

                            # Filter out detections below the confidence threshold
                            if conf < model.conf:
                                continue

                            yolo_output.append([label, x1, y1, x2, y2])
                        else:
                            temp=False
                    
                    to_do_next,nodes = parse_yolo_output(yolo_output)
                    if(to_do_next):
                        edges = create_edges(nodes)
                        license_plate_text = organize_number_plate(nodes, edges)
                    else:
                        license_plate_text=nodes
                else:
                    class_number_plate = None
                    numb_plate_cutout_base64 = None
                    license_plate_text =None

        if class_number_plate is not None:
            class_number_plate = list(class_number_plate)[0]

        json_data = {
            "track_id": track_id,
            "camera_id": camera_id,
            "full_frame": "data:image/jpeg;base64," + image_to_base64(frame),
            "car_image": {
                "created_at": aux_data[7].isoformat(),
                "color": get_car_color(car_cutout),
                "base64": "data:image/jpeg;base64," + image_to_base64(car_cutout),
                "car_type": get_vehicle_class_name(aux_data[3])  # Add the car type
            },
            "number_plate_image": {
                "base64": numb_plate_cutout_base64,
                "color": map_number_to_plate_type(class_number_plate),  # Use the mapped number plate type
                "license_plate_text": license_plate_text  # Use the organized license plate text
            },
            "verified": False
        }

        # Save JSON data to a file
        json_path = os.path.join(track_folder, 'data.json')
        with open(json_path, 'w') as f:
            json.dump(json_data, f, indent=4)

        # Insert JSON data into MongoDB
        collection.insert_one(json_data)
def vectorize_image(image):
    return image.flatten().tolist()

def RGB2HEX(color):
    return "#{:02x}{:02x}{:02x}".format(int(color[0]), int(color[1]), int(color[2]))

def get_image(image_path):
    image = cv2.imread(image_path)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    return image

def get_car_color(car_image):
    color_ranges = {
        "red": ([0, 100, 100], [10, 255, 255]),
        "orange": ([11, 100, 100], [19, 255, 255]),
        "yellow": ([20, 100, 100], [30, 255, 255]),
        "green": ([31, 100, 100], [90, 255, 255]),
        "blue": ([91, 100, 100], [120, 255, 255]),
        "purple": ([121, 100, 100], [150, 255, 255]),
        "pink": ([151, 100, 100], [179, 255, 255]),
        "white": ([0, 0, 200], [180, 30, 255]),
        "black": ([0, 0, 0], [180, 255, 50]),
        "gray": ([0, 0, 50], [180, 30, 200]),
        "silver": ([0, 0, 180], [180, 30, 230]),
        "brown": ([10, 100, 20], [20, 255, 200]),
        "maroon": ([0, 100, 20], [10, 255, 200]),
        "beige": ([20, 20, 180], [40, 255, 255]),
        "champagne": ([10, 50, 200], [30, 255, 255])
    }

    # Read the image
    img = car_image

    # Resizing the image
    image = cv2.resize(img, (700, 600))

    # Convert Image to HSV
    hsv = cv2.cvtColor(image, cv2.COLOR_BGR2HSV)

    # Calculate the histogram of hue values
    hue_histogram = cv2.calcHist([hsv], [0], None, [180], [0, 180])

    # Find the peak in the histogram (dominant hue)
    peak_index = np.argmax(hue_histogram)

    # Check if the dominant hue matches any color range
    matched_color = None
    for color_name, (lower, upper) in color_ranges.items():
        if lower[0] <= peak_index <= upper[0]:
            matched_color = color_name
            break

    # If no exact match is found, find the nearest color
    if matched_color is None:
        # Calculate the Euclidean distance between the dominant hue and the color ranges
        dominant_hue = np.uint8([[peak_index, 255, 255]])
        closest_color = None
        min_distance = float('inf')
        for color_name, (lower, upper) in color_ranges.items():
            hsv_color_range = np.uint8([[np.mean([lower[0], upper[0]]), 255, 255]])
            distance = np.linalg.norm(dominant_hue - hsv_color_range)
            if distance < min_distance:
                min_distance = distance
                closest_color = color_name
        return closest_color
    else:
        return matched_color 
def get_image_timestamp(image_path):
        """
        Extract the datetime information from the image filename.
        Args:
            image_path (str): Path to the image file.
        Returns:
            datetime.datetime: Datetime object representing the time when the image was captured.
        """
        # Extract the filename from the image path
        filename = os.path.basename(image_path)
        
        # Split the filename by '_' to get the different parts
        parts = filename.split('_')
        
        # The datetime part should be the last part before the extension
        datetime_str = parts[-2]+'_'+parts[-1].split('.')[0]
        print(datetime_str)
        # Convert the datetime string to a datetime object
        return datetime.strptime(datetime_str, '%Y%m%d_%H%M%S')

def save_to_json(data,filename):
    with open(filename, "w") as json_file:
        json.dump(data, json_file)

def push_to_mongodb(data, collection):
    collection.insert_one(data)

def create_track_id_folders(track_id, folder_path):
    track_id_folder = os.path.join(folder_path, f"track_id_{int(track_id)}")
    ##car_images_folder = os.path.join(track_id_folder, "vehicle_image")
    ##number_plate_images_folder = os.path.join(track_id_folder, "number_plate_images")
    os.makedirs(track_id_folder, exist_ok=True)
    print(track_id_folder)
    os.chmod(track_id_folder,0o755)  # Grant full permissions
    ##os.makedirs(car_images_folder, exist_ok=True)
    ##os.makedirs(number_plate_images_folder, exist_ok=True)
    print(f"Created folders for track ID {track_id}: {track_id_folder}")

def apply_yolov8_model(model,imgdecode,filter_classes=None,filter=False):
    results = model.track(imgdecode, persist=True,tracker="bytetrack.yaml")[0]
    if filter==True:
        filtered_results = []
        for result in results:
            if result.boxes.cls in filter_classes:
                filtered_results.append(result)
        return filtered_results
    return results
def detect_number_plates(number_plate_model, img, conf_thres=0.01):
    results = number_plate_model(img, conf=conf_thres)
    return results