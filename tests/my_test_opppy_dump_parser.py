# a simple example opppy dump parser
import os
import sys

from numpy import array

from opppy.diagnostics import logger
from opppy.plotting_help import str_vector_to_float_vector

sys.path.append("..")


class my_test_opppy_dump_parser:
  """
  An example OPPPY dump parser that can extract data from a simple ASCII dump file
  """

  def __init__(self):
    # initialize the cycle parsing data
    logger.debug("Initializing my_test_opppy_dump_parser")

  def add_parser_args(self, parser):
    parser.add_argument(
      "-ppt", "--pre_parser_test", dest="pre_parser_test", nargs="?", default=None
    )

  def pre_parse(self, args):
    # the options are only used by post_parse, so remember them here to test that pre_parse runs
    self.post_parse_name = None
    if args.pre_parser_test is not None:
      self.post_parse_name = "post_parse_test_" + args.pre_parser_test

  def post_parse(self, args, data):
    # a copy of the temperature, only when requested, so other tests do not see a change
    if self.post_parse_name is not None and "temperature" in data:
      data[self.post_parse_name] = data["temperature"]

  def append_case_dictionary(self, dump_dictionary, case_filename, dump_keys=None, dump_names=None):
    # a case file is a list of dump files, one per line, relative to the case file
    case_directory = os.path.dirname(case_filename)
    with open(case_filename, "r") as case_file:
      for line in case_file:
        if line.strip():
          dump_name = line.strip()
          path = os.path.join(case_directory, dump_name)
          dump_dictionary[dump_name] = self.build_data_dictionary(path, dump_keys)
    return dump_dictionary

  def build_data_dictionary(self, filename, dump_keys=None):
    dump_file = open(filename, "r")
    lines = dump_file.readlines()
    data = {}
    keys = []
    if dump_keys:
      keys = dump_keys
    else:
      for line in lines:
        if "keys" in line and not dump_keys:
          keys = line.strip("\n").split(" ")[1:]
          break

    data = {}
    for line in lines:
      for key in keys:
        if key in line and len(key) is len(line.split(":")[0]):
          data[key] = array(str_vector_to_float_vector(line.strip("\n").split(" ")[1:])).astype(
            float
          )

    # build xy_verts for 2d mesh plotting example
    if "x" in data and "y" in data:
      xy_verts = []
      for x, y in zip(data["x"], data["y"]):
        xy_verts.append(
          [[x - 0.5, y - 0.5], [x + 0.5, y - 0.5], [x + 0.5, y + 0.5], [x - 0.5, y + 0.5]]
        )
      data["xy_verts"] = xy_verts

    return data
