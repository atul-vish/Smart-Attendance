"""Minimal face detection + encoding straight on top of dlib.

Does exactly what the `face_recognition` package does for the calls we use
(HOG face finder, 5-point landmarks, 128-number encodings), so embeddings are
interchangeable with ones made by that package. Using dlib directly means the
install is only:  dlib-bin  face_recognition_models  setuptools<81
(no `--no-deps` trick, nothing to compile - this is what makes cloud deploys work).
"""

import numpy as np

_models = {}


def _get():
    if not _models:
        import dlib
        import face_recognition_models as m

        _models["dlib"] = dlib
        _models["detector"] = dlib.get_frontal_face_detector()
        _models["pose"] = dlib.shape_predictor(m.pose_predictor_five_point_model_location())
        _models["encoder"] = dlib.face_recognition_model_v1(m.face_recognition_model_location())
    return _models


def face_locations(rgb, number_of_times_to_upsample=1):
    """RGB uint8 array -> [(top, right, bottom, left), ...] clipped to the image."""
    mod = _get()
    h, w = rgb.shape[:2]
    boxes = []
    for r in mod["detector"](rgb, number_of_times_to_upsample):
        boxes.append((max(r.top(), 0), min(r.right(), w), min(r.bottom(), h), max(r.left(), 0)))
    return boxes


def face_encodings(rgb, boxes):
    """One 128-number numpy vector per box."""
    mod = _get()
    dlib = mod["dlib"]
    out = []
    for top, right, bottom, left in boxes:
        shape = mod["pose"](rgb, dlib.rectangle(left, top, right, bottom))
        out.append(np.array(mod["encoder"].compute_face_descriptor(rgb, shape, 1)))
    return out
