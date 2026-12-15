#!/usr/bin/env python
# ---------------------------*-python-*----------------------------------------#
# file   test_cli.py
# note   Tests for the diagnostics and error reporting of the command line interface.
# -----------------------------------------------------------------------------#
import os
import pickle
import subprocess
import sys
import tempfile
import unittest

dir_path = os.path.dirname(os.path.realpath(__file__)) + "/"
sys.path.append("..")

from opppy.version import __version__


class test_cli(unittest.TestCase):
  def setUp(self):
    self.tmp_dir = tempfile.TemporaryDirectory()
    self.pickle_name = os.path.join(self.tmp_dir.name, "output.p")
    self.output_files = [dir_path + "output_example%d.txt" % i for i in (1, 2, 3)]

  def tearDown(self):
    self.tmp_dir.cleanup()

  def run_cli(self, *options):
    command = [
      sys.executable,
      "my_interactive_parser.py",
      "output",
      "pickle",
      "-pf",
      self.pickle_name,
      "-of",
      *self.output_files,
      *options,
    ]
    return subprocess.run(command, cwd=dir_path, capture_output=True, text=True)

  def test_quiet_by_default(self):
    result = self.run_cli()
    self.assertEqual(result.returncode, 0)
    self.assertEqual((result.stdout, result.stderr), ("", ""))
    with open(self.pickle_name, "rb") as pickle_file:
      self.assertEqual(pickle.load(pickle_file)["version"], __version__)

  def test_verbose(self):
    result = self.run_cli("-vb")
    self.assertEqual(result.returncode, 0)
    self.assertIn("INFO: Generating a new pickle file - " + self.pickle_name, result.stderr)
    self.assertIn("INFO: Number of files to be read: 3", result.stderr)
    self.assertIn("INFO: Output Data Saved To: " + self.pickle_name, result.stderr)
    # the dictionary summary is shown on stdout
    self.assertIn("APPEND FILE HISTORY", result.stdout)
    # and the appended pickle is reported on the next run
    result = self.run_cli("-vb")
    self.assertIn(
      "INFO: Appending to the existing pickle file - " + self.pickle_name, result.stderr
    )

  def test_debug(self):
    result = self.run_cli("-vb", "-vb")
    self.assertIn("DEBUG: pre_parse hook works: None", result.stderr)

  def test_quiet(self):
    result = self.run_cli("-qt")
    self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))

  def test_version_error(self):
    with open(self.pickle_name, "wb") as pickle_file:
      pickle.dump({"version": "0.0.0"}, pickle_file)
    result = self.run_cli()
    self.assertEqual(result.returncode, 1)
    self.assertEqual(result.stdout, "")
    self.assertTrue(
      result.stderr.startswith(
        "Error: pickle file %s does not match this version of OPPPY "
        "(it was built with version 0.0.0, this is version %s)." % (self.pickle_name, __version__)
      ),
      result.stderr,
    )
    self.assertIn("Delete the old %s file and rebuild it" % self.pickle_name, result.stderr)
    # the existing pickle is left alone
    with open(self.pickle_name, "rb") as pickle_file:
      self.assertEqual(pickle.load(pickle_file), {"version": "0.0.0"})

  def test_unreadable_pickle_error(self):
    with open(self.pickle_name, "w") as pickle_file:
      pickle_file.write("this is not a pickle")
    result = self.run_cli()
    self.assertEqual(result.returncode, 1)
    self.assertIn("Error: could not read the pickle file " + self.pickle_name, result.stderr)
    # the unreadable file is not overwritten
    with open(self.pickle_name) as pickle_file:
      self.assertEqual(pickle_file.read(), "this is not a pickle")


if __name__ == "__main__":
  unittest.main()
