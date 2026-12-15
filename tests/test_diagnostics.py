#!/usr/bin/env python
# ---------------------------*-python-*----------------------------------------#
# file   test_diagnostics.py
# note   Tests for the OPPPY diagnostics and error reporting.
# -----------------------------------------------------------------------------#
import argparse
import contextlib
import io
import sys
import unittest

sys.path.append("..")

from opppy.diagnostics import add_verbosity_options, logger, set_verbosity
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
    self.assertEqual((args.verbose, args.quiet), (0, False))
    args = parser.parse_args(["-vb", "-vb"])
    self.assertEqual((args.verbose, args.quiet), (2, False))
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
    self.assertEqual(stderr.getvalue(), "INFO: working\n")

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


if __name__ == "__main__":
  unittest.main()
