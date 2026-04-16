import cv2
from sklearn.cluster import KMeans
from collections import Counter
import numpy as np

def RGB2HEX(color):
    return "#{:02x}{:02x}{:02x}".format(int(color[0]), int(color[1]), int(color[2]))

def get_image(image_path):
    image = cv2.imread(image_path)
    image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
    return image

def get_prominent_colors(image, num_colors=3):
    modified_image = cv2.resize(image, (600, 400), interpolation=cv2.INTER_AREA)
    modified_image = modified_image.reshape(modified_image.shape[0] * modified_image.shape[1], 3)

    clf = KMeans(n_clusters=num_colors)
    labels = clf.fit_predict(modified_image)

    counts = Counter(labels)
    center_colors = clf.cluster_centers_
    ordered_colors = [center_colors[i] for i in counts.keys()]
    hex_colors = [RGB2HEX(ordered_colors[i]) for i in counts.keys()]

    return ordered_colors[:num_colors], hex_colors[:num_colors]

def match_color_range(color, color_ranges):
    color_hsv = np.uint8([[color]])
    color_hsv = cv2.cvtColor(color_hsv, cv2.COLOR_RGB2HSV)[0][0]

    closest_color = None
    min_distance = float('inf')

    for color_name, (lower, upper) in color_ranges.items():
        hsv_color_range = np.uint8([[np.mean([lower[0], upper[0]]), 255, 255]])
        distance = np.linalg.norm(color_hsv - hsv_color_range)
        if distance < min_distance:
            min_distance = distance
            closest_color = color_name

    return closest_color

# Example usage
image_path = r'D:\semesters\semester-4\DP\code\final_script\my_final\sir_show\data\2024-05-29\track_id_2\car_cutout.jpg'
image = get_image(image_path)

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

prominent_colors, prominent_hex_colors = get_prominent_colors(image)
print(f"Top {len(prominent_colors)} prominent colors (RGB): {prominent_colors}")
print(f"Top {len(prominent_hex_colors)} prominent colors (HEX): {prominent_hex_colors}")

most_occurring_color = prominent_colors[1]
closest_color_name = match_color_range(most_occurring_color, color_ranges)
print(f"The most occurring color is closest to: {closest_color_name}")