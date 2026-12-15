#!/usr/bin/env python
# ---------------------------*-python-*----------------------------------------#
# file   test_pickle_parse_hooks.py
# note   Tests of the pre_parse and post_parse calls on output and tally pickles
# -----------------------------------------------------------------------------#
import argparse
import os
import pickle
import sys
import tempfile
import unittest

sys.path.append("..")

from opppy.interactive_utils import interactive_output_parser, interactive_tally_parser


class parser_with_hooks:
  def __init__(self):
    self.pre_parse_calls = 0
    self.scale = None

  def pre_parse(self, args):
    self.pre_parse_calls += 1
    self.scale = args.scale

  def post_parse(self, args, data):
    data["scaled"] = [self.scale * value for value in data["values"]]


class parser_without_hooks:
  pass


class pickle_parse_tests:
  """
  Tests shared by the interactive parser types. A subclass defines load(opppy_parser), which
  loads self.args.pickle_files with that parser type and returns the list of dictionaries.
  """

  def setUp(self):
    self.directory = tempfile.TemporaryDirectory()
    self.addCleanup(self.directory.cleanup)
    self.files = []
    for name, values in (("run1.p", [1, 2]), ("run2.p", [3])):
      file_name = os.path.join(self.directory.name, name)
      with open(file_name, "wb") as pickle_file:
        pickle.dump({"values": values}, pickle_file)
      self.files.append(file_name)
    self.args = argparse.Namespace(pickle_files=self.files, scale=10)

  def test_pre_and_post_parse_are_applied(self):
    opppy_parser = parser_with_hooks()
    dictionaries = self.load(opppy_parser)

    # pre_parse runs once and sets what post_parse uses on every pickle
    self.assertEqual(opppy_parser.pre_parse_calls, 1)
    self.assertEqual([d["scaled"] for d in dictionaries], [[10, 20], [30]])

  def test_pickles_are_unchanged_without_the_methods(self):
    dictionaries = self.load(parser_without_hooks())

    self.assertEqual(dictionaries, [{"values": [1, 2]}, {"values": [3]}])


class test_tally_pickle_parse(pickle_parse_tests, unittest.TestCase):
  def load(self, opppy_parser):
    tally_parser = interactive_tally_parser(opppy_parser, "", argparse.ArgumentParser())
    dictionaries, names = tally_parser.load_tally_pickles(self.args)
    self.assertEqual(names, ["run1", "run2"])
    return dictionaries


class test_output_pickle_parse(pickle_parse_tests, unittest.TestCase):
  def load(self, opppy_parser):
    output_parser = interactive_output_parser(opppy_parser, "", argparse.ArgumentParser())
    return output_parser.load_output_pickles(self.args)


if __name__ == "__main__":
  unittest.main()
