# ============================================
# STANDARD LIBRARY
# ============================================
import os
import time
import threading
import queue
from collections import deque
import warnings
warnings.filterwarnings('ignore')

# ============================================
# GUI FRAMEWORK
# ============================================
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

# ============================================
# IMAGE PROCESSING
# ============================================
from PIL import Image, ImageTk, ImageDraw, ImageFilter, ImageOps
import numpy as np
import cv2
from rembg import remove

# ============================================
# VISUALIZATION
# ============================================
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
