#!/usr/bin/env python
# ---------------------------*-python-*----------------------------------------#
# file   test_print.py
# note   Tests for listing the contents of OPPPY pickle files.
# -----------------------------------------------------------------------------#
import argparse
import contextlib
import io
import os
import pickle
import subprocess
import sys
import tempfile
import unittest

sys.path.append("..")

dir_path = os.path.dirname(os.path.realpath(__file__)) + "/"

import numpy as np

from opppy.dump_utils import print_dump_dictionary_data, print_pickle_dumps
from opppy.errors import OPPPYDataError, OPPPYInputError
from opppy.output import print_dictionary_data, print_pickle_data
from opppy.pickle_utils import print_columns, read_pickle
from opppy.tally import print_pickle_tally, print_tally_data
from opppy.version import __version__


def capture(function, *args):
  stdout = io.StringIO()
  with contextlib.redirect_stdout(stdout):
    function(*args)
  return stdout.getvalue()


class test_print_functions(unittest.TestCase):
  def setUp(self):
    self.tmp_dir = tempfile.TemporaryDirectory()

  def tearDown(self):
    self.tmp_dir.cleanup()

  def write_pickle(self, name, data):
    pickle_name = os.path.join(self.tmp_dir.name, name)
    with open(pickle_name, "wb") as pickle_file:
      pickle.dump(data, pickle_file)
    return pickle_name

  def output_data(self):
    return {
      "version": __version__,
      "appended_files": ["output1.txt", "output2.txt"],
      "density": {"time": [1.0, 2.0, 3.0], "cycle": [1, 2, 3], "mat1": [4.0, 5.0, 6.0]},
    }

  def test_print_columns(self):
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
      print_columns(["a", "b", "c"])
    self.assertEqual(stdout.getvalue(), "     a     b\n     c\n")

  def test_read_pickle_errors(self):
    with self.assertRaisesRegex(OPPPYInputError, "was not found"):
      read_pickle(os.path.join(self.tmp_dir.name, "missing.p"))
    bad_name = os.path.join(self.tmp_dir.name, "bad.p")
    with open(bad_name, "w") as bad_file:
      bad_file.write("this is not a pickle")
    with self.assertRaisesRegex(OPPPYDataError, "could not read the pickle file"):
      read_pickle(bad_name)

  def test_print_output_pickles_from_a_list(self):
    # a list of file names (not a list of lists) lists every file
    first = self.write_pickle("first.p", self.output_data())
    second = self.write_pickle("second.p", self.output_data())
    text = capture(print_pickle_data, argparse.Namespace(pickle_files=[first, second]))
    self.assertEqual(text.count("Built with: OPPPY " + __version__), 2)
    self.assertIn("Data for  first.p", text)
    self.assertIn("Data for  second.p", text)
    self.assertIn("output1.txt\noutput2.txt\n", text)
    self.assertIn("#_of_entries =  3", text)
    self.assertIn("min_time = 1.0", text)
    self.assertIn("max_time =  3.0", text)

  def test_print_output_data_with_unusual_contents(self):
    data = {"density": {"mat1": [1.0]}, "other": 5}
    text = capture(print_dictionary_data, data)
    self.assertIn("Built with: OPPPY unknown", text)
    self.assertIn("density :\n  keys:\n     mat1\n", text)
    self.assertIn("other :\n  value =  5", text)
    # an empty time list has no range to report
    text = capture(print_dictionary_data, {"density": {"time": [], "mat1": []}})
    self.assertNotIn("#_of_entries", text)

  def test_print_tally_data(self):
    data = {
      "version": __version__,
      "appended_files": ["tally1.txt"],
      "cycle": [1, 2],
      "time": [0.5, 1.5],
      "problem_data": {
        "cycle_info_keys": ["cycle", "time"],
        "number_of_bins": 3,
        # a data dictionary named like a substring of cycle_info_keys is still listed
        "cycle": ["odd_counts", "even_counts"],
        "cool_counts": ["bins", "counts"],
      },
    }
    text = capture(print_tally_data, data)
    self.assertIn("tally1.txt\n", text)
    self.assertIn("min_cycle  =  1", text)
    self.assertIn("max_time  =  1.5", text)
    self.assertIn("problem_data keys:\n  number_of_bins\n", text)
    self.assertIn("dictionary - cool_counts\n     bins     counts\n", text)
    self.assertIn("dictionary - cycle\n     odd_counts     even_counts\n", text)
    self.assertNotIn("dictionary - cycle_info_keys", text)
    # a tally without the cycle info keys is still listed
    text = capture(print_tally_data, {"version": __version__, "problem_data": {}})
    self.assertIn("cycle_info data:", text)

  def test_print_pickle_tally_from_a_list(self):
    data = {"version": __version__, "appended_files": [], "problem_data": {}}
    first = self.write_pickle("one.p", data)
    second = self.write_pickle("two.p", data)
    text = capture(print_pickle_tally, argparse.Namespace(pickle_files=[first, second]))
    self.assertIn("Data for  one.p", text)
    self.assertIn("Data for  two.p", text)

  def test_print_dump_data(self):
    dump = {
      "time": np.array([1.0]),
      "temperature": np.array([3.1, 14.1, 4.1]),
      "xy_verts": np.zeros((3, 4, 2)) + 0.5,
      "ragged": [[1.0], [1.0, 2.0]],
      "names": ["a", "b"],
      "label": 7,
    }
    data = {"version": __version__, "example_dump.txt": dump, "example_dump2.txt": dump}
    text = capture(print_dump_dictionary_data, data)
    # the history lists the dump names, not the version
    self.assertIn("appended in the following order:\n" + "#" * 54 + "\nexample_dump.txt\n", text)
    self.assertNotIn("\nversion\n", text)
    self.assertIn("temperature : size =  3  min = 3.1  max =  14.1", text)
    self.assertIn("xy_verts : size =  3  min = 0.5  max =  0.5", text)
    self.assertIn("ragged : size =  2\n", text)
    self.assertIn("names : size =  2\n", text)
    self.assertIn("label : value =  7", text)
    self.assertNotIn("np.float64", text)

  def test_print_pickle_dumps_from_a_list(self):
    data = {"version": __version__, "dump.txt": {"x": np.array([1.0, 2.0])}}
    first = self.write_pickle("a.p", data)
    second = self.write_pickle("b.p", data)
    text = capture(print_pickle_dumps, argparse.Namespace(pickle_files=[first, second]))
    self.assertIn("Data for  a.p", text)
    self.assertIn("Data for  b.p", text)
    self.assertEqual(text.count("x : size =  2  min = 1.0  max =  2.0"), 2)


