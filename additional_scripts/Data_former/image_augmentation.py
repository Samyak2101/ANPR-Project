# -*- coding: utf-8 -*-
"""
Created on Wed Apr 24 14:44:08 2024

@author: chetan kukreja
"""

import numpy as np
import imgaug as ia
import imgaug.augmenters as iaa
import cv2
import os
import time
from imgaug.augmentables.bbs import BoundingBox, BoundingBoxesOnImage
import matplotlib.pyplot as plt
import matplotlib.patches as patches

ia.seed(1)
seq = iaa.Sequential([
    # Change Hue, Saturation, and Value
    iaa.MultiplyHueAndSaturation((0.5, 1.5), per_channel=True),
    iaa.MultiplyAndAddToBrightness(mul=(0.5, 1.5), add=(-30, 30)),
    iaa.MultiplyBrightness((0.2, 1.8)),# Change brightness (more for night conditions)
    # Translation Augmentation
    iaa.TranslateX(percent=(-0.2, 0.2)),
    iaa.TranslateY(percent=(-0.2, 0.2)),
    iaa.PerspectiveTransform(scale=(0.01, 0.1)),# Image Prospective Transform Augmentation
    iaa.Affine(scale=(0.4, 1.3)),# Image Scale Augmentation (zoom in and zoom out)
    iaa.Affine(shear=(-10, 10)),# Image Shear Augmentation
    iaa.Fliplr(0.1),# Flip Left-Right (Horizontally)
    iaa.Crop(percent=(0, 0.2)),# Image Mosaic Augmentation
    # Additional augmentations
    iaa.Sometimes(0.5, iaa.GaussianBlur(sigma=(0, 0.5))),
    iaa.Sometimes(0.5, iaa.AdditiveGaussianNoise(scale=(0, 0.05 * 255), per_channel=0.5)),
    iaa.Sometimes(0.5, iaa.CoarseDropout(0.02, size_percent=0.5)),
    iaa.Sometimes(0.5, iaa.Invert(0.25)),
    iaa.Sometimes(0.5, iaa.Solarize(0.5)),
], random_order=True)

def augmentation(data_dir,output_dir):
    image_files = [f for f in os.listdir(data_dir) if f.endswith(('.jpg', '.png', '.bmp'))]
    for t, image_file in enumerate(image_files):
        print(t)
        try:
            time.sleep(0.05)
            image_path = os.path.join(data_dir, image_file)
            image = cv2.imread(image_path)
            label_file = os.path.splitext(image_file)[0] + '.txt'
            label_path = os.path.join(data_dir, label_file)
            height, width, _ = image.shape
            print(image.shape)
            with open(label_path, 'r') as label_file:
                lines = label_file.readlines()
            x1=[]
            x2=[]
            y1=[]
            y2=[]
            for line in lines:
                label_parts = line.strip().split()
                label=label_parts[0]
                x_center = float(label_parts[1]) * width
                y_center = float(label_parts[2]) * height
                bbox_width = float(label_parts[3]) * width
                bbox_height = float(label_parts[4]) * height
                x1.append(x_center-bbox_width//2)
                x2.append(x_center+bbox_width//2)
                y1.append(y_center-bbox_height//2)
                y2.append(y_center+bbox_height//2)
            bbs = BoundingBoxesOnImage([BoundingBox(x1=x1_val, x2=x2_val, y1=y1_val, y2=y2_val,label=label) for x1_val, x2_val, y1_val, y2_val in zip(x1, x2, y1, y2)], shape=image.shape)
    # this  is the loading of image
            images = np.array(
                [image for _ in range(15)],
                dtype=np.uint8
            )
            bbs_batch=[bbs for _ in range(15)]
            images_aug, bbs_aug = seq(images=images, bounding_boxes=bbs_batch)
            # Plot bounding boxes on augmented images
            fig, axes = plt.subplots(nrows=5, ncols=3, figsize=(12, 20))
            for i, (aug_image, aug_bbs) in enumerate(zip(images_aug, bbs_aug)):
                aug_bbs = aug_bbs.remove_out_of_image().clip_out_of_image()
                ax = axes.flat[i]
                ax.imshow(cv2.cvtColor(aug_image, cv2.COLOR_BGR2RGB))
    
                # Draw bounding boxes using matplotlib
                for bb in aug_bbs:
                    x1, x2, y1, y2 = bb.x1, bb.x2, bb.y1, bb.y2
                    rect = patches.Rectangle((x1, y1), x2 - x1, y2 - y1, linewidth=2, edgecolor='r', facecolor='none')
                    ax.add_patch(rect)
    
                ax.set_xticks([])
                ax.set_yticks([])
    
            plt.subplots_adjust(wspace=0.1, hspace=0.1)
            plt.show()
            
            for i, (aug_image, aug_bbs) in enumerate(zip(images_aug, bbs_aug)):
                aug_image_filename = f"{os.path.splitext(image_file)[0]}_{i}.png"
                aug_image_path = os.path.join(output_dir, aug_image_filename)
                cv2.imwrite(aug_image_path, aug_image)
    
                aug_bbs = aug_bbs.remove_out_of_image().clip_out_of_image()
                aug_label_filename = f"{os.path.splitext(image_file)[0]}_{i}.txt"
                aug_label_path = os.path.join(output_dir, aug_label_filename)
                with open(aug_label_path, 'w') as label_file:
                    updated_lines = []
                    for bb in aug_bbs:
                        x1, x2, y1, y2 = bb.x1, bb.x2, bb.y1, bb.y2
                        label = bb.label
                        updated_line = f"{label} {((x1+x2)/2)/640:.9f} {((y1+y2)/2)/640:.9f} {np.abs((x1-x2)/640):.9f} {np.abs((y1-y2)/640):.9f}"
                        updated_lines.append(updated_line)
                    label_file.write('\n'.join(updated_lines))        
            # Reshape the images_aug array to flatten the batch dimension
            images_aug_flat = images_aug.reshape(-1, 640, 640, 3)
            
            # Create a figure with 5 rows and 3 columns
            fig, axes = plt.subplots(nrows=5, ncols=3, figsize=(12, 20))
            
            # Iterate over the axes and plot the images
            for i, ax in enumerate(axes.flat):
                if i < len(images_aug_flat):
                    ax.imshow(images_aug_flat[i])
                    ax.set_xticks([])
                    ax.set_yticks([])
                else:
                    ax.axis('off')
            
            # Adjust the spacing between subplots
            plt.subplots_adjust(wspace=0.1, hspace=0.1)
            
            # Show the plot
            plt.show()
        except:
            print(image_file,"not extracted")
if __name__=="__main__":
    data_dir = r"D:\semesters\semester-4\DP\classifier\numberplate letter classification\plate_detection\augment_intermidiate"
    output_dir = r"D:\semesters\semester-4\DP\classifier\numberplate letter classification\plate_detection\augmented"
    augmentation(data_dir, output_dir)