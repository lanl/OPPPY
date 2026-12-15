#!/usr/bin/env pyton
# ---------------------------*-python-*----------------------------------------#
# file   test_dict_plotting.py
# author mathew cleveland
# date   February 2019
# note   Copyright (C) 2019, Los Alamos National Security, LLC.
#        All rights reserved.
# -----------------------------------------------------------------------------#
import sys

sys.path.append("..")

import os

dir_path = os.path.dirname(os.path.realpath(__file__)) + "/"

import contextlib
import io
import re
import tempfile
import unittest

import matplotlib.pyplot as plt
import numpy as np

from opppy.errors import OPPPYInputError
from opppy.output import append_output_dictionary
from opppy.plot_dictionary import plot_dictionary
from opppy.version import __version__


class test_dict_plotting(unittest.TestCase):
  def test_plot_dictionary(self):
    """
    This test the append_pickle function
    """
    from my_test_opppy_parser import my_test_opppy_parser

    # initialize the parser
    opppy_parser = my_test_opppy_parser()

    # initialize a new data dictionary
    data = {}
    data["version"] = __version__

    # Append the thrid output file
    output_files = [
      dir_path + "output_example1.txt",
      dir_path + "output_example2.txt",
      dir_path + "output_example3.txt",
    ]
    # Build initial pickle
    append_output_dictionary(data, output_files, opppy_parser)

    print(data)

    ploter = plot_dictionary()
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_dir_path = tmp_dir.name + "/"
    plot_string = "-dn density -y mat1 -x time -sa " + tmp_dir_path + "test.png --hide_plot"

    # generate the plotting arguments
    args = ploter.parse_input_string(plot_string)

    # check if data is available
    print("Is data available ", ploter.is_data_available(args, data))

    # generate a plot given my plotting arguments, dictionary, and data name
    ploter.plot_dict(args, [data], ["my_test_dict"])

  def test_plot_max_and_find_max(self):
    """
    Test that the max/min y values are found and plotted at the right location
    """
    data = {"dens": {"time": np.array([0.0, 1.0, 2.0, 3.0]), "a": np.array([1.0, 5.0, 2.0, 0.5])}}
    ploter = plot_dictionary()
    args = ploter.parse_input_string("-dn dens -y a -x time -pm -fmaxy -fminy --hide_plot")
    plt.close("all")
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
      ploter.plot_dict(args, [data], ["my_test_dict"])
    lines = plt.gca().lines
    # the curve and a marker at the max
    self.assertEqual(len(lines), 2)
    np.testing.assert_allclose(lines[0].get_ydata(), [1.0, 5.0, 2.0, 0.5])
    np.testing.assert_allclose(lines[1].get_xdata(), [1.0])
    np.testing.assert_allclose(lines[1].get_ydata(), [5.0])
    self.assertEqual(lines[1].get_linestyle(), "None")
    self.assertIn("max y value  1.0 5.0", output.getvalue())
    self.assertIn("min y value  3.0 0.5", output.getvalue())
    plt.close("all")

  def test_time_and_arrival_options(self):
    """
    Test that the last time and arrival value options parse as numbers
    """
    ploter = plot_dictionary()
    args = ploter.parse_input_string("-dn dens -y a -x time -ltv 2.5 -yev 3.5")
    self.assertEqual(args.last_time_value, 2.5)
    self.assertEqual(args.y_exceeds_value, 3.5)
    data = {"dens": {"time": np.array([0.0, 1.0, 2.0, 3.0]), "a": np.array([1.0, 5.0, 2.0, 0.5])}}
    plt.close("all")
    ploter.plot_dict(
      ploter.parse_input_string("-dn dens -y a -x time -ltv 1.5 -pa -yev 3.5 --hide_plot"),
      [data],
      ["my_test_dict"],
    )
    plt.close("all")

  def test_option_count_errors(self):
    """
    Test that mismatched line names, types and colors raise an error that reports their counts
    """
    data = {"dens": {"time": np.array([0.0, 1.0]), "a": np.array([1.0, 2.0])}}
    ploter = plot_dictionary()
    base = "-dn dens -y a -x time --hide_plot "
    for option, message in (
      ("-ln n1 -ln n2", "the number of line names (2) does not match"),
      ("-lt solid -lt dashed", "the number of line types (2) does not match"),
      ("-lc red -lc blue", "the number of line colors (2) does not match"),
    ):
      args = ploter.parse_input_string(base + option)
      plt.close("all")
      with self.assertRaisesRegex(OPPPYInputError, re.escape(message)):
        ploter.plot_dict(args, [data], ["case"])
    plt.close("all")

  def test_save_data_file_name(self):
    """
    Test that only the .p extension is removed from the saved data file name
    """
    data = {"dens": {"time": np.array([0.0, 1.0]), "a": np.array([1.0, 2.0])}}
    ploter = plot_dictionary()
    with tempfile.TemporaryDirectory() as tmp_dir:
      base = os.path.join(tmp_dir, "saved")
      args = ploter.parse_input_string("-dn dens -y a -x time --hide_plot -sd " + base)
      plt.close("all")
      with contextlib.redirect_stdout(io.StringIO()):
        ploter.plot_dict(args, [data], ["/some/path/pulse.p"])
      self.assertEqual(os.listdir(tmp_dir), ["saved_pulse.dens.a.dat"])
    plt.close("all")