class test_print_command(unittest.TestCase):
  def setUp(self):
    self.tmp_dir = tempfile.TemporaryDirectory()

  def tearDown(self):
    self.tmp_dir.cleanup()

  def run_cli(self, *arguments):
    command = [sys.executable, "my_interactive_parser.py", *arguments]
    return subprocess.run(command, cwd=dir_path, capture_output=True, text=True)

  def pickle_and_print(self, kind, pickle_option, files, expected):
    pickle_name = os.path.join(self.tmp_dir.name, kind + ".p")
    built = self.run_cli(kind, "pickle", "-pf", pickle_name, pickle_option, *files)
    self.assertEqual(built.returncode, 0, built.stderr)
    result = self.run_cli(kind, "print", "-pf", pickle_name)
    self.assertEqual((result.returncode, result.stderr), (0, ""), result.stderr)
    self.assertIn("Data for  %s.p" % kind, result.stdout)
    for text in expected:
      self.assertIn(text, result.stdout)

  def test_print_output(self):
    self.pickle_and_print(
      "output",
      "-of",
      [dir_path + "output_example1.txt", dir_path + "output_example2.txt"],
      ["output_example1.txt\noutput_example2.txt\n", "min_time = 1.0"],
    )

  def test_print_tally(self):
    self.pickle_and_print(
      "tally",
      "-tf",
      [dir_path + "example_tally1.txt", dir_path + "example_tally2.txt"],
      ["example_tally1.txt\nexample_tally2.txt\n", "dictionary - cool_counts"],
    )

  def test_print_dump(self):
    self.pickle_and_print(
      "dump",
      "-df",
      [dir_path + "example_dump.txt", dir_path + "example_dump2.txt"],
      ["example_dump.txt :", "temperature : size =  20  min = 3.1  max =  14.1"],
    )

  def test_print_several_pickles(self):
    names = []
    for index in (1, 2):
      names.append(os.path.join(self.tmp_dir.name, "output%d.p" % index))
      self.run_cli("output", "pickle", "-pf", names[-1], "-of", dir_path + "output_example1.txt")
    result = self.run_cli("output", "print", "-pf", *names)
    self.assertEqual(result.returncode, 0, result.stderr)
    self.assertIn("Data for  output1.p", result.stdout)
    self.assertIn("Data for  output2.p", result.stdout)

  def test_print_errors(self):
    missing = os.path.join(self.tmp_dir.name, "missing.p")
    for kind in ("output", "tally", "dump"):
      result = self.run_cli(kind, "print", "-pf", missing)
      self.assertEqual(result.returncode, 1)
      self.assertEqual(result.stdout, "")
      self.assertEqual(result.stderr, "Error: the pickle file %s was not found\n" % missing)
    bad = os.path.join(self.tmp_dir.name, "bad.p")
    with open(bad, "w") as bad_file:
      bad_file.write("junk")
    result = self.run_cli("tally", "print", "-pf", bad)
    self.assertEqual(result.returncode, 1)
    self.assertIn("Error: could not read the pickle file " + bad, result.stderr)


if __name__ == "__main__":
  unittest.main()
