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

  def run_cli(self, *options, environment=None):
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
    # do not let the environment of the person running the tests change the defaults
    env = {k: v for k, v in os.environ.items() if not k.startswith("OPPPY_")}
    env.update(environment or {})
    return subprocess.run(command, cwd=dir_path, capture_output=True, text=True, env=env)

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

  def test_log_file(self):
    log_name = os.path.join(self.tmp_dir.name, "session.log")
    result = self.run_cli("-lf", log_name)
    # the screen is still quiet, but the log file has the details
    self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))
    with open(log_name) as log_file:
      log = log_file.read()
    self.assertIn("INFO: OPPPY version " + __version__, log)
    self.assertIn("INFO: working directory: " + os.path.realpath(dir_path.rstrip("/")), log)
    self.assertIn("INFO: command line: my_interactive_parser.py output pickle", log)
    self.assertIn("-lf " + log_name, log)
    self.assertIn("INFO: Number of files to be read: 3", log)
    self.assertIn("DEBUG: pre_parse hook works: None", log)

  def test_interactive_session_is_recorded(self):
    log_name = os.path.join(self.tmp_dir.name, "session.log")
    plot_name = os.path.join(self.tmp_dir.name, "plot.png")
    command = [
      sys.executable,
      "my_interactive_parser.py",
      "output",
      "iplot",
      "-of",
      *self.output_files,
      "-lf",
      log_name,
    ]
    # choose the first plot and the first variable, save the figure, and quit
    answers = "1\n1\n-hp -sa %s\n-q\n" % plot_name
    result = subprocess.run(
      command,
      cwd=dir_path,
      input=answers,
      capture_output=True,
      text=True,
      env={**os.environ, "MPLBACKEND": "Agg"},
    )
    self.assertEqual(result.returncode, 0, result.stderr)
    self.assertTrue(os.path.isfile(plot_name))
    with open(log_name) as log_file:
      log = log_file.read().splitlines()
    answers_logged = [line.split(" | answer: ")[1] for line in log if " | answer: " in line]
    self.assertEqual(answers_logged, ["1", "1", "-hp -sa " + plot_name, "-q"])
    self.assertIn(
      "INFO: prompt: Additional options (-h for list and -q to quit): | answer: -q", log[-1]
    )

  def test_verbosity_from_environment(self):
    result = self.run_cli(environment={"OPPPY_VERBOSITY": "info"})
    self.assertEqual(result.returncode, 0)
    self.assertIn("INFO: Number of files to be read: 3", result.stderr)
    # the command line takes precedence over the environment
    result = self.run_cli("-qt", environment={"OPPPY_VERBOSITY": "info"})
    self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))
    result = self.run_cli("-vb", "-vb", environment={"OPPPY_VERBOSITY": "quiet"})
    self.assertIn("DEBUG: pre_parse hook works: None", result.stderr)

  def test_log_file_from_environment(self):
    environment_log = os.path.join(self.tmp_dir.name, "environment.log")
    result = self.run_cli(environment={"OPPPY_LOG_FILE": environment_log})
    self.assertEqual((result.returncode, result.stdout, result.stderr), (0, "", ""))
    with open(environment_log) as log_file:
      self.assertIn("INFO: command line: my_interactive_parser.py output pickle", log_file.read())
    # -lf takes precedence over the environment
    option_log = os.path.join(self.tmp_dir.name, "option.log")
    os.remove(environment_log)
    self.run_cli("-lf", option_log, environment={"OPPPY_LOG_FILE": environment_log})
    self.assertTrue(os.path.isfile(option_log))
    self.assertFalse(os.path.exists(environment_log))


if __name__ == "__main__":
  unittest.main()
