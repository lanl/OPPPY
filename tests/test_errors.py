#!/usr/bin/env python
# ---------------------------*-python-*----------------------------------------#
# file   test_errors.py
# note   Tests that the library raises exceptions and keeps diagnostics optional.
# -----------------------------------------------------------------------------#
import contextlib
import io
import logging
import os
import sys
import tempfile
import unittest

sys.path.append("..")

dir_path = os.path.dirname(os.path.realpath(__file__)) + "/"

import matplotlib.pyplot as plt
import numpy as np

from opppy.dump_utils import (
  extract_series_2d,
  extract_series_2d_slice,
  extract_series_line,
  extract_series_point,
)
from opppy.errors import OPPPYDataError, OPPPYInputError, OPPPYVersionError
from opppy.output import append_cycle_data as append_output_cycle_data
from opppy.output import append_output_dictionary, extract_cycle_data
from opppy.plot_dictionary import plot_dictionary
from opppy.progress import progress
from opppy.tally import append_tally_data, append_tally_dictionary
from opppy.version import __version__


class test_library_errors(unittest.TestCase):
  def test_version_errors(self):
    from my_test_opppy_parser import my_test_opppy_parser

    parser = my_test_opppy_parser()
    for append in (append_output_dictionary, append_tally_dictionary):
      with self.assertRaisesRegex(OPPPYVersionError, "has no version"):
        append({}, [], parser)
      with self.assertRaisesRegex(OPPPYVersionError, "was built with version 0.0.0"):
        append({"version": "0.0.0"}, [], parser)

  def test_cycle_info_errors(self):
    for append in (append_output_cycle_data, append_tally_data):
      with self.assertRaisesRegex(OPPPYDataError, "No cycle info was found"):
        append({"data": {}}, {"version": __version__}, "cycle")
      with self.assertRaisesRegex(OPPPYDataError, "sort key 'time'"):
        append({"cycle_info": {"cycle": 1}}, {"version": __version__}, "time")

  def test_problem_data_errors(self):
    for append in (append_output_cycle_data, append_tally_data):

      def cycle(problem_data):
        return {"cycle_info": {"cycle": 2}, "problem_data": problem_data}

      def data(problem_data):
        return {"version": __version__, "problem_data": problem_data}

      with self.assertRaisesRegex(OPPPYDataError, r"previous_problem_data\[a\] = 1"):
        append(cycle({"a": 2}), data({"a": 1}), "cycle")
      with self.assertRaisesRegex(OPPPYDataError, r"len\(previous_problem_data\[a\]\) = 2"):
        append(cycle({"a": [1, 2, 3]}), data({"a": [1, 2]}), "cycle")
      with self.assertRaisesRegex(OPPPYDataError, r"previous_problem_data\[a\]\[1\] = 2"):
        append(cycle({"a": [1, 3]}), data({"a": [1, 2]}), "cycle")

  def test_extract_cycle_data_errors(self):
    from my_test_opppy_parser import my_test_opppy_parser

    with self.assertRaisesRegex(OPPPYInputError, "must be a str, not int"):
      extract_cycle_data(5, my_test_opppy_parser())
    with self.assertRaisesRegex(OPPPYInputError, "parse_cycle_string"):
      extract_cycle_data("cycle", object())

  def test_series_errors(self):
    data = [{"time": np.array([1.0]), "x": np.array([1.0, 2.0]), "v": np.array([1.0, 2.0])}]
    with self.assertRaisesRegex(OPPPYInputError, "point_values"):
      extract_series_point(data, "time", "v", ["x"], [1.0, 2.0])
    with self.assertRaisesRegex(OPPPYInputError, "point0_values"):
      extract_series_line(data, "time", "v", ["x"], [1.0, 2.0], [1.0])
    with self.assertRaisesRegex(OPPPYInputError, "point1_values"):
      extract_series_line(data, "time", "v", ["x"], [1.0], [1.0, 2.0])
    with self.assertRaisesRegex(OPPPYInputError, "2D series"):
      extract_series_2d(data, "time", "v", ["x"])
    with self.assertRaisesRegex(OPPPYInputError, "3D slice"):
      extract_series_2d_slice(data, "time", "v", ["x", "y"], 1.0)
    data[0]["time"] = np.array([1.0, 2.0])
    with self.assertRaisesRegex(OPPPYDataError, "series_key 'time'"):
      extract_series_2d_slice(data, "time", "v", ["x", "y", "z"], 1.0)


class test_optional_diagnostics(unittest.TestCase):
  def append(self, append, files):
    from my_test_opppy_parser import my_test_opppy_parser

    stdout = io.StringIO()
    stderr = io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
      append({"version": __version__}, files, my_test_opppy_parser())
    return stdout.getvalue(), stderr.getvalue()

  def test_nothing_is_printed_by_default(self):
    files = [dir_path + "output_example%d.txt" % i for i in (1, 2, 3)]
    stdout, stderr = self.append(append_output_dictionary, files)
    self.assertEqual((stdout, stderr), ("", ""))

  def test_info_diagnostics(self):
    files = [dir_path + "output_example%d.txt" % i for i in (1, 2, 3)]
    with self.assertLogs("opppy", level=logging.INFO) as logs:
      stdout, _ = self.append(append_output_dictionary, files)
    self.assertIn("INFO:opppy:Number of files to be read: 3", logs.output)
    # the dictionary summary is also shown when the diagnostics are on
    self.assertIn("APPEND FILE HISTORY", stdout)

  def test_progress_is_optional(self):
    stderr = io.StringIO()
    with contextlib.redirect_stderr(stderr):
      progress(1, 2, "of files read")
    self.assertEqual(stderr.getvalue(), "")
    with self.assertLogs("opppy", level=logging.INFO):
      logging.getLogger("opppy").info("enable info")
      with contextlib.redirect_stderr(stderr):
        progress(2, 2, "of files read")
    self.assertIn("100.0% ...of files read", stderr.getvalue())


class test_plot_diagnostics(unittest.TestCase):
  def setUp(self):
    self.data = {"dens": {"time": np.array([0.0, 1.0, 2.0]), "a": np.array([1.0, 5.0, 2.0])}}
    self.ploter = plot_dictionary()
    plt.close("all")

  def tearDown(self):
    plt.close("all")

  def plot(self, options, names=("case",)):
    args = self.ploter.parse_input_string("-dn dens -y a -x time --hide_plot " + options)
    stdout = io.StringIO()
    stderr = io.StringIO()
    with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
      self.ploter.plot_dict(args, [self.data], list(names))
    return stdout.getvalue(), stderr.getvalue()

  def test_notices_are_optional(self):
    with tempfile.TemporaryDirectory() as tmp_dir:
      options = "-sd %s/saved -sa %s/plot.png" % (tmp_dir, tmp_dir)
      self.assertEqual(self.plot(options), ("", ""))
      with self.assertLogs("opppy", level=logging.INFO) as logs:
        self.plot(options)
      messages = "\n".join(logs.output)
      self.assertIn("data saved as -- %s/saved_case.dens.a.dat" % tmp_dir, messages)
      self.assertIn("Plot saved as -- %s/plot.png" % tmp_dir, messages)

  def test_arrival_warning(self):
    with self.assertLogs("opppy", level=logging.WARNING) as logs:
      self.plot("-pa -yev 100.0")
    self.assertIn("y never exceeds y_exceeds_value=100.0", logs.output[0])

  def test_data_name_count_error(self):
    with self.assertRaisesRegex(OPPPYInputError, r"dictionaries \(1\).*data names \(2\)"):
      self.plot("", names=("one", "two"))


if __name__ == "__main__":
  unittest.main()
