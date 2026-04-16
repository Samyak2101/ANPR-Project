import cv2
import numpy as np
import socket
import struct
from ultralytics import YOLO
from utils2 import *
from utils import get_polygon_points, is_inside_polygon
import threading


def draw_bounding_boxes(frame, results, vehicle_classes):
    for result in results:
        if result.boxes.id is not None and len(result.boxes.id) > 0:
            track_id = result.boxes.id[0].item()
            bbox = result.boxes.xyxy[0].int()
            class_name = result.boxes.cls[0].item()
            if class_name in vehicle_classes:
                class_name = get_vehicle_class_name(class_name, vehicle_classes)
                x1, y1, x2, y2 = bbox.tolist()
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
                cv2.putText(frame, f"{class_name} {track_id}", (x1, y1 - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (36, 255, 12), 2)


# Create a TCP socket
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect(('192.168.168.1', 8001))  # Replace with the server IP and port

# Load the YOLOv8 model
model_for_car = YOLO('yolov8x.pt')
model_for_car.to("cuda")

# Set up other necessary variables and objects
output_folder = r"D:\semesters\semester-4\DP\code\final_script\my_final\sir_show\data"
vehicle_classes = [1, 2, 3, 5]
vehicle_classes_2=[0,1, 2, 3, 5]
folder_path = create_folder_for_next_day(output_folder, today=True)
lru_set = LRUSet(max_size=50)
number_plate_model = YOLO(r"D:\semesters\semester-4\DP\code\final_script\my_final\sir_show\runs\detect\train9\weights\best.pt")
number_plate_model.to('cuda')

def run_second_thing_doer(terminated_track_data, folder_path, vehicle_classes, camera_id, number_plate_model):
    second_thing_doer(terminated_track_data, folder_path, vehicle_classes, camera_id, number_plate_model)

threads = []

try:
    # Receive the first frame to get the polygon points
    frame_length_data = b''
    while len(frame_length_data) < 4:
        frame_length_data += client_socket.recv(4 - len(frame_length_data))
    frame_length = struct.unpack('I', frame_length_data)[0]

    frame_data = b''
    while len(frame_data) < frame_length:
        packet = client_socket.recv(frame_length - len(frame_data))
        if not packet:
            break
        frame_data += packet

    first_frame = np.frombuffer(frame_data, dtype=np.uint8)
    first_frame = cv2.imdecode(first_frame, cv2.IMREAD_COLOR)

    # Get the polygon points from the first frame
    polygon_points = get_polygon_points(first_frame)

    while True:
        frame_length_data = b''
        while len(frame_length_data) < 4:
            frame_length_data += client_socket.recv(4 - len(frame_length_data))
        frame_length = struct.unpack('I', frame_length_data)[0]

        # Receive the frame data
        frame_data = b''
        while len(frame_data) < frame_length:
            packet = client_socket.recv(frame_length - len(frame_data))
            if not packet:
                break
            frame_data += packet

        # Convert the frame data to a NumPy array
        frame = np.frombuffer(frame_data, dtype=np.uint8)

        # Decode the frame
        frame = cv2.imdecode(frame, cv2.IMREAD_COLOR)

        terminated_track_data = first_thing_doer(lru_set, frame, folder_path, model_for_car, polygon_points, vehicle_classes)

        if terminated_track_data:
            thread = threading.Thread(target=run_second_thing_doer, args=(terminated_track_data, folder_path, vehicle_classes, '1', number_plate_model))
            thread.start()
            threads.append(thread)

        # Display the frame with polygon points
        for point in polygon_points:
            cv2.circle(frame, point, 5, (0, 255, 0), -1)
        cv2.polylines(frame, [np.array(polygon_points)], isClosed=True, color=(0, 255, 0), thickness=2)

        # Display the current frame
        cv2.imshow('Live Feed', frame)

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    terminated_track_data = {}
    for track_id in list(lru_set):
        aux_data = lru_set.get_auxiliary_data(track_id)
        terminated_track_data.update({track_id: aux_data})

    if terminated_track_data:
        thread = threading.Thread(target=run_second_thing_doer, args=(terminated_track_data, folder_path, vehicle_classes, '1', number_plate_model))
        thread.start()
        threads.append(thread)

    for thread in threads:
        thread.join()

finally:
    client_socket.close()
    cv2.destroyAllWindows()