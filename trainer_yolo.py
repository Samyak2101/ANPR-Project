from ultralytics import YOLO

def train_model():
    # Load the YOLO model with the 'last.pt' checkpoint
    # Replace 'path/to/last.pt' with the actual path to your last checkpoint
    #model = YOLO(r"D:\semesters\semester-4\DP\code\final_script\my_final\runs\runs\detect\train6_final_2\weights\best.pt")
    model= YOLO(r"yolov8m.pt")
    # Continue training the model
    results = model.train(
        data=r"D:\semesters\final_repo\ANPR\train_data\ANOTATED_YOLO.v3i.yolov8\data.yaml",  # Path to your dataset yaml file
        epochs=300,              # Total number of training epochs
        batch=16,                # Batch size
        imgsz=640,               # Image size
        device=0
                      # Resume training from the checkpoint
    )

    # Print the training results


    print(results)

if __name__ == "__main__":
    train_model()
