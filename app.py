import os
import cv2
import dlib
import numpy as np
from flask import Flask, render_template, Response, request, jsonify

app = Flask(__name__)

# OpenCVのビデオキャプチャを初期化
cap = cv2.VideoCapture(0)

# Dlibのセットアップ
detector = dlib.get_frontal_face_detector()
predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
MOUTH_LANDMARKS = list(range(48, 68))

# 画像を保存するパス
SAVE_PATH_NORMAL = 'static/normal.jpg'
SAVE_PATH_FUNNY = 'static/funny.jpg'

# ランドマーク位置取得関数
def get_landmarks(image):
    faces = detector(image)
    if len(faces) == 0:
        return None
    landmarks = predictor(image, faces[0])
    return [(landmarks.part(n).x, landmarks.part(n).y) for n in range(68)]

# 変化率計算関数
def calculate_change_rate(landmarks1, landmarks2, mouth_weight=0.5):
    total_change = 0
    for i, ((x1, y1), (x2, y2)) in enumerate(zip(landmarks1, landmarks2)):
        change = np.sqrt((x2 - x1)**2 + (y2 - y1)**2)
        if i in MOUTH_LANDMARKS:
            change *= mouth_weight
        total_change += change
    return total_change / len(landmarks1)

# Webカメラの映像をストリーミングする関数
def generate_frames():
    while True:
        success, frame = cap.read()
        if not success:
            break
        else:
            # フレームをJPEG形式にエンコード
            ret, buffer = cv2.imencode('.jpg', frame)
            frame = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame + b'\r\n')

# ホームページ
@app.route('/')
def index():
    return render_template('index.html')

# カメラの映像をストリーミングするエンドポイント
@app.route('/video_feed')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')

# 真顔撮影エンドポイント
@app.route('/capture_normal', methods=['POST'])
def capture_normal():
    success, frame = cap.read()
    if not success:
        return jsonify({'error': 'カメラから画像を取得できませんでした。'})

    # 画像を保存
    cv2.imwrite(SAVE_PATH_NORMAL, frame)
    return jsonify({'message': '真顔を保存しました。'})

# 変顔撮影エンドポイント
@app.route('/capture_funny', methods=['POST'])
def capture_funny():
    success, frame = cap.read()
    if not success:
        return jsonify({'error': 'カメラから画像を取得できませんでした。'})

    # 画像を保存
    cv2.imwrite(SAVE_PATH_FUNNY, frame)
    return jsonify({'message': '変顔を保存しました。'})

# 真顔と変顔から変顔度合いを計算するエンドポイント
@app.route('/calculate_score', methods=['POST'])
def calculate_score():
    image_normal = cv2.imread(SAVE_PATH_NORMAL)
    image_funny = cv2.imread(SAVE_PATH_FUNNY)

    # ランドマーク取得
    landmarks_normal = get_landmarks(image_normal)
    landmarks_funny = get_landmarks(image_funny)

    if landmarks_normal and landmarks_funny:
        change_rate = calculate_change_rate(landmarks_normal, landmarks_funny, mouth_weight=0.5)
        threshold = 100
        result = "変顔です！" if change_rate > threshold else "もう少し変顔を頑張ってください！"
        return jsonify({'score': change_rate, 'result': result})
    else:
        return jsonify({'error': '顔が検出されませんでした。'})

if __name__ == '__main__':
    app.run(debug=True)
