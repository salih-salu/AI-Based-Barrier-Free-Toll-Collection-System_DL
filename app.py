from flask import Flask, render_template, request, Response
import cv2
import os

from utils.detector import process_frame
from utils.database import get_toll_history, get_total_collection

app = Flask(__name__)

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Store selected source
SOURCE_TYPE = "upload"


@app.route('/')
def home():
    return render_template("index.html")


@app.route('/upload', methods=['POST'])
def upload():

    global SOURCE_TYPE

    SOURCE_TYPE = request.form.get("source_type")

    # Camera selected
    if SOURCE_TYPE == "camera":
        return render_template("dashboard.html")

    # Upload selected
    video = request.files.get('video')

    if not video or video.filename == "":
        return "Please select a video"

    video_path = os.path.join(
        app.config["UPLOAD_FOLDER"],
        "current_video.mp4"
    )

    video.save(video_path)

    return render_template("dashboard.html")


def generate_frames():

    global SOURCE_TYPE

    # Camera Mode
    if SOURCE_TYPE == "camera":

        cap = cv2.VideoCapture(0)

        if not cap.isOpened():
            print("Cannot access camera")
            return

    # Video Upload Mode
    else:

        video_path = os.path.join(
            app.config["UPLOAD_FOLDER"],
            "current_video.mp4"
        )

        cap = cv2.VideoCapture(video_path)
        
    # frame_count = 0

    # while True:

    #     success, frame = cap.read()

    #     if not success:
    #         break

    #     frame_count += 1

    #     if frame_count % 5 == 0:
    #         frame = process_frame(frame)

    #     ret, buffer = cv2.imencode('.jpg', frame)

    #     if not ret:
    #         continue

    #     frame_bytes = buffer.tobytes()

    #     yield (
    #         b'--frame\r\n'
    #         b'Content-Type: image/jpeg\r\n\r\n'
    #         + frame_bytes +
    #         b'\r\n'
    #     )    

    

    while True:

        success, frame = cap.read()

        if not success:
            break

        frame = process_frame(frame)

        ret, buffer = cv2.imencode('.jpg', frame)

        if not ret:
            continue

        frame_bytes = buffer.tobytes()

        yield (
            b'--frame\r\n'
            b'Content-Type: image/jpeg\r\n\r\n'
            + frame_bytes +
            b'\r\n'
        )

    

    cap.release()


@app.route('/video_feed')
def video_feed():

    return Response(
        generate_frames(),
        mimetype='multipart/x-mixed-replace; boundary=frame'
    )


@app.route('/toll_history')
def toll_history():

    records = get_toll_history()
    total_amount = get_total_collection()

    return render_template(
        "toll_history.html",
        records=records,
        total_amount=total_amount
    )



if __name__ == "__main__":
    app.run(debug=True)