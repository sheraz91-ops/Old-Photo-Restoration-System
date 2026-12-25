# filters.py
# All the image filters used in the project are written here.
# Each function takes an image and returns the filtered image.

import cv2
import numpy as np


def median_filter(img, ksize=3):
    # Removes salt and pepper noise. Good for old scanned photos.
    return cv2.medianBlur(img, ksize)


def bilateral_filter(img, d=9, sigma_color=75, sigma_space=75):
    # Smooths the photo but keeps edges sharp.
    return cv2.bilateralFilter(img, d, sigma_color, sigma_space)


def notch_filter(img):
    # Removes repeating pattern noise using FFT.
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    f = np.fft.fft2(gray)
    fshift = np.fft.fftshift(f)
    rows, cols = gray.shape
    crow, ccol = rows // 2, cols // 2
    mask = np.ones((rows, cols), np.uint8)
    r = 12
    mask[crow - r:crow + r, ccol - r:ccol + r] = 0
    mask[crow, ccol] = 1
    result = np.fft.ifft2(np.fft.ifftshift(fshift * mask))
    result = np.abs(result)
    result = cv2.normalize(result, None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
    return cv2.cvtColor(result, cv2.COLOR_GRAY2BGR)


def inpaint_scratches(img):
    # Finds bright scratch lines and fills them from nearby pixels.
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    blur = cv2.medianBlur(gray, 5)
    diff = cv2.absdiff(gray, blur)
    _, mask = cv2.threshold(diff, 38, 255, cv2.THRESH_BINARY)
    mask = cv2.dilate(mask, np.ones((3, 3), np.uint8), iterations=1)
    return cv2.inpaint(img, mask, 3, cv2.INPAINT_TELEA), mask


def fix_fading(img):
    # Old photos look washed out. CLAHE brings contrast back.
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    l, a, b = cv2.split(lab)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    l = clahe.apply(l)
    return cv2.cvtColor(cv2.merge((l, a, b)), cv2.COLOR_LAB2BGR)


def sharpen(img):
    kernel = np.array([[0, -1, 0], [-1, 5, -1], [0, -1, 0]])
    return cv2.filter2D(img, -1, kernel)


def denoise(img):
    # Strong noise removal. Keeps the photo natural, not plastic.
    return cv2.fastNlMeansDenoisingColored(img, None, 6, 6, 7, 21)