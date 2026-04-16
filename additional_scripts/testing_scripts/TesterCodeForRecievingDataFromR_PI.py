import cv2
import numpy as np
import socket
import struct

# Create a TCP socket
client_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
client_socket.connect(('192.168.128.1', 8001))  # Replace with the server IP and port

try:
    while True:
        # Receive the frame length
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

        # Decode and display the frame
        frame = cv2.imdecode(frame, cv2.IMREAD_COLOR)
        cv2.imshow('Received Frame', frame)

        # Check if the user wants to quit
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

except KeyboardInterrupt:
    print("Interrupted by user.")

finally:
    # Clean up
    client_socket.close()
    cv2.destroyAllWindows()