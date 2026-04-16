# Automatic Number Plate Recognition System

This project implements an Automatic Number Plate Recognition (ANPR) system using computer vision and machine learning techniques. It is designed to accurately recognize license plate numbers under various conditions, including poor lighting, distorted angles, and low resolutions.

## Features

- Real-time license plate detection and recognition
- Support for Indian license plates, including electric vehicle plates
- Image stacking technique for improved accuracy
- Customized for deployment on Raspberry Pi with Google Coral TPU acceleration
- Web interface for searching and viewing recognized plates
- Multi-threaded processing for improved performance
- MongoDB integration for storing recognized plate data

## System Architecture

The system consists of three main components:

1. Plate Tracking: Uses YOLOv8 and BoT-SORT for real-time plate detection and tracking
2. Image Stacking: Aligns and combines multiple images of the same plate for improved quality
3. Character Recognition: Identifies alphanumeric characters on the plate

## Hardware Requirements

- 2x Raspberry Pi 5 (4GB RAM)
- 1x Google Coral TPU M.2 Accelerator
- 1x Raspberry Pi Camera Module 3 NoIR
- IR flood lights for low-light conditions

## Software Components

- `client2.py`: Main script for capturing video feed, detecting vehicles, and processing license plates
- `utils.py`: Utility functions for polygon selection and point-in-polygon testing
- `utils2.py`: Contains core functions for image processing, ANPR, and database operations
- `additional_scripts/`: Contains auxiliary scripts
- `code_to_run_on_PC/`: Scripts for PC-based development and testing
- `Code_to_run_on_R_Pi/`: Scripts optimized for Raspberry Pi deployment
- `model_trained/`: Trained machine learning models
- `sample_videos/`: Test videos for system evaluation
- `train_data/`: Dataset used for training models
- `website/`: Web interface for the ANPR system

## Installation

1. Clone this repository
2. Install required dependencies:
    pip install opencv-python numpy ultralytics pymongo
3. Set up Raspberry Pi and Google Coral TPU
4. Install MongoDB and configure the connection in `utils2.py`

## Usage

1. Run the main script:
    python client2.py
2. Use the polygon selection tool to define the region of interest
3. The system will start processing the video feed and recognizing license plates
4. Recognized plates will be saved to the specified output folder and stored in MongoDB

## Data Processing

- The system uses a Least Recently Used (LRU) cache to manage tracked vehicles
- Vehicle color detection is performed using color histograms
- License plate text is organized based on Indian license plate formats
- Processed data is stored in JSON format and inserted into MongoDB

## Contributing

Contributions to improve the system are welcome. Please submit pull requests or open issues for any bugs or feature requests.

## License

(Specify the license under which this project is released)

## Acknowledgments

- Dr. KV Uday (Project Supervisor)
- Indian Institute of Technology Mandi