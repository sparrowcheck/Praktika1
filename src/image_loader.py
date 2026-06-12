from PIL import Image
import cv2
import numpy as np
from tkinter import filedialog, messagebox

def load_image_file():
    file_path = filedialog.askopenfilename(
        title="Выберите изображение",
        filetypes=[("Файлы изображений", "*.png;*.jpg;*.jpeg")]
    )
    if not file_path:
        raise Exception("Файл не выбран")

    try:
        # Читаем через Pillow, чтобы корректно обрабатывать кириллицу и пробелы
        pil_image = Image.open(file_path).convert("RGB")
        img = cv2.cvtColor(np.array(pil_image), cv2.COLOR_RGB2BGR)
    except Exception as e:
        raise Exception(f"Ошибка при открытии изображения: {e}")

    return img

def capture_from_camera():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise Exception("Не удалось подключиться к камере")
    ret, frame = cap.read()
    cap.release()
    if not ret:
        raise Exception("Не удалось сделать снимок с камеры")
    return frame