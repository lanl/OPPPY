#!/usr/bin/env python
# ---------------------------*-python-*----------------------------------------#
# file   test_diagnostics.py
# note   Tests for the OPPPY diagnostics and error reporting.
# -----------------------------------------------------------------------------#
import argparse
import contextlib
import io
import logging
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.append("..")

from opppy.diagnostics import (
  add_verbosity_options,
  ask,
  configure,
  info_enabled,
  logger,
  set_log_file,
  set_verbosity,
)
from opppy.errors import OPPPYDataError, OPPPYError, OPPPYInputError, cli_command


class test_diagnostics(unittest.TestCase):
  def tearDown(self):
    set_verbosity()

  def show_messages(self, **verbosity):
    set_verbosity(**verbosity)
    stderr = io.StringIO()
    with contextlib.redirect_stderr(stderr):
      logger.debug("debug message")
      logger.info("info message")
      logger.warning("warning message")
      logger.error("error message")
    return stderr.getvalue()

  def test_verbosity_levels(self):
    quiet = self.show_messages(quiet=True)
    self.assertEqual(quiet, "ERROR: error message\n")
    default = self.show_messages()
    self.assertEqual(default, "WARNING: warning message\nERROR: error message\n")
    verbose = self.show_messages(verbose=1)
    self.assertIn("INFO: info message\n", verbose)
    self.assertNotIn("debug message", verbose)
    debug = self.show_messages(verbose=2)
    self.assertIn("DEBUG: debug message\n", debug)
    # quiet wins over verbose
    self.assertEqual(self.show_messages(verbose=2, quiet=True), "ERROR: error message\n")

  def test_nothing_is_printed_to_stdout(self):
    stdout = io.StringIO()
    with contextlib.redirect_stdout(stdout):
      self.show_messages(verbose=2)
    self.assertEqual(stdout.getvalue(), "")

  def test_verbosity_options(self):
    parser = argparse.ArgumentParser()
    add_verbosity_options(parser)
    args = parser.parse_args([])
    self.assertEqual((args.verbose, args.quiet), (None, None))
    args = parser.parse_args(["-vb", "-vb"])
    self.assertEqual((args.verbose, args.quiet), (2, None))
    args = parser.parse_args(["--verbose", "--quiet"])
    self.assertEqual((args.verbose, args.quiet), (1, True))

  def test_error_hierarchy(self):
    self.assertTrue(issubclass(OPPPYInputError, OPPPYError))
    self.assertTrue(issubclass(OPPPYInputError, ValueError))
    self.assertTrue(issubclass(OPPPYDataError, ValueError))

  def test_cli_command(self):
    parser = argparse.ArgumentParser()
    add_verbosity_options(parser)

    @cli_command
    def succeed(args):
      logger.info("working")
      return "done"

    @cli_command
    def fail(args):
      raise OPPPYInputError("bad option")

    stderr = io.StringIO()
    with contextlib.redirect_stderr(stderr):
      self.assertEqual(succeed(parser.parse_args(["-vb"])), "done")
    # the version and command line are also reported with the informational messages
    self.assertIn("INFO: OPPPY version", stderr.getvalue())
    self.assertIn("INFO: command line: ", stderr.getvalue())
    self.assertTrue(stderr.getvalue().endswith("INFO: working\n"))

    stderr = io.StringIO()
    with contextlib.redirect_stderr(stderr), self.assertRaises(SystemExit) as context:
      fail(parser.parse_args([]))
    self.assertEqual(context.exception.code, 1)
    self.assertEqual(stderr.getvalue(), "Error: bad option\n")

  def test_other_exceptions_are_not_hidden(self):
    @cli_command
    def broken(args):
      raise KeyError("bug")

    with self.assertRaises(KeyError):
      broken(argparse.Namespace())


