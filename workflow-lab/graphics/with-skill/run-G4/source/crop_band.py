"""Crop the top band (rows 0-270) of two same-size images. Usage: crop_band.py <in> <out>"""
import sys
from PIL import Image
Image.open(sys.argv[1]).convert("RGBA").crop((0,0,600,270)).save(sys.argv[2])
