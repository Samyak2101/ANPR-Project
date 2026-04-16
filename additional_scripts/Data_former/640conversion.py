import os
import cv2
import numpy as np
from random import randint, uniform
import time
import imgaug as ia
import imgaug.augmenters as iaa
from imgaug.augmentables.bbs import BoundingBox, BoundingBoxesOnImage
import matplotlib.pyplot as plt

def preprocess_dataset(data_dir, output_dir):
    # Create the output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # List all image files in the directory
    image_files = []
    for f in os.listdir(data_dir):
        base, ext = os.path.splitext(f)
        if ext.lower() in ['.jpg', '.png', '.bmp']:
            image_files.append(f)
        elif not ext:
            image_files.append(f + '.jpg')  # Assume files without extension are JPG
    count=0
    for t,image_file in enumerate(image_files):
        print(t)
        time.sleep(0.05)
        # Load the image
        image_path = os.path.join(data_dir, image_file)
        image = cv2.imread(image_path)

        # Check if a corresponding label file exists
        label_file = os.path.splitext(image_file)[0] + '.txt'
        label_path = os.path.join(data_dir, label_file)
        has_label = os.path.isfile(label_path)

        if has_label:
            # Get the image dimensions
            height, width, _ = image.shape

            if height < 640 and width < 640:
                # Pad the image to 640x640
                pad_height = 640 - height
                pad_width = 640 - width
                top_pad = int(uniform(0, pad_height))
                bottom_pad = pad_height - top_pad
                left_pad = int(uniform(0, pad_width))
                right_pad = pad_width - left_pad
                padded_image = np.pad(image, ((top_pad, bottom_pad), (left_pad, right_pad), (0, 0)), mode='constant')

                # Update the labels with the padding offsets
                with open(label_path, 'r') as label_file:
                    lines = label_file.readlines()
                updated_lines = []
                x1=[]
                x2=[]
                y1=[]
                labels=[]
                y2=[]
                for line in lines:
                    label_parts = line.strip().split()
                    labels.append(label_parts[0])
                    x_center = float(label_parts[1]) * width
                    y_center = float(label_parts[2]) * height
                    bbox_width = float(label_parts[3]) * width
                    bbox_height = float(label_parts[4]) * height
                    updated_x_center = (x_center + left_pad) / 640
                    updated_y_center = (y_center + top_pad) / 640
                    updated_bbox_width = bbox_width / 640
                    updated_bbox_height = bbox_height / 640
                    x1.append(updated_x_center*640-updated_bbox_width*320)
                    x2.append(updated_x_center*640+updated_bbox_width*320)
                    y1.append(updated_y_center*640-updated_bbox_height*320)
                    y2.append(updated_y_center*640+updated_bbox_height*320)
                
                bbs = BoundingBoxesOnImage([BoundingBox(x1=x1_val, x2=x2_val, y1=y1_val, y2=y2_val,label=label) for x1_val, x2_val, y1_val, y2_val,label in zip(x1, x2, y1, y2,labels)], shape=padded_image.shape)
                bbs=bbs.remove_out_of_image().clip_out_of_image()
                for i in range(len(bbs)):
                    x1=bbs[i].x1
                    x2=bbs[i].x2
                    y1=bbs[i].y1
                    y2=bbs[i].y2
                    label=bbs[i].label
                    updated_line = f"{label} {((x1+x2)/2)/640:.9f} {((y1+y2)/2)/640:.9f} {np.abs((x1-x2)/640):.9f} {np.abs((y1-y2)/640):.9f}"
                    updated_lines.append(updated_line)
                txt_filename = os.path.splitext(image_file)[0] + ".txt"
                txt_filepath = os.path.join(output_dir, txt_filename)
                with open(txt_filepath, 'w') as label_file:
                    label_file.write('\n'.join(updated_lines))

                # Save the padded image
                padded_image_path = os.path.join(output_dir, image_file)
                cv2.imwrite(padded_image_path, padded_image)

            elif height >= 640 and width >= 640:
                compressed_height = int(height * (2 / 3))
                compressed_width = int(width * (2 / 3))
                if compressed_height >= 640 and compressed_width >= 640:
                    image = cv2.resize(image, (compressed_width, compressed_height), interpolation=cv2.INTER_AREA)
                height, width, _ = image.shape
                # Randomly crop the image multiple times based on the size
                num_crops = max(1, (max(height, width) // 640) - 1)
                for crop_idx in range(num_crops):
                    x1=[]
                    x2=[]
                    y1=[]
                    y2=[]
                    crop_x = randint(0, width - 640)
                    crop_y = randint(0, height - 640)
                    cropped_image = image[crop_y:crop_y+640, crop_x:crop_x+640]
                    labels=[]
                    # Update the labels with the cropping offsets
                    with open(label_path, 'r') as label_file:
                        lines = label_file.readlines()
                    updated_lines = []
                    for line in lines:
                        label_parts = line.strip().split()
                        labels.append(label_parts[0])
                        x_center = float(label_parts[1]) * width
                        y_center = float(label_parts[2]) * height
                        bbox_width = float(label_parts[3]) * width
                        bbox_height = float(label_parts[4]) * height
                        updated_x_center = (x_center - crop_x) / 640
                        updated_y_center = (y_center - crop_y) / 640
                        updated_bbox_width = bbox_width / 640
                        updated_bbox_height = bbox_height / 640
                        x1.append(updated_x_center*640-updated_bbox_width*320)
                        x2.append(updated_x_center*640+updated_bbox_width*320)
                        y1.append(updated_y_center*640-updated_bbox_height*320)
                        y2.append(updated_y_center*640+updated_bbox_height*320)
                    bbs = BoundingBoxesOnImage([BoundingBox(x1=x1_val, x2=x2_val, y1=y1_val, y2=y2_val,label=label) for x1_val, x2_val, y1_val, y2_val,label in zip(x1, x2, y1, y2,labels)], shape=cropped_image.shape)
                    bbs=bbs.remove_out_of_image().clip_out_of_image()
                    for i in range(len(bbs)):
                        x1=bbs[i].x1
                        x2=bbs[i].x2
                        y1=bbs[i].y1
                        y2=bbs[i].y2
                        label=bbs[i].label
                        updated_line = f"{label} {((x1+x2)/2)/640:.9f} {((y1+y2)/2)/640:.9f} {np.abs((x1-x2)/640):.9f} {np.abs((y1-y2)/640):.9f}"
                        updated_lines.append(updated_line)
                    txt_filename = f"crop_{crop_idx}_{os.path.splitext(image_file)[0]}.txt"
                    txt_filepath = os.path.join(output_dir, txt_filename)
                    with open(txt_filepath, 'w') as label_file:
                        label_file.write('\n'.join(updated_lines))

                    # Save the cropped image
                    cropped_image_path = os.path.join(output_dir, f"crop_{crop_idx}_{image_file}")
                    cv2.imwrite(cropped_image_path, cropped_image)

            else:
                # One dimension is greater than 640, and the other is less than 640
                if height < 640:
                    pad_height = 640 - height
                    pad_width = 0
                    left_pad = 0
                    right_pad = 0
                    top_pad = int(uniform(0, pad_height))
                    bottom_pad = pad_height - top_pad
                    padded_image = np.pad(image, ((top_pad, bottom_pad), (0, pad_width), (0, 0)), mode='constant')
                else:
                    top_pad=0
                    bottom_pad=0
                    pad_width = 640 - width
                    left_pad = int(uniform(0, pad_width))
                    right_pad = pad_width - left_pad
                    padded_image = np.pad(image, ((0, pad_height), (left_pad, right_pad), (0, 0)), mode='constant')

                # Update the labels with the padding offsets
                with open(label_path, 'r') as label_file:
                    lines = label_file.readlines()
                x1=[]
                x2=[]
                y1=[]
                y2=[]
                updated_lines = []
                a=[]
                b=[]
                labels=[]
                for line in lines:
                    label_parts = line.strip().split()
                    labels.append(label_parts[0])
                    x_center = float(label_parts[1]) * width
                    y_center = float(label_parts[2]) * height
                    bbox_width = float(label_parts[3]) * width
                    bbox_height = float(label_parts[4]) * height
                    updated_x_center = (x_center + left_pad) / (width + pad_width)
                    updated_y_center = (y_center + top_pad) / (height + pad_height)
                    updated_bbox_width = bbox_width / (width + pad_width)
                    updated_bbox_height = bbox_height / (height + pad_height)
                    a.append(width + pad_width)
                    b.append(height + pad_height)
                    x1.append(updated_x_center*(width + pad_width)-(updated_bbox_width*(width + pad_width)/2))
                    x2.append(updated_x_center*(width + pad_width)+(updated_bbox_width*(width + pad_width)/2))
                    y1.append(updated_y_center*(height + pad_height)-(updated_bbox_height*(height + pad_height)/2))
                    y2.append(updated_y_center*(height + pad_height)+(updated_bbox_height*(height + pad_height)/2))
                bbs = BoundingBoxesOnImage([BoundingBox(x1=x1_val, x2=x2_val, y1=y1_val, y2=y2_val,label=label) for x1_val, x2_val, y1_val, y2_val,label in zip(x1, x2, y1, y2,labels)], shape=padded_image.shape)
                bbs=bbs.remove_out_of_image().clip_out_of_image()
                for i in range(len(bbs)):
                    x1=bbs[i].x1
                    x2=bbs[i].x2
                    y1=bbs[i].y1
                    y2=bbs[i].y2
                    label=bbs[i].label
                    updated_line = f"{label} {((x1+x2)/2)/a[i]:.9f} {((y1+y2)/2)/b[i]:.9f} {np.abs((x1-x2)/a[i]):.9f} {np.abs((y1-y2)/b[i]):.9f}"
                    updated_lines.append(updated_line)
                # Update the labels with the cropping offsets
                with open(os.path.join(output_dir, os.path.basename(label_file.name)), 'w') as label_file:
                    label_file.write('\n'.join(updated_lines))

                # Save the padded image

                # Randomly crop the padded image to 640x640
                crop_x = randint(0, width + pad_width - 640)
                crop_y = randint(0, height+pad_height - 640)
                cropped_image = padded_image[crop_y:crop_y+640, crop_x:crop_x+640]

                # Update the labels with the cropping offsets
                with open(os.path.join(output_dir, os.path.basename(label_file.name)), 'r') as label_file:
                    lines = label_file.readlines()
                x1=[]
                x2=[]
                y1=[]
                y2=[]
                labels=[]
                updated_lines = []
                for line in lines:
                    label_parts = line.strip().split()
                    labels.append(label_parts[0])
                    x_center = float(label_parts[1]) * (width + pad_width)
                    y_center = float(label_parts[2]) * (height+pad_height)
                    bbox_width = float(label_parts[3]) * (width + pad_width)
                    bbox_height = float(label_parts[4]) * (height+pad_height)
                    updated_x_center = (x_center - crop_x) / 640
                    updated_y_center = (y_center - crop_y) / 640
                    updated_bbox_width = bbox_width / 640
                    updated_bbox_height = bbox_height / 640
                    x1.append(updated_x_center*640-updated_bbox_width*320)
                    x2.append(updated_x_center*640+updated_bbox_width*320)
                    y1.append(updated_y_center*640-updated_bbox_height*320)
                    y2.append(updated_y_center*640+updated_bbox_height*320)
                bbs = BoundingBoxesOnImage([BoundingBox(x1=x1_val, x2=x2_val, y1=y1_val, y2=y2_val,label=label) for x1_val, x2_val, y1_val, y2_val,label in zip(x1, x2, y1, y2 ,labels)], shape=cropped_image.shape)
                bbs=bbs.remove_out_of_image().clip_out_of_image()
                os.remove(os.path.join(output_dir, os.path.basename(label_file.name)))
                for i in range(len(bbs)):
                    x1=bbs[i].x1
                    x2=bbs[i].x2
                    y1=bbs[i].y1
                    y2=bbs[i].y2
                    label=bbs[i].label
                    updated_line = f"{label} {((x1+x2)/2)/640:.9f} {((y1+y2)/2)/640:.9f} {np.abs((x1-x2)/640):.9f} {np.abs((y1-y2)/640):.9f}"
                    updated_lines.append(updated_line)
                txt_filename = f"crop_{os.path.splitext(image_file)[0]}.txt"
                txt_filepath = os.path.join(output_dir, txt_filename)
                with open(txt_filepath, 'w') as label_file:
                    label_file.write('\n'.join(updated_lines))

                # Save the cropped image
                cropped_image_path = os.path.join(output_dir, f"crop_{image_file}")
                cv2.imwrite(cropped_image_path, cropped_image)

if __name__ == "__main__":
    data_dir = r"D:\semesters\semester-4\DP\classifier\numberplate letter classification\plate_detection\test\plate_detection_manually_classified\plate_detection"
    output_dir = r"D:/semesters/semester-4/DP/classifier/numberplate letter classification/plate_detection/final_data"
    preprocess_dataset(data_dir, output_dir)