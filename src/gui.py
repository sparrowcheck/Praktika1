import tkinter as tk
from tkinter import filedialog, simpledialog, messagebox
from PIL import Image, ImageTk
import cv2
from image_loader import load_image_file, capture_from_camera
from image_processor import show_channel, negative_image, blur_image, draw_rectangle
import numpy as np

class ImageApp:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Приложение для обработки изображений")
        self.root.geometry("800x650")

        self.image = None
        self.original_image = None
        self.display_image = None

        # Верхняя панель с загрузкой, камерой и кнопкой восстановления
        top_frame = tk.Frame(self.root)
        top_frame.pack(pady=10)
        tk.Button(top_frame, text="Загрузить изображение", command=self.load_image).pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="Сделать снимок с камеры", command=self.capture_image).pack(side=tk.LEFT, padx=5)
        tk.Button(top_frame, text="Исходное изображение", command=self.restore_original).pack(side=tk.LEFT, padx=5)

        # Метка для отображения размера изображения
        self.size_label = tk.Label(self.root, text="")
        self.size_label.pack()

        # Область для изображения
        self.canvas_frame = tk.Frame(self.root, width=640, height=400, bg="grey")
        self.canvas_frame.pack(pady=10)
        self.canvas_frame.pack_propagate(False)
        self.canvas = tk.Label(self.canvas_frame, bg="grey")
        self.canvas.pack(expand=True)

        # Нижняя панель с кнопками обработки
        bottom_frame = tk.Frame(self.root)
        bottom_frame.pack(pady=10)
        tk.Button(bottom_frame, text="Красный канал", command=lambda: self.show_channel('R')).pack(side=tk.LEFT, padx=5)
        tk.Button(bottom_frame, text="Зелёный канал", command=lambda: self.show_channel('G')).pack(side=tk.LEFT, padx=5)
        tk.Button(bottom_frame, text="Синий канал", command=lambda: self.show_channel('B')).pack(side=tk.LEFT, padx=5)
        tk.Button(bottom_frame, text="Негатив", command=self.negative).pack(side=tk.LEFT, padx=5)
        tk.Button(bottom_frame, text="Усреднение (размытие)", command=self.blur).pack(side=tk.LEFT, padx=5)
        tk.Button(bottom_frame, text="Прямоугольник", command=self.draw_rect).pack(side=tk.LEFT, padx=5)

    # --- Вспомогательная функция для масштабирования с сохранением пропорций ---
    def resize_with_aspect_ratio(self, img, max_width, max_height):
        h, w = img.shape[:2]
        scale = min(max_width / w, max_height / h)
        new_w = int(w * scale)
        new_h = int(h * scale)
        return cv2.resize(img, (new_w, new_h))

    # Загрузка изображения
    def load_image(self):
        try:
            self.image = load_image_file()
            self.original_image = self.image.copy()
            self.show_image(self.image)
            self.update_size_label()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    # Снимок с камеры
    def capture_image(self):
        try:
            self.image = capture_from_camera()
            self.original_image = self.image.copy()
            self.show_image(self.image)
            self.update_size_label()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))

    # Восстановление оригинального изображения
    def restore_original(self):
        if self.original_image is None:
            messagebox.showwarning("Внимание", "Нет изображения для восстановления")
            return
        self.image = self.original_image.copy()
        self.show_image(self.image)
        self.update_size_label()

    # Отображение изображения на экране с сохранением пропорций
    def show_image(self, img):
        img_resized = self.resize_with_aspect_ratio(img, 640, 400)
        img_rgb = cv2.cvtColor(img_resized, cv2.COLOR_BGR2RGB)
        im_pil = Image.fromarray(img_rgb)

        # Создаём "серый фон" фиксированного размера и вставляем изображение по центру
        canvas_bg = Image.new("RGB", (640, 400), (128, 128, 128))
        offset_x = (640 - im_pil.width) // 2
        offset_y = (400 - im_pil.height) // 2
        canvas_bg.paste(im_pil, (offset_x, offset_y))

        self.display_image = ImageTk.PhotoImage(canvas_bg)
        self.canvas.config(image=self.display_image)

    # Обновление метки с размером изображения
    def update_size_label(self):
        h, w = self.image.shape[:2]
        self.size_label.config(text=f"Размер изображения: {w} x {h} пикселей")

    # Показ выбранного канала
    def show_channel(self, channel):
        if self.image is None:
            messagebox.showwarning("Внимание", "Сначала загрузите изображение")
            return
        img_channel = show_channel(self.image, channel)
        self.show_image(img_channel)

    # Негатив
    def negative(self):
        if self.image is None:
            messagebox.showwarning("Внимание", "Сначала загрузите изображение")
            return
        img_neg = negative_image(self.image)
        self.show_image(img_neg)

    # Усреднение (размытие) с отображением максимального ядра
    def blur(self):
        if self.image is None:
            messagebox.showwarning("Внимание", "Сначала загрузите изображение")
            return
        h, w = self.image.shape[:2]
        max_kernel = min(h, w)
        k = simpledialog.askinteger(
            "Ввод",
            f"Введите размер ядра для усреднения (макс {max_kernel}):",
            minvalue=1, maxvalue=max_kernel
        )
        if k:
            img_blur = blur_image(self.image, k)
            self.show_image(img_blur)

    # Нарисовать прямоугольник
    def draw_rect(self):
        if self.image is None:
            messagebox.showwarning("Внимание", "Сначала загрузите изображение")
            return
        x1 = simpledialog.askinteger("Ввод", "Введите координату x1:")
        y1 = simpledialog.askinteger("Ввод", "Введите координату y1:")
        x2 = simpledialog.askinteger("Ввод", "Введите координату x2:")
        y2 = simpledialog.askinteger("Ввод", "Введите координату y2:")
        if None not in (x1, y1, x2, y2):
            img_rect = draw_rectangle(self.image, x1, y1, x2, y2)
            self.show_image(img_rect)

    def run(self):
        self.root.mainloop()