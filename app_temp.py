import cv2
from ultralytics import YOLO

# Vehicle detection model
vehicle_model = YOLO("yolo11n.pt")

# Number plate detection model
plate_model = YOLO("number_plate.pt")

video = cv2.VideoCapture("Road_vd.mp4")

while True:

    success, frame = video.read()

    if not success:
        break

    vehicle_results = vehicle_model(frame, conf=0.6)

    for result in vehicle_results:

        for box in result.boxes:

            cls = int(box.cls[0])
            conf = float(box.conf[0])

            class_name = vehicle_model.names[cls]

            # Detect only cars
            if class_name == "car":

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                # Draw car box
                cv2.rectangle(frame,
                              (x1, y1),
                              (x2, y2),
                              (0, 255, 0),
                              2)

                cv2.putText(frame,
                            "Car",
                            (x1, y1 - 10),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.7,
                            (0, 255, 0),
                            2)

                # Crop car region
                car_crop = frame[y1:y2, x1:x2]

                if car_crop.size == 0:
                    continue

                # Detect number plate inside car
                plate_results = plate_model(car_crop, conf=0.5)

                for p_result in plate_results:

                    for p_box in p_result.boxes:

                        px1, py1, px2, py2 = map(int,
                                                 p_box.xyxy[0])

                        # Convert crop coordinates
                        # back to original image
                        px1 += x1
                        py1 += y1
                        px2 += x1
                        py2 += y1

                        # Draw number plate box
                        cv2.rectangle(frame,
                                      (px1, py1),
                                      (px2, py2),
                                      (255, 0, 0),
                                      2)

                        cv2.putText(frame,
                                    "Number Plate",
                                    (px1, py1 - 10),
                                    cv2.FONT_HERSHEY_SIMPLEX,
                                    0.6,
                                    (255, 0, 0),
                                    2)

    cv2.imshow("Toll System", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

video.release()
cv2.destroyAllWindows()