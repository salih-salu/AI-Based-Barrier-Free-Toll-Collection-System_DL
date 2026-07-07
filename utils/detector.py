import cv2
import pytesseract
# import easyocr
import re
import time
from ultralytics import YOLO
from utils.telegram_bot import send_message
from utils.database import get_vehicle_details, deduct_toll, save_toll_entry

vehicle_model = YOLO("models/yolo11n.pt")
plate_model = YOLO("models/number_plate.pt")



pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
# reader = easyocr.Reader(['en'], gpu=False)

def clean_plate_text(text):

    text = text.upper()

    text = re.sub(r'[^A-Z0-9]', '', text)

    return text

last_deduction = {}

low_balance_frames = {}

# def can_deduct(plate_number):

#     current_time = time.time()

#     if plate_number not in last_deduction:

#         last_deduction[plate_number] = current_time

#         return True, 0

#     elapsed = current_time - last_deduction[plate_number]

#     if elapsed >= 60:

#         last_deduction[plate_number] = current_time

#         return True, 0

#     remaining = int(60 - elapsed)

#     return False, remaining
    
    
def can_deduct(plate_number, cooldown=300):
    current_time = time.time()

    if plate_number not in last_deduction:
        last_deduction[plate_number] = current_time
        return True, 0

    elapsed = current_time - last_deduction[plate_number]

    if elapsed >= cooldown:
        last_deduction[plate_number] = current_time
        return True, 0

    remaining = int(cooldown - elapsed)
    return False, remaining


def process_frame(frame):
    # frame = cv2.resize(frame, (640, 360))
    

    vehicle_results = vehicle_model(frame, imgsz=640, conf=0.6)
    # print(vehicle_results)

    for result in vehicle_results:

        for box in result.boxes:

            cls = int(box.cls[0])
            class_name = vehicle_model.names[cls]

            if class_name == "car":

                x1, y1, x2, y2 = map(int, box.xyxy[0])

                cv2.rectangle(
                    frame,
                    (x1, y1),
                    (x2, y2),
                    (0, 255, 0),
                    2
                )

                cv2.putText(
                    frame,
                    "Car",
                    (x1, y1 - 12),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    2.5,
                    (0, 255, 0),
                    8
                )

                car_crop = frame[y1:y2, x1:x2]

                if car_crop.size == 0:
                    continue

                plate_results = plate_model(
                    car_crop,
                    conf=0.5
                )

                for p_result in plate_results:

                    for p_box in p_result.boxes:

                        px1, py1, px2, py2 = map(
                            int,
                            p_box.xyxy[0]
                        )

                        px1 += x1
                        py1 += y1
                        px2 += x1
                        py2 += y1

                        cv2.rectangle(
                            frame,
                            (px1, py1),
                            (px2, py2),
                            (255, 0, 0),
                            6
                        )

                        plate_crop = frame[
                            py1:py2,
                            px1:px2
                        ]

                        if plate_crop.size == 0:
                            continue

                        # OCR Preprocessing
                        gray = cv2.cvtColor(
                            plate_crop,
                            cv2.COLOR_BGR2GRAY
                        )

                        gray = cv2.GaussianBlur(
                            gray,
                            (3, 3),
                            0
                        )

                        _, thresh = cv2.threshold(
                            gray,
                            0,
                            255,
                            cv2.THRESH_BINARY +
                            cv2.THRESH_OTSU
                        )

                        text = pytesseract.image_to_string(
                            thresh,
                            config='--psm 7'
                        )

                        plate_text = clean_plate_text(text)
                        
                        vehicle = get_vehicle_details(plate_text)
                        # print(vehicle)
                        owner = "Unknown"
                        balance = 0
                        toll_amount = 50
                        
                        
                        payment_status = ""
                        t_status = ''
                        
                        
                        
                        if vehicle:
                            vehicle_id = vehicle[0]
                            plate_no = vehicle[1]
                            owner = vehicle[2]
                            fastag = vehicle[3]
                            balance = vehicle[4]
                            chat_id = vehicle[5]

                            allowed, remaining = can_deduct(plate_text)
                            
                            if allowed:

                                if balance < toll_amount:

                                    payment_status = "Insufficient Balance"

                                    low_balance_frames[plate_text] = 5
                                    
                                    deduct_toll(
                                        plate_text,
                                        toll_amount
                                    )

                                    save_toll_entry(
                                        vehicle_id,
                                        toll_amount,
                                        "Pending"
                                    )
                                    updated_vehicle = get_vehicle_details(plate_text)
                                    balance = updated_vehicle[4]
                                    
                                    
                                    message = f"""
                                    ⚠️ AI Toll Collection System

                                    Vehicle : {plate_no}
                                    Owner   : {owner}

                                    Status : Pending

                                    Current Balance : ₹{balance}

                                    Please recharge your FASTag account.

                                    Safe Journey.
                                    """

                                    send_message(chat_id, message)

                                else:

                                    deduct_toll(
                                        plate_text,
                                        toll_amount
                                    )
                                    
                                    updated_vehicle = get_vehicle_details(plate_text)
                                    balance = updated_vehicle[4]
                                    
                                    message = f"""
                                    🚗 AI Toll Collection System

                                    Vehicle : {plate_no}
                                    Owner   : {owner}

                                    Toll Amount : ₹{toll_amount}
                                    Status      : Paid

                                    Remaining Balance : ₹{balance}

                                    Happy Journey 😊
                                    """

                                    send_message(chat_id, message)

                                    save_toll_entry(
                                        vehicle_id,
                                        toll_amount,
                                        "Paid"
                                    )

                                    payment_status = "Toll Paid"

                            else:

                                payment_status = (
                                    f"Toll Already Paid ({remaining}s)"
                                )
                                # payment_status = (
                                #     f"Toll Already Paid "
                                # )
                        

                        
                        if len(plate_text) >= 6:
                            cv2.putText(
                                frame,
                                plate_text,
                                (px1, py1 - 30),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1.5,
                                (0, 255, 255),
                                3
                            )
                            cv2.putText(
                                frame,
                                f"Owner: {owner}",
                                (px1, py1 - 80),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1.5,
                                (0,255,0),
                                3
                            )

                            cv2.putText(
                                frame,
                                f"Balance: Rs.{balance}",
                                (px1, py1 - 130),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1.5,
                                (255,255,0),
                                3
                            )
                            if payment_status == "Toll Paid":

                                color = (0, 255, 0)

                            else:

                                color = (0, 0, 255)

                            cv2.putText(
                                frame,
                                payment_status,
                                (px1, py1 - 180),
                                cv2.FONT_HERSHEY_SIMPLEX,
                                1.5,
                                color,
                                3
                            )
                            if plate_text in low_balance_frames:

                                if low_balance_frames[plate_text] > 0:

                                    cv2.putText(
                                        frame,
                                        "INSUFFICIENT BALANCE",
                                        (50, 100),
                                        cv2.FONT_HERSHEY_SIMPLEX,
                                        2.5,
                                        (0, 0, 255),
                                        4
                                    )

                                    low_balance_frames[plate_text] -= 1

                                else:

                                    del low_balance_frames[plate_text]
                        
    return frame