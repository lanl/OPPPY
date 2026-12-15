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

from opppy.interactive_utils import (
  interactive_dump_parser,
  interactive_output_parser,
  interactive_tally_parser,
)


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


class dump_parser_with_hooks:
  """
  A dump parser that records how its hooks were called. Dump files are named by their content.
  """

  def __init__(self):
    self.pre_parse_calls = 0
    self.post_parsed = []

  def pre_parse(self, args):
    self.pre_parse_calls += 1

  def post_parse(self, args, data):
    self.post_parsed.append(data["name"])
    data["post_parsed"] = data["post_parsed"] + 1 if "post_parsed" in data else 1

  def build_data_dictionary(self, filename, dump_keys=None):
    return {"name": os.path.basename(filename)}

  def append_case_dictionary(self, dump_dictionary, case_filename, dump_keys=None, dump_names=None):
    for name in ("case_dump1", "case_dump2"):
      dump_dictionary[name] = {"name": name}
    return dump_dictionary


class dump_parser_without_hooks:
  def build_data_dictionary(self, filename, dump_keys=None):
    return {"name": os.path.basename(filename)}


class test_dump_parse(unittest.TestCase):
  def setUp(self):
    self.directory = tempfile.TemporaryDirectory()
    self.addCleanup(self.directory.cleanup)
    self.pickle_name = os.path.join(self.directory.name, "dumps.p")

  def interactive_parser(self, dump_parser):
    return interactive_dump_parser(dump_parser, argparse.ArgumentParser())

  def pickle_args(self, dump_files=None, case_file=None):
    return argparse.Namespace(
      pickle_name=self.pickle_name,
      dump_files=dump_files,
      case_file=case_file,
      key_words=None,
      nthreads=0,
    )

  def read_pickle(self):
    with open(self.pickle_name, "rb") as pickle_file:
      return pickle.load(pickle_file)

  def test_post_parse_dumps_changes_each_dictionary_and_skips_other_entries(self):
    dump_parser = dump_parser_with_hooks()
    dictionaries = [{"name": "a"}, "not a dictionary", {"name": "b"}]
    result = self.interactive_parser(dump_parser).post_parse_dumps(None, dictionaries)

    self.assertIs(result, dictionaries)
    self.assertEqual(dump_parser.post_parsed, ["a", "b"])
    self.assertEqual(dictionaries[0], {"name": "a", "post_parsed": 1})

  def test_parsers_without_the_methods_are_unaffected(self):
    parser = self.interactive_parser(dump_parser_without_hooks())
    parser.pre_parse_dumps(None)
    dictionaries = [{"name": "a"}]

    self.assertEqual(parser.post_parse_dumps(None, dictionaries), [{"name": "a"}])
    parser.pickle_dumps(self.pickle_args(dump_files=["a.txt"]))
    self.assertEqual(self.read_pickle()["a.txt"], {"name": "a.txt"})

  def test_pickle_dumps_post_parses_the_dumps_it_adds(self):
    dump_parser = dump_parser_with_hooks()
    parser = self.interactive_parser(dump_parser)
    parser.pickle_dumps(self.pickle_args(dump_files=["x/a.txt", "x/b.txt"]))

    self.assertEqual(dump_parser.pre_parse_calls, 1)
    self.assertEqual(sorted(dump_parser.post_parsed), ["a.txt", "b.txt"])
    pickled = self.read_pickle()
    self.assertEqual(pickled["a.txt"]["post_parsed"], 1)
    self.assertEqual(pickled["b.txt"]["post_parsed"], 1)

  def test_pickle_dumps_does_not_post_parse_the_existing_dumps_again(self):
    dump_parser = dump_parser_with_hooks()
    parser = self.interactive_parser(dump_parser)
    parser.pickle_dumps(self.pickle_args(dump_files=["a.txt", "b.txt"]))
    dump_parser.post_parsed.clear()
    # a new dump is added and a.txt is parsed again, so it is replaced and post parsed once
    parser.pickle_dumps(self.pickle_args(dump_files=["a.txt", "c.txt"]))

    self.assertEqual(dump_parser.pre_parse_calls, 2)
    self.assertEqual(sorted(dump_parser.post_parsed), ["a.txt", "c.txt"])
    pickled = self.read_pickle()
    self.assertEqual(pickled["a.txt"]["post_parsed"], 1)
    self.assertEqual(pickled["b.txt"]["post_parsed"], 1)
    self.assertEqual(pickled["c.txt"]["post_parsed"], 1)

  def test_pickle_dumps_post_parses_the_dumps_from_a_case_file(self):
    dump_parser = dump_parser_with_hooks()
    self.interactive_parser(dump_parser).pickle_dumps(self.pickle_args(case_file="my.case"))

    self.assertEqual(sorted(dump_parser.post_parsed), ["case_dump1", "case_dump2"])
    self.assertEqual(self.read_pickle()["case_dump1"]["post_parsed"], 1)
    self.assertNotIsInstance(self.read_pickle()["version"], dict)


if __name__ == "__main__":
  unittest.main()