class test_log_file(unittest.TestCase):
  def setUp(self):
    self.tmp_dir = tempfile.TemporaryDirectory()
    self.log_name = os.path.join(self.tmp_dir.name, "session.log")

  def tearDown(self):
    # remove the log file handler so it does not leak into the other tests
    for handler in list(logger.handlers):
      if isinstance(handler, logging.FileHandler):
        logger.removeHandler(handler)
        handler.close()
    import opppy.diagnostics

    opppy.diagnostics._file_handler = None
    set_verbosity()
    self.tmp_dir.cleanup()

  def read_log(self):
    with open(self.log_name) as log_file:
      return log_file.read()

  def test_log_file_records_more_than_the_screen(self):
    set_verbosity()
    set_log_file(self.log_name)
    stderr = io.StringIO()
    with contextlib.redirect_stderr(stderr):
      logger.debug("debug message")
      logger.info("info message")
      logger.warning("warning message")
    # the screen is not changed
    self.assertEqual(stderr.getvalue(), "WARNING: warning message\n")
    self.assertFalse(info_enabled())
    log = self.read_log()
    for level, message in (
      ("DEBUG", "debug message"),
      ("INFO", "info message"),
      ("WARNING", "warning message"),
    ):
      self.assertRegex(log, r"\d{4}-\d\d-\d\d \d\d:\d\d:\d\d,\d+ %s: %s\n" % (level, message))

  def test_log_file_is_appended(self):
    set_log_file(self.log_name)
    logger.info("first")
    set_log_file(self.log_name)
    logger.info("second")
    log = self.read_log()
    self.assertEqual(log.count("first"), 1)
    self.assertEqual(log.count("second"), 1)

  def test_log_file_does_not_enable_the_screen_diagnostics(self):
    set_verbosity(verbose=1)
    set_log_file(self.log_name)
    self.assertTrue(info_enabled())
    set_verbosity(quiet=True)
    self.assertFalse(info_enabled())

  def test_ask_records_the_answer(self):
    set_log_file(self.log_name)
    with mock.patch("builtins.input", return_value="-hp -sa plot.png") as fake_input:
      self.assertEqual(ask("Additional options: "), "-hp -sa plot.png")
    fake_input.assert_called_once_with("Additional options: ")
    self.assertIn("INFO: prompt: Additional options: | answer: -hp -sa plot.png\n", self.read_log())

  def test_log_file_option(self):
    parser = argparse.ArgumentParser()
    add_verbosity_options(parser)
    self.assertIsNone(parser.parse_args([]).log_file)
    self.assertEqual(parser.parse_args(["-lf", "a.log"]).log_file, "a.log")
    self.assertEqual(parser.parse_args(["--log_file", "b.log"]).log_file, "b.log")


class test_environment_defaults(unittest.TestCase):
  def setUp(self):
    self.tmp_dir = tempfile.TemporaryDirectory()
    self.log_name = os.path.join(self.tmp_dir.name, "environment.log")
    self.command_log_name = os.path.join(self.tmp_dir.name, "command_line.log")
    patcher = mock.patch.dict(os.environ)
    patcher.start()
    self.addCleanup(patcher.stop)
    os.environ.pop("OPPPY_VERBOSITY", None)
    os.environ.pop("OPPPY_LOG_FILE", None)

  def tearDown(self):
    for handler in list(logger.handlers):
      if isinstance(handler, logging.FileHandler):
        logger.removeHandler(handler)
        handler.close()
    import opppy.diagnostics

    opppy.diagnostics._file_handler = None
    set_verbosity()
    self.tmp_dir.cleanup()

  def messages(self, *options, **keywords):
    configure(*options, **keywords)
    stderr = io.StringIO()
    with contextlib.redirect_stderr(stderr):
      logger.debug("debug message")
      logger.info("info message")
      logger.warning("warning message")
      logger.error("error message")
    return [line.split(": ")[1] for line in stderr.getvalue().splitlines()]

  def test_default_without_environment(self):
    self.assertEqual(self.messages(), ["warning message", "error message"])

  def test_verbosity_from_environment(self):
    for value, shown in (
      ("quiet", ["error message"]),
      ("error", ["error message"]),
      ("warning", ["warning message", "error message"]),
      ("INFO", ["info message", "warning message", "error message"]),
      (" verbose ", ["info message", "warning message", "error message"]),
      ("debug", ["debug message", "info message", "warning message", "error message"]),
    ):
      os.environ["OPPPY_VERBOSITY"] = value
      self.assertEqual(self.messages(), shown, value)
    os.environ["OPPPY_VERBOSITY"] = "info"
    self.assertTrue(info_enabled())

  def test_command_line_overrides_the_environment(self):
    os.environ["OPPPY_VERBOSITY"] = "debug"
    self.assertEqual(self.messages(quiet=True), ["error message"])
    self.assertEqual(self.messages(verbose=1), ["info message", "warning message", "error message"])
    os.environ["OPPPY_VERBOSITY"] = "quiet"
    self.assertEqual(
      self.messages(verbose=2),
      ["debug message", "info message", "warning message", "error message"],
    )

  def test_invalid_verbosity_is_reported(self):
    os.environ["OPPPY_VERBOSITY"] = "loud"
    stderr = io.StringIO()
    with contextlib.redirect_stderr(stderr):
      configure()
    self.assertEqual(
      stderr.getvalue(),
      "WARNING: ignoring OPPPY_VERBOSITY=loud (use quiet, warning, info, or debug)\n",
    )
    self.assertEqual(self.messages(), ["warning message", "error message"])

  def test_log_file_from_environment(self):
    os.environ["OPPPY_LOG_FILE"] = self.log_name
    configure()
    logger.info("recorded in the environment file")
    with open(self.log_name) as log_file:
      self.assertIn("recorded in the environment file", log_file.read())

  def test_log_file_option_overrides_the_environment(self):
    os.environ["OPPPY_LOG_FILE"] = self.log_name
    configure(log_file=self.command_log_name)
    logger.info("recorded in the command line file")
    with open(self.command_log_name) as log_file:
      self.assertIn("recorded in the command line file", log_file.read())
    self.assertFalse(os.path.exists(self.log_name))


if __name__ == "__main__":
  unittest.main()
