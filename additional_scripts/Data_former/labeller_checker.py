# -*- coding: utf-8 -*-
"""
Created on Wed Apr 24 03:01:04 2024

@author: chetan kukreja
"""

import os
import cv2
import numpy as np

# Define the input and output folders
input_folder = r"D:/semesters/semester-4/DP/classifier/numberplate letter classification/plate_detection/final_data"
output_folder = r"D:\semesters\semester-4\DP\classifier\numberplate letter classification\dataset\things_that_i_tried\fun_dataset"

# Create the output folder if it doesn't exist
if not os.path.exists(output_folder):
    os.makedirs(output_folder)

# Loop through all files in the input folder
for filename in os.listdir(input_folder):
    # Check if the file is an image
    if filename.endswith(".jpg") or filename.endswith(".png"):
        # Read the image
        image_path = os.path.join(input_folder, filename)
        image = cv2.imread(image_path)

        # Read the corresponding YOLO label file
        label_path = os.path.join(input_folder, os.path.splitext(filename)[0] + ".txt")
        if os.path.exists(label_path):
            with open(label_path, "r") as f:
                labels = f.readlines()

            # Loop through each label and plot the bounding box
            for label in labels:
                data = label.split()
                class_id = data[0]
                x_center = float(data[1])
                y_center = float(data[2])
                width = float(data[3])
                height = float(data[4])

                # Calculate the bounding box coordinates
                x_min = int((x_center - width / 2) * image.shape[1])
                y_min = int((y_center - height / 2) * image.shape[0])
                x_max = int((x_center + width / 2) * image.shape[1])
                y_max = int((y_center + height / 2) * image.shape[0])

                # Draw the bounding box on the image
                cv2.rectangle(image, (x_min, y_min), (x_max, y_max), (0, 255, 0), 2)

        # Save the image with bounding boxes to the output folder
        output_path = os.path.join(output_folder, filename)
        cv2.imwrite(output_path, image)

print("Images with bounding boxes have been saved to", output_folder)