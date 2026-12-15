#!/usr/bin/env python
# ---------------------------*-python-*----------------------------------------#
# file   test_plotting_help.py
# note   Tests for the plotting helper functions.
# -----------------------------------------------------------------------------#
import sys

sys.path.append("..")

import unittest

import numpy as np

from opppy.plotting_help import get_plot_limits, get_value_location, strip_pickle_extension


class test_plotting_help(unittest.TestCase):
  def test_single_data_set(self):
    limits = get_plot_limits([1.0, 2.0, 3.0], [[4.0, 5.0, 6.0]])
    self.assertEqual(tuple(limits), (1.0, 3.0, 4.0, 6.0))

  def test_multiple_y_series(self):
    # the y max must come from the series that actually holds it,
    # regardless of series order
    limits = get_plot_limits([0.0, 1.0], [[1.0, 10.0], [-3.0, 2.0], [0.0, 5.0]])
    self.assertEqual(tuple(limits), (0.0, 1.0, -3.0, 10.0))
    limits = get_plot_limits([0.0, 1.0], [[-3.0, 2.0], [1.0, 10.0]])
    self.assertEqual(tuple(limits), (0.0, 1.0, -3.0, 10.0))

  def test_accumulate_previous(self):
    first = get_plot_limits([1.0, 2.0], [[1.0, 2.0]])
    limits = get_plot_limits([0.0, 1.5], [[0.0, 5.0]], previous=first)
    self.assertEqual(tuple(limits), (0.0, 2.0, 0.0, 5.0))

  def test_scaling(self):
    limits = get_plot_limits([1.0, 2.0], [[1.0, 2.0]], scale_x=2.0, scale_y=10.0)
    self.assertEqual(tuple(limits), (2.0, 4.0, 10.0, 20.0))
    # a negative scale flips the ordering
    limits = get_plot_limits([1.0, 2.0], [[1.0, 2.0]], scale_x=-1.0, scale_y=-1.0)
    self.assertEqual(tuple(limits), (-2.0, -1.0, -2.0, -1.0))

  def test_scaled_accumulation(self):
    # limits from earlier data sets are already scaled and must not be re-scaled
    first = get_plot_limits([0.0, 1.0], [[0.0, 1.0]], scale_x=1.0, scale_y=1.0)
    limits = get_plot_limits([0.0, 1.0], [[0.0, 1.0]], scale_x=10.0, scale_y=100.0, previous=first)
    self.assertEqual(tuple(limits), (0.0, 10.0, 0.0, 100.0))

  def test_value_location(self):
    # one value per point
    data = np.array([1.0, 5.0, 2.0])
    self.assertEqual(
      get_value_location(data, [np.array([10.0, 20.0, 30.0]), np.array([1.0, 2.0, 3.0])]),
      (20.0, 2.0),
    )
    self.assertEqual(
      get_value_location(
        data, [np.array([10.0, 20.0, 30.0]), np.array([1.0, 2.0, 3.0])], np.argmin
      ),
      (10.0, 1.0),
    )
    # a 2D grid ordered data[y][x] with 1D axes
    grid = np.array([[1.0, 2.0, 3.0], [4.0, 9.0, 5.0]])
    self.assertEqual(
      get_value_location(grid, [np.array([10.0, 20.0, 30.0]), np.array([100.0, 200.0])]),
      (20.0, 200.0),
    )
    with self.assertRaises(ValueError):
      get_value_location(grid, [np.array([1.0, 2.0]), np.array([1.0, 2.0])])

  def test_strip_pickle_extension(self):
    self.assertEqual(strip_pickle_extension("/path/to/pulse.p"), "pulse")
    # only a trailing .p extension is removed, not any leading or trailing '.' and 'p' characters
    self.assertEqual(strip_pickle_extension("pp.p"), "pp")
    self.assertEqual(strip_pickle_extension(".pcase.pp"), ".pcase.pp")
    self.assertEqual(strip_pickle_extension("dir.p/case.txt"), "case.txt")


if __name__ == "__main__":
  unittest.main()
