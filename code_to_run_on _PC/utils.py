# utils.py
import cv2
import numpy as np

def get_polygon_points(frame):
    # Create a window and display the frame
    cv2.namedWindow("Polygon Selection")
    cv2.imshow("Polygon Selection", frame)

    # Initialize variables
    polygon_points = []
    drawing = False

    # Define the mouse callback function
    def draw_polygon(event, x, y, flags, param):
        nonlocal drawing

        if event == cv2.EVENT_LBUTTONDOWN:
            drawing = True
            polygon_points.append((x, y))
        elif event == cv2.EVENT_LBUTTONUP:
            drawing = False
            cv2.circle(frame, (x, y), 3, (0, 0, 255), -1)
            polygon_points.append((x, y))
            cv2.polylines(frame, [np.array(polygon_points)], True, (0, 255, 0), 2)
            cv2.imshow("Polygon Selection", frame)

    # Set the mouse callback function
    cv2.setMouseCallback("Polygon Selection", draw_polygon)

    # Wait until the user presses 'q' or closes the window
    while True:
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or cv2.getWindowProperty("Polygon Selection", cv2.WND_PROP_VISIBLE) < 1:
            break

    # Close the window
    cv2.destroyAllWindows()

    # Return the polygon points
    return np.array(polygon_points)

def is_inside_polygon(point, polygon):
    """
    Checks if a point is inside a polygon.

    Args:
        point (tuple): The point to check (x, y).
        polygon (numpy.ndarray): Array of polygon points [(x1, y1), (x2, y2), ...].

    Returns:
        bool: True if the point is inside the polygon, False otherwise.
    """
    x, y = point
    is_inside = False
    j = len(polygon) - 1
    if polygon.shape[0]==1:
        polygon=polygon.reshape(2,2)
    for i in range(len(polygon)):
        x_i, y_i = polygon[i]
        x_j, y_j = polygon[j]

        if ((y_i > y) != (y_j > y)) and (x < (x_j - x_i) * (y - y_i) / (y_j - y_i) + x_i):
            is_inside = not is_inside

        j = i

    return is_inside