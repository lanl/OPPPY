#!/usr/bin/env pyton
# ---------------------------*-python-*----------------------------------------#
# file   test_interactive.py
# author mathew cleveland
# date   February 2019
# note   Copyright (C) 2019, Los Alamos National Security, LLC.
#        All rights reserved.
# -----------------------------------------------------------------------------#
import sys

sys.path.append("..")

import os
import pickle
import shutil

dir_path = os.path.dirname(os.path.realpath(__file__)) + "/"
os.chdir(dir_path)


import argparse
import os
import tempfile
import unittest
from unittest import mock

from my_test_opppy_dump_parser import my_test_opppy_dump_parser

from opppy.interactive_utils import interactive_dump_parser


class test_interactive_utils(unittest.TestCase):
  """
  This test an example interactive plotter build with the
  interactive_output_parser class

  """

  def test_help(self):
    assert os.system("python my_interactive_parser.py -h") == 0
    assert os.system("python my_interactive_parser.py tally -h") == 0
    assert os.system("python my_interactive_parser.py tally pickle -h") == 0
    assert os.system("python my_interactive_parser.py tally iplot -h") == 0
    assert os.system("python my_interactive_parser.py tally plot -h") == 0
    assert os.system("python my_interactive_parser.py output -h") == 0
    assert os.system("python my_interactive_parser.py output pickle -h") == 0
    assert os.system("python my_interactive_parser.py output iplot -h") == 0
    assert os.system("python my_interactive_parser.py output plot -h") == 0
    assert os.system("python my_interactive_parser.py dump -h") == 0
    assert os.system("python my_interactive_parser.py dump pickle -h") == 0
    assert os.system("python my_interactive_parser.py dump 1d -h") == 0
    assert os.system("python my_interactive_parser.py dump 2d -h") == 0
    assert os.system("python my_interactive_parser.py dump 3d -h") == 0
    assert os.system("python my_interactive_parser.py dump point -h") == 0
    assert os.system("python my_interactive_parser.py dump line -h") == 0

  def test_pickle_output(self):
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_dir_path = tmp_dir.name + "/"
    # This uses glob to pickle all the output data using all threads
    assert (
      os.system(
        "python my_interactive_parser.py output pickle -nt -1 -pf "
        + tmp_dir_path
        + "interactive.p -of "
        + dir_path
        + "output_example*.txt"
      )
      == 0
    )
    # This uses glob to pickle all the output data using 2 threads
    assert (
      os.system(
        "python my_interactive_parser.py output pickle -nt 2 -pf "
        + tmp_dir_path
        + "interactive.p -of "
        + dir_path
        + "output_example*.txt"
      )
      == 0
    )
    # Test no threads
    assert (
      os.system(
        "python my_interactive_parser.py output pickle -pf "
        + tmp_dir_path
        + "interactive.p -of "
        + dir_path
        + "output_example*.txt"
      )
      == 0
    )

  def test_plot_pickle(self):
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_dir_path = tmp_dir.name + "/"
    # This uses glob to pickle all the output data
    assert (
      os.system(
        "python my_interactive_parser.py output pickle -pf "
        + tmp_dir_path
        + "interactive.p -of "
        + dir_path
        + "output_example*.txt"
      )
      == 0
    )
    # This uses glob to pickle all the output data
    assert (
      os.system(
        "python my_interactive_parser.py output iplot -pf "
        + tmp_dir_path
        + "interactive.p < "
        + dir_path
        + "interactive_input.txt"
      )
      == 0
    )
    # parse and plot the output data files
    assert (
      os.system(
        "python my_interactive_parser.py output iplot -of "
        + dir_path
        + "output_example*.txt < "
        + dir_path
        + "interactive_input.txt"
      )
      == 0
    )
    # parse and plot the output data files with threads
    assert (
      os.system(
        "python my_interactive_parser.py output iplot -nt -1 -of "
        + dir_path
        + "output_example*.txt < "
        + dir_path
        + "interactive_input.txt"
      )
      == 0
    )

  def test_plot_dictionary(self):
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_dir_path = tmp_dir.name + "/"
    # This uses glob to pickle all the output data
    assert (
      os.system(
        "python my_interactive_parser.py output pickle -pf "
        + tmp_dir_path
        + "interactive.p -of "
        + dir_path
        + "output_example*.txt"
      )
      == 0
    )
    # This uses glob to pickle all the output data
    assert (
      os.system(
        "python my_interactive_parser.py output plot -pf "
        + tmp_dir_path
        + "interactive.p -dn density -x time -y mat1 -sa "
        + tmp_dir_path
        + "density_mat1.png -hp"
      )
      == 0
    )
    # parse and plot the output data files
    assert (
      os.system(
        "python my_interactive_parser.py output plot -of "
        + dir_path
        + "output_example*.txt -dn density -x time -y mat1 -sa "
        + tmp_dir_path
        + "density_mat1_pp.png -hp"
      )
      == 0
    )
    # parse and plot the output data files with threads
    assert (
      os.system(
        "python my_interactive_parser.py output plot -nt -1 -of "
        + dir_path
        + "output_example*.txt -dn density -x time -y mat1 -sa "
        + tmp_dir_path
        + "density_mat1_pp.png -hp"
      )
      == 0
    )

  def test_pickle_dumps(self):
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_dir_path = tmp_dir.name + "/"
    # This uses glob to pickle all the dump data with all threads
    assert (
      os.system(
        "python my_interactive_parser.py dump pickle -nt -1 -pf "
        + tmp_dir_path
        + "interactive_dump.p -df "
        + dir_path
        + "example_dump*.txt"
      )
      == 0
    )
    # This uses glob to pickle all the dump data with 2 threads
    assert (
      os.system(
        "python my_interactive_parser.py dump pickle -nt 2 -pf "
        + tmp_dir_path
        + "interactive_dump.p -df "
        + dir_path
        + "example_dump*.txt"
      )
      == 0
    )
    # Test serial parsing
    assert (
      os.system(
        "python my_interactive_parser.py dump pickle -pf "
        + tmp_dir_path
        + "interactive_dump.p -df "
        + dir_path
        + "example_dump*.txt"
      )
      == 0
    )

  def test_plot_dictionary_runs_parse_hooks_on_a_pickle(self):
    # the test parser's post_parse adds "post_parse_test_<ppt>" to the data. It must also be
    # added to a pickle that is plotted, using the -ppt value that pre_parse saw.
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_dir_path = tmp_dir.name + "/"
    assert (
      os.system(
        "python my_interactive_parser.py output pickle -pf "
        + tmp_dir_path
        + "interactive.p -of "
        + dir_path
        + "output_example*.txt"
      )
      == 0
    )
    plot = (
      "python my_interactive_parser.py output plot -pf "
      + tmp_dir_path
      + "interactive.p -dn post_parse_test_abc -x time -y cycle -hp -sa "
      + tmp_dir_path
      + "post_parse.png"
    )
    assert os.system(plot + " -ppt abc") == 0
    assert os.path.exists(tmp_dir_path + "post_parse.png")
    # without the option the dictionary does not exist
    assert os.system(plot + " > /dev/null 2>&1") != 0

  def test_plot_dump(self):
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_dir_path = tmp_dir.name + "/"
    # This uses glob to pickle all the dump data
    assert (
      os.system(
        "python my_interactive_parser.py dump pickle -pf "
        + tmp_dir_path
        + "interactive_dump.p -df "
        + dir_path
        + "example_dump*.txt"
      )
      == 0
    )

    # Parse and plot a 1d dump
    assert (
      os.system(
        "python my_interactive_parser.py dump 1d -dn "
        + dir_path
        + "example_dump.txt -x cell_id -y temperature"
      )
      == 0
    )

    # Parse and plot a 1d dump
    assert (
      os.system(
        "python my_interactive_parser.py dump 1d -dn "
        + dir_path
        + "example_dump.txt -x cell_id -y temperature -kw cell_id temperature"
      )
      == 0
    )

    # plot a 1d dump from a pickle file
    assert (
      os.system(
        "python my_interactive_parser.py dump 1d -dn example_dump.txt -pf "
        + tmp_dir_path
        + "interactive_dump.p -x cell_id -y temperature"
      )
      == 0
    )

    # Parse and plot a 2d dump
    assert (
      os.system(
        "python my_interactive_parser.py dump 2d -dn "
        + dir_path
        + "example_dump.txt -x cell_id -y z -d temperature"
      )
      == 0
    )

    # plot 2d dump from pickle file
    assert (
      os.system(
        "python my_interactive_parser.py dump 2d -dn example_dump.txt -pf "
        + tmp_dir_path
        + "interactive_dump.p -x cell_id -y z -d density"
      )
      == 0
    )

    # Parse and plot a 2d dump only extract key_words
    assert (
      os.system(
        "python my_interactive_parser.py dump 2d -dn "
        + dir_path
        + "example_dump.txt -x cell_id -y z -d temperature -kw temperature cell_id z -ls"
      )
      == 0
    )

    # plot slice of 3d dump from dump file
    assert (
      os.system(
        "python my_interactive_parser.py dump 3d -dn "
        + dir_path
        + "example_dump.txt -x z -y y -z x -zs 5.0 -d temperature -ls"
      )
      == 0
    )

    # plot slice of 3d dump from pickle file
    assert (
      os.system(
        "python my_interactive_parser.py dump 3d -dn example_dump.txt -pf "
        + tmp_dir_path
        + "interactive_dump.p -x z -y y -z x -zs 5.0 -d temperature"
      )
      == 0
    )

  def test_dump_series(self):
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_dir_path = tmp_dir.name + "/"
    # This uses glob to pickle all the dump data
    assert (
      os.system(
        "python my_interactive_parser.py dump pickle -pf "
        + tmp_dir_path
        + "interactive_dump.p -df "
        + dir_path
        + "example_dump*.txt"
      )
      == 0
    )

    # Parse and plot a point series
    assert (
      os.system(
        "python my_interactive_parser.py dump point -df "
        + dir_path
        + "example_dump*.txt -df "
        + dir_path
        + "example_dump*.txt -dk x -p 5 -s time -d temperature -sy 10.0 -sy 1.0"
      )
      == 0
    )

    # Parse and plot a point series with threads
    assert (
      os.system(
        "python my_interactive_parser.py dump point -nt -1 -df "
        + dir_path
        + "example_dump*.txt -df "
        + dir_path
        + "example_dump*.txt -dk x -p 5 -s time -d temperature -sy 10.0 -sy 1.0"
      )
      == 0
    )

    # test individual scale x
    assert (
      os.system(
        "python my_interactive_parser.py dump point -df "
        + dir_path
        + "example_dump*.txt -df "
        + dir_path
        + "example_dump*.txt -dk x -p 5 -s time -d temperature -sx 10.0 -sx 1.0"
      )
      == 0
    )

    # test scale all x
    assert (
      os.system(
        "python my_interactive_parser.py dump point -df "
        + dir_path
        + "example_dump*.txt -df "
        + dir_path
        + "example_dump*.txt -dk x -p 5 -s time -d temperature -sx 10.0"
      )
      == 0
    )

    # test scale all y
    assert (
      os.system(
        "python my_interactive_parser.py dump point -df "
        + dir_path
        + "example_dump*.txt -df "
        + dir_path
        + "example_dump*.txt -dk x -p 5 -s time -d temperature -sy 10.0"
      )
      == 0
    )

    # plot a point series from a pickled dump
    assert (
      os.system(
        "python my_interactive_parser.py dump point -pf "
        + tmp_dir_path
        + "interactive_dump.p "
        + tmp_dir_path
        + "interactive_dump.p -dk x -p 5 -s time -d temperature"
      )
      == 0
    )

    # plot a line series from a pickled dump
    assert (
      os.system(
        "python my_interactive_parser.py dump line -pf "
        + tmp_dir_path
        + "interactive_dump.p "
        + tmp_dir_path
        + "interactive_dump.p -dk x -p0 1 -p1 5 -s time -d temperature"
      )
      == 0
    )

    # plot a contour series from a pickled dump
    assert (
      os.system(
        "python my_interactive_parser.py dump contour -pf "
        + tmp_dir_path
        + "interactive_dump.p -dk x y -s time -d temperature -np 5 -ls"
      )
      == 0
    )

    # plot a contour series slice from a 3d pickled dump
    assert (
      os.system(
        "python my_interactive_parser.py dump contour -pf "
        + tmp_dir_path
        + "interactive_dump.p -dk z y x -zs 5 -s time -d temperature -ls"
      )
      == 0
    )

  def test_dump_commands_run_parse_hooks(self):
    # The test dump parser's pre_parse saves the -ppt option and post_parse adds
    # "post_parse_test_<ppt>" (a copy of the temperature) to each dump when it is given.
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_dir_path = tmp_dir.name + "/"
    dumps = dir_path + "example_dump*.txt"
    base = "python my_interactive_parser.py dump "
    pickle_name = tmp_dir_path + "hooks.p"

    def read_pickle(name):
      with open(name, "rb") as pickle_file:
        return pickle.load(pickle_file)

    # pickling post parses the dumps that it adds
    assert os.system(base + "pickle -pf " + pickle_name + " -ppt abc -df " + dumps) == 0
    pickled = read_pickle(pickle_name)
    dump_names = [name for name in pickled if name != "version"]
    assert len(dump_names) > 1
    for name in dump_names:
      assert ("post_parse_test_abc" in pickled[name]) == ("temperature" in pickled[name])
    # dumps that are already in the pickle are not post parsed again
    assert (
      os.system(
        base + "pickle -pf " + pickle_name + " -ppt def -df " + dir_path + "example_dump.txt"
      )
      == 0
    )
    pickled = read_pickle(pickle_name)
    assert "post_parse_test_def" in pickled["example_dump.txt"]
    assert "post_parse_test_def" not in pickled["example_dump2.txt"]

    # Each plot command must run the hooks for the dump files and for the pickle. The data
    # name only exists after post_parse (the pickle was made without it) and so the plot works
    # with -ppt and fails without it.
    key = "post_parse_test_new"
    plots = {
      "dump files": {
        "1d": "1d -dn " + dir_path + "example_dump.txt -x cell_id -y " + key + " -hp",
        "point": "point -df " + dumps + " -df " + dumps + " -dk x -p 5 -s time -d " + key,
        "line": "line -df " + dumps + " -df " + dumps + " -dk x -p0 1 -p1 5 -s time -d " + key,
        "contour": "contour -df " + dumps + " -dk x y -s time -d " + key + " -np 5 -ls",
      },
      "pickle": {
        "1d": "1d -dn example_dump.txt -pf " + pickle_name + " -x cell_id -y " + key + " -hp",
        "point": "point -pf " + pickle_name + " " + pickle_name + " -dk x -p 5 -s time -d " + key,
        "line": "line -pf "
        + pickle_name
        + " "
        + pickle_name
        + " -dk x -p0 1 -p1 5 -s time -d "
        + key,
        "contour": "contour -pf " + pickle_name + " -dk x y -s time -d " + key + " -np 5 -ls",
      },
    }
    quiet = " > /dev/null 2>&1"
    for source, commands in plots.items():
      for command, line in commands.items():
        assert os.system(base + line + " -ppt new" + quiet) == 0, (source, command)
        assert os.system(base + line + quiet) != 0, (source, command)

  def test_dump_commands_run_parse_hooks_for_case_files(self):
    # A case file lists dump files. Every command that reads one must run the hooks too.
    tmp_dir = tempfile.TemporaryDirectory()
    case_file = tmp_dir.name + "/dumps.case"
    names = ["example_dump.txt", "example_dump2.txt", "example_dump3.txt"]
    for name in names:
      shutil.copy(dir_path + name, tmp_dir.name)
    with open(case_file, "w") as case:
      case.write("\n".join(names) + "\n")
    key = "post_parse_test_new"
    base = "python my_interactive_parser.py dump "
    commands = {
      "1d": "1d -cf " + case_file + " -dn " + names[0] + " -x cell_id -y " + key + " -hp",
      "point": "point -cf " + case_file + " -dk x -p 5 -s time -d " + key,
      "line": "line -cf " + case_file + " -dk x -p0 1 -p1 5 -s time -d " + key,
      "contour": "contour -cf " + case_file + " -dk x y -s time -d " + key + " -np 5 -ls",
    }
    quiet = " > /dev/null 2>&1"
    for command, line in commands.items():
      assert os.system(base + line + " -ppt new" + quiet) == 0, command
      assert os.system(base + line + quiet) != 0, command
    # the pickle command post parses the dumps from a case file
    pickle_name = tmp_dir.name + "/case.p"
    assert os.system(base + "pickle -pf " + pickle_name + " -cf " + case_file + " -ppt abc") == 0
    with open(pickle_name, "rb") as pickle_file:
      pickled = pickle.load(pickle_file)
    for name in names:
      assert ("post_parse_test_abc" in pickled[name]) == ("temperature" in pickled[name])
    assert "post_parse_test_abc" in pickled[names[0]]

  def test_series_point_passes_the_interpolation_method_for_every_source(self):
    # a pickle used to be extracted with the default method whatever -im said
    tmp_dir = tempfile.TemporaryDirectory()
    pickle_name = tmp_dir.name + "/dumps.p"
    base = "python my_interactive_parser.py dump "
    assert (
      os.system(base + "pickle -pf " + pickle_name + " -df " + dir_path + "example_dump*.txt") == 0
    )
    parser = interactive_dump_parser(my_test_opppy_dump_parser(), argparse.ArgumentParser())
    args = argparse.Namespace(
      dump_files=None,
      pickle_files=[pickle_name],
      case_files=None,
      key_words=None,
      series_key="time",
      data_key="temperature",
      dimension_keys=["x"],
      point=[5],
      interpolation_method="linear",
      pre_parser_test=None,
    )
    with (
      mock.patch("opppy.interactive_utils.extract_series_point", return_value=({}, {})) as extract,
      mock.patch.object(parser.ploter_1d, "plot_1d"),
    ):
      parser.plot_series_point(args)
    assert extract.call_args.args[-1] == "linear"

  def test_pickle_tally(self):
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_dir_path = tmp_dir.name + "/"
    # This uses glob to pickle all the output data with threads
    assert (
      os.system(
        "python my_interactive_parser.py tally pickle -nt -1 -pf "
        + tmp_dir_path
        + "interactive_tally.p -tf "
        + dir_path
        + "example_tally*.txt"
      )
      == 0
    )
    # This uses glob to pickle all the output data with 2 threads
    assert (
      os.system(
        "python my_interactive_parser.py tally pickle -nt 2 -pf "
        + tmp_dir_path
        + "interactive_tally.p -tf "
        + dir_path
        + "example_tally*.txt"
      )
      == 0
    )
    # Test Serial parsing
    assert (
      os.system(
        "python my_interactive_parser.py tally pickle -pf "
        + tmp_dir_path
        + "interactive_tally.p -tf "
        + dir_path
        + "example_tally*.txt"
      )
      == 0
    )

  def test_plot_tally(self):
    tmp_dir = tempfile.TemporaryDirectory()
    tmp_dir_path = tmp_dir.name + "/"
    # This uses glob to pickle all the output data
    assert (
      os.system(
        "python my_interactive_parser.py tally pickle -pf "
        + tmp_dir_path
        + "interactive_tally.p -tf "
        + dir_path
        + "example_tally*.txt"
      )
      == 0
    )
    # This uses glob to pickle all the output data
    assert (
      os.system(
        "python my_interactive_parser.py tally iplot -pf "
        + tmp_dir_path
        + "interactive_tally.p < "
        + dir_path
        + "interactive_tally_input.txt"
      )
      == 0
    )
    # parse and plot the output data files
    assert (
      os.system(
        "python my_interactive_parser.py tally iplot -tf "
        + dir_path
        + "example_tally*.txt < "
        + dir_path
        + "interactive_tally_input.txt"
      )
      == 0
    )
    # parse and plot the output data files with threads
    assert (
      os.system(
        "python my_interactive_parser.py tally iplot -nt -1 -tf "
        + dir_path
        + "example_tally*.txt < "
        + dir_path
        + "interactive_tally_input.txt"
      )
      == 0
    )
    # parse and plot the output data files
    assert (
      os.system(
        "python my_interactive_parser.py tally plot -tf "
        + dir_path
        + "example_tally*.txt -sk cycle -dn cool_counts -x bins -xlab 'bin [#]'  -y odd_counts  -ylab 'Counts [#]'"
      )
      == 0
    )
    assert (
      os.system(
        "python my_interactive_parser.py tally plot -tf "
        + dir_path
        + "example_tally*.txt -sk cycle -dn cool_counts -x cycle -xlab 'Cycle [#]'  -y odd_counts.0  -ylab 'Counts[0] [#]'"
      )
      == 0
    )
    assert (
      os.system(
        "python my_interactive_parser.py tally plot -pf "
        + tmp_dir_path
        + "interactive_tally.p -sk time -sv 5.0 -dn cool_counts -x bins -xlab 'bin [#]'  -y even_counts  -ylab 'Counts [#]'"
      )
      == 0
    )
    # parse and plot the output data files with threads
    assert (
      os.system(
        "python my_interactive_parser.py tally plot -nt -1 -tf "
        + dir_path
        + "example_tally*.txt -sk cycle -dn cool_counts -x bins -xlab 'bin [#]'  -y odd_counts  -ylab 'Counts [#]'"
      )
      == 0
    )
    # test scaling and log axis
    assert (
      os.system(
        "python my_interactive_parser.py tally plot -tf "
        + dir_path
        + "example_tally*.txt -tf "
        + dir_path
        + "example_tally*.txt -sk cycle -dn cool_counts -x bins -xlab 'bin [#]'  -y odd_counts  -ylab 'Counts  [#]' -lx -ly -sx 10 -sx 1e-3 -sy 10 -sy 1e-3 -xl 0.00001 1000 -yl 0.00001 10000"
      )
      == 0
    )
