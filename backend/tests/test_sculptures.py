import numpy as np
import cv2
from cv_engine import sculptures


def make_dummy_sculpture():
    # simple white rectangle on black background
    img = np.zeros((100, 50, 3), dtype=np.uint8)
    cv2.rectangle(img, (10, 20), (40, 80), (255, 255, 255), -1)
    return img


def test_process_sculpture_basic():
    img = make_dummy_sculpture()
    res = sculptures.process_sculpture(img)
    assert 'bbox_pixel_height' in res['metrics']
    assert res['metrics']['bbox_pixel_width'] > 0
    assert 'relief_sharpness' in res['metrics']
    assert res['metrics']['age_estimate'] in ('Newer', 'Moderately worn', 'New', 'Unknown')


def test_scale_conversion():
    img = make_dummy_sculpture()
    scale = 0.2  # units per pixel
    res = sculptures.process_sculpture(img, scale=scale)
    m = res['metrics']
    assert 'bbox_height_real' in m
    assert abs(m['bbox_height_real'] - m['bbox_pixel_height'] * scale) < 1e-3
    assert 'est_head_height_real' in m



def test_face_detection_no_face():
    img = make_dummy_sculpture()
    res = sculptures.process_sculpture(img)
    # dummy rectangle should not trigger face detection
    # metrics should not contain face dimensions
    assert 'face_width_real' not in res['metrics']
    assert 'face_height_real' not in res['metrics']


def test_measurement_units():
    from cv_engine import measurement
    img = make_dummy_sculpture()
    # reference width of 50 units -> pixel_ratio = 50 / 50px = 1
    dims = measurement.measure_dimensions(img, 50, mask=None)
    assert 'image_width' in dims and 'image_height' in dims
    assert dims['image_width'] == 50.0
    assert dims['pixel_ratio'] == 1.0
    
    # with a mask bounding box 20x30 px the roi dimensions should scale
    mask = np.zeros(img.shape[:2], dtype=np.uint8)
    mask[20:80, 10:40] = 255
    dims2 = measurement.measure_dimensions(img, 100, mask=mask)
    assert dims2['roi_dimensions']['width'] == 30 * (100/50)
    assert dims2['roi_dimensions']['height'] == 60 * (100/50)
