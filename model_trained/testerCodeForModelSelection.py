import cv2
from ultralytics import YOLO

# Load the YOLOv8 model
model = YOLO(r'D:\semesters\semester-4\DP\code\final_script\my_final\sir_show\runs\detect\train4\weights\best.pt')

# Set the confidence threshold (adjust this value as needed)
model.conf = 0.2  # For example, 50% confidence
# Open the image file
image_path = r'D:\semesters\semester-4\DP\code\final_script\my_final\sir_show\data\2024-05-29\track_id_2\numb_plate_cutout.jpg'
image = cv2.imread(image_path)

# Paste the image data here (or provide a base64-encoded string)
# # For example:
# from base64 import b64decode
# image_data = b64decode("iVBORw0KGgoAAAANSUhEUgAAABAAAA...")
# image = cv2.imdecode(np.frombuffer(image_data, np.uint8), cv2.IMREAD_COLOR)

if image is None:
    print("Error: Could not read the image.")
    exit()

# Resize the image (adjust the dimensions as needed)
image = cv2.resize(image, (640,400))

# Perform object detection
results = model(image)

# Draw bounding boxes and labels on the image
for result in results:
    boxes = result.boxes
    
    for box in boxes:
        x1, y1, x2, y2 = box.xyxy[0]
        conf = box.conf[0]
        cls = box.cls[0]
        label = f"{model.names[int(cls)]} {conf:.2f}"
        
        # Filter out detections below the confidence threshold
        if conf < model.conf:
            continue
        
        # Draw the bounding box
        cv2.rectangle(image, (int(x1), int(y1)), (int(x2), int(y2)), (0, 255, 0), 2)
        
        # Put the label above the bounding box
        cv2.putText(image, label, (int(x1), int(y1) - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2)
        
        print(f"Detection confidence for {model.names[int(cls)]}: {conf:.2f}")

# Display the image
cv2.imshow('YOLOv8 Detection', image)
cv2.waitKey(0)

# Close the window
cv2.destroyAllWindows()