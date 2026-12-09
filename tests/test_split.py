"""Split screen: 1 × 2, 1 × 3 and 2 × 2 panes of opened series, scrolled together or on their own."""
import time

import numpy as np
from pydicom.uid import generate_uid

from nyxel.model import load_series, scan_paths
from test_imaging import write_image
from test_workflow import app, window, study, install


def series_at(tmp_path, name, positions, value):
    folder = tmp_path / name
    folder.mkdir()
    uid = generate_uid()
    for i, z in enumerate(positions):
        write_image(folder / f"{i}.dcm", np.full((64, 80), value + i * 10), position=(0, 0, z),
                    series_uid=uid, instance=i + 1, spacing=(1, 1), SeriesDescription=name)
    return load_series(scan_paths([folder]).series[0])


def open_series(window, *volumes):
    for volume in volumes:
        window.series.append(volume.series)
    window.populate_series()


def wait_idle(window, app):
    deadline = time.monotonic() + 20
    while window.busy and time.monotonic() < deadline:
        app.processEvents()
        time.sleep(.01)
    app.processEvents()
    assert not window.busy


def choose_layout(window, app, layout):
    window.split_combo.setCurrentText(layout)
    wait_idle(window, app)


def cell(window, view):
    return window.grid.getItemPosition(window.grid.indexOf(view))[:2]


def test_layouts_place_panes_and_fill_them_with_opened_series(window, study, app, tmp_path):
    data = install(window, study, app)
    other = series_at(tmp_path, "Second", (0, 4, 8), 1000)
    open_series(window, other)
    choose_layout(window, app, "1 × 2")
    first, second, third = window.split_panes
    assert first.view.isVisible() and not second.view.isVisible() and window.split_controls.isVisible()
    assert first.uid == other.series.uid and cell(window, first.view) == (0, 1)
    np.testing.assert_array_equal(first.view.image, first.volume.source[0])
    choose_layout(window, app, "1 × 3")
    assert [cell(window, p.view) for p in (first, second)] == [(0, 1), (0, 2)]
    assert second.volume is data  # no other series left: the 2D image's own, without a second copy
    choose_layout(window, app, "2 × 2")
    assert [cell(window, p.view) for p in window.split_panes] == [(0, 1), (1, 0), (1, 1)]
    assert all(p.view.isVisible() for p in window.split_panes)
    choose_layout(window, app, "Single")
    assert not any(p.view.isVisible() for p in window.split_panes) and not window.split_controls.isVisible()
    assert window.views["Source"].title == "2D image"


def test_linked_panes_follow_patient_position(window, study, app, tmp_path):
    install(window, study, app)  # images at z = 0, 4, 8
    fine = series_at(tmp_path, "Fine", (0, 2, 4, 6, 8), 1000)
    open_series(window, fine)
    choose_layout(window, app, "1 × 2")
    pane = window.split_panes[0]
    assert window.split_link_action.isChecked() and pane.index == 0
    window.slider_changed(1)
    assert pane.index == 2 and pane.view.subtitle.startswith("3 / 5")
    window.scroll_split(pane, 2)
    assert pane.index == 4 and window.source_index == 2
    window.scroll_split(pane, 50)  # already at the end: nothing moves
    assert pane.index == 4 and window.source_index == 2


def test_independent_panes_scroll_on_their_own(window, study, app, tmp_path):
    install(window, study, app)
    other = series_at(tmp_path, "Second", (0, 4, 8), 1000)
    open_series(window, other)
    choose_layout(window, app, "1 × 2")
    pane = window.split_panes[0]
    window.split_link_checkbox.setChecked(False)
    assert not window.split_link_action.isChecked()
    assert window.settings.value("display/split_linked", type=bool) is False
    window.slider_changed(2)
    assert pane.index == 0
    pane.view.scrolled.emit(pane.view.plane, 1)
    assert pane.index == 1 and window.source_index == 2
    np.testing.assert_array_equal(pane.view.image, other.source[1])
    window.split_link_action.setChecked(True)
    assert window.split_link_checkbox.isChecked()


def test_the_same_series_in_two_panes_keeps_its_offset(window, study, app, tmp_path):
    data = install(window, study, app)
    other = series_at(tmp_path, "Second", (0, 4, 8), 1000)
    open_series(window, other)
    choose_layout(window, app, "2 × 2")
    beside, below, _ = window.split_panes
    assert below.volume is data
    window.split_link_action.setChecked(False)
    window.scroll_split(below, 1)
    window.split_link_action.setChecked(True)
    window.slider_changed(1)
    assert below.index == 2  # same series: by image number, offset kept
    assert beside.index == 1  # another series: by patient position


def test_pane_choice_window_and_tools_are_its_own(window, study, app, tmp_path):
    data = install(window, study, app)
    other = series_at(tmp_path, "Second", (0, 4, 8), 1000)
    open_series(window, other)
    choose_layout(window, app, "1 × 2")
    pane = window.split_panes[0]
    window.change_split_window(pane, 50, 1010)
    assert pane.view.width == 50 and window.width_spin.value() != 50
    window.select_tool("Length")
    assert pane.view.tool == "Window" and window.views["Source"].tool == "Length"
    pane.combo.setCurrentIndex(pane.combo.findData(data.series.uid))
    wait_idle(window, app)
    assert pane.volume is data and pane.view.title == data.series.title
    pane.combo.setCurrentIndex(0)
    assert pane.uid is None and pane.view.image is None


def test_comparison_and_split_screen_replace_each_other(window, study, app, tmp_path):
    install(window, study, app)
    other = series_at(tmp_path, "Second", (0, 4, 8), 1000)
    open_series(window, other)
    choose_layout(window, app, "1 × 3")
    window.set_compare(other)
    app.processEvents()
    assert window.split_layout == "Single" and window.split_combo.currentText() == "Single"
    assert window.compare_view.isVisible() and not any(p.view.isVisible() for p in window.split_panes)
    choose_layout(window, app, "1 × 2")
    assert window.compare_volume is None and not window.compare_view.isVisible()
    assert window.split_panes[0].view.isVisible()
