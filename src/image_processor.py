import cv2
import numpy as np

def show_channel(img, channel):
    b, g, r = cv2.split(img)
    zeros = np.zeros_like(b)
    if channel == 'R':
        return cv2.merge([zeros, zeros, r])
    elif channel == 'G':
        return cv2.merge([zeros, g, zeros])
    elif channel == 'B':
        return cv2.merge([b, zeros, zeros])
    else:
        return img

def negative_image(img):
    return cv2.bitwise_not(img)

def blur_image(img, k):
    return cv2.blur(img, (k, k))

def draw_rectangle(img, x1, y1, x2, y2):
    img_copy = img.copy()
    cv2.rectangle(img_copy, (x1, y1), (x2, y2), (255, 0, 0), 2)  # Синий цвет
    return img_copy