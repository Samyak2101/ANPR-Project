import os
import shutil
import random
from pathlib import Path

# Set the source and destination directories
src_images_dir = r'D:\semesters\semester-4\DP\classifier\numberplate letter classification\plate_detection\final_data\images'
src_labels_dir = r'D:\semesters\semester-4\DP\classifier\numberplate letter classification\plate_detection\final_data\labels'
dest_dir = r'D:\semesters\semester-4\DP\classifier\numberplate letter classification\plate_detection\final_data\training'  # Current directory

# Set the train-validation-test split ratios
train_ratio = 0.7
val_ratio = 0.2
test_ratio = 0.1

# Get a list of all image files
image_files = [f for f in os.listdir(src_images_dir) if f.endswith('.jpg') or f.endswith('.png')]

# Shuffle the list of image files
random.shuffle(image_files)

# Split the list into train, validation, and test sets
num_files = len(image_files)
train_files = image_files[:int(num_files * train_ratio)]
val_files = image_files[int(num_files * train_ratio):int(num_files * (train_ratio + val_ratio))]
test_files = image_files[int(num_files * (train_ratio + val_ratio)):]

# Create the necessary folders
train_images_dir = os.path.join(dest_dir, src_images_dir, 'train')
val_images_dir = os.path.join(dest_dir, src_images_dir, 'val')
test_images_dir = os.path.join(dest_dir, src_images_dir, 'test')

train_labels_dir = os.path.join(dest_dir, src_labels_dir, 'train')
val_labels_dir = os.path.join(dest_dir, src_labels_dir, 'val')
test_labels_dir = os.path.join(dest_dir, src_labels_dir, 'test')

# Create the folders if they don't exist
os.makedirs(train_images_dir, exist_ok=True)
os.makedirs(val_images_dir, exist_ok=True)
os.makedirs(test_images_dir, exist_ok=True)
os.makedirs(train_labels_dir, exist_ok=True)
os.makedirs(val_labels_dir, exist_ok=True)
os.makedirs(test_labels_dir, exist_ok=True)

# Move the files to the appropriate folders
for file in train_files:
    src_image_path = os.path.join(src_images_dir, file)
    src_label_path = os.path.join(src_labels_dir, os.path.splitext(file)[0] + '.txt')
    dest_image_path = os.path.join(train_images_dir, file)
    dest_label_path = os.path.join(train_labels_dir, os.path.splitext(os.path.splitext(os.path.splitext(file)[0])[0])[0] + '.txt')
    shutil.copy(src_image_path, dest_image_path)
    shutil.copy(src_label_path, dest_label_path)

for file in val_files:
    src_image_path = os.path.join(src_images_dir, file)
    src_label_path = os.path.join(src_labels_dir, os.path.splitext(file)[0] + '.txt')
    dest_image_path = os.path.join(val_images_dir, file)
    dest_label_path = os.path.join(val_labels_dir, os.path.splitext(os.path.splitext(os.path.splitext(file)[0])[0])[0] + '.txt')
    shutil.copy(src_image_path, dest_image_path)
    shutil.copy(src_label_path, dest_label_path)

for file in test_files:
    src_image_path = os.path.join(src_images_dir, file)
    src_label_path = os.path.join(src_labels_dir, os.path.splitext(file)[0] + '.txt')
    dest_image_path = os.path.join(test_images_dir, file)
    dest_label_path = os.path.join(test_labels_dir, os.path.splitext(os.path.splitext(os.path.splitext(file)[0])[0])[0] + '.txt')
    shutil.copy(src_image_path, dest_image_path)
    shutil.copy(src_label_path, dest_label_path)

print("Data split completed successfully!")