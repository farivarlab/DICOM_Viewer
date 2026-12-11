"""DICOM Image Comments in the on-image information text."""
import numpy as np
from pydicom.dataset import Dataset
from pydicom.uid import generate_uid

from nyxel.annotations import COMMENT_LINES, comment_lines, file_annotations
from nyxel.model import load_series, scan_paths
from test_imaging import write_image
from test_workflow import app, window, install


def test_comment_lines_wrap_and_stop_at_a_few_lines():
    assert comment_lines("") == [] and comment_lines(None) == []
    assert comment_lines("  contrast   given\n\n") == ["Comment: contrast given"]
    lines = comment_lines("word " * 200)
    assert len(lines) == COMMENT_LINES and lines[-1].endswith(" …")
    assert all(len(line) <= 48 + len("Comment: ") for line in lines)


def test_comments_belong_to_acquired_images_only():
    ds = Dataset()
    ds.SeriesDescription = "T1"
    ds.ImageComments = "Motion in last third"
    assert file_annotations(ds)[0] == ["T1", "Comment: Motion in last third"]
    assert file_annotations(ds, reconstruction=True)[0] == ["T1"]


def test_each_image_shows_its_own_comment(window, app, tmp_path):
    uid = generate_uid()
    for i in range(3):
        extra = {"ImageComments": f"note {i}"} if i != 1 else {}
        write_image(tmp_path / f"{i}.dcm", np.full((32, 32), i), position=(0, 0, i * 2),
                    series_uid=uid, instance=i + 1, spacing=(1, 1), **extra)
    series = scan_paths([tmp_path]).series[0]
    install(window, (series, load_series(series)), app)
    view = window.views["Source"]
    for index, expected in ((0, "Comment: note 0"), (2, "Comment: note 2")):
        window.slider_changed(index)
        assert expected in view.file_information[0]
    window.slider_changed(1)
    assert not any(line.startswith("Comment:") for line in view.file_information[0])
