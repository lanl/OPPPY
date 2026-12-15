# ---------------------------*-python-*----------------------------------------#
# file   pickle_utils.py
# note   Reading and listing the contents of OPPPY pickle files.
# -----------------------------------------------------------------------------#
"""
Utilities shared by the output, tally, and dump pickle files

.. autosummary::

  read_pickle
  print_pickle_header
  print_columns
"""

import os
import pickle

from opppy.errors import OPPPYDataError, OPPPYInputError

RULE = "######################################################"


def read_pickle(pickle_name):
  """
  Read an OPPPY pickle file

  arguments:
    pickle_name - name of the pickle file

  raises:
    OPPPYInputError if the file does not exist
    OPPPYDataError if the file cannot be read as a pickle
  """
  if not os.path.isfile(pickle_name):
    raise OPPPYInputError("the pickle file %s was not found" % pickle_name)
  try:
    with open(pickle_name, "rb") as pickle_file:
      return pickle.load(pickle_file)
  except (pickle.UnpicklingError, EOFError, AttributeError, ImportError, IndexError) as error:
    raise OPPPYDataError("could not read the pickle file %s: %s" % (pickle_name, error)) from error


def print_pickle_header(data, appended_files, description):
  """
  Print the version and the file history at the top of a pickle listing

  arguments:
    data           python dictionary with the pickle data
    appended_files names of the files that were appended to the pickle, in order
    description    what the pickle holds (e.g. "pickle" or "tally_data")
  """
  print(RULE)
  print("##      Built with: OPPPY " + str(data.get("version", "unknown")) + "     ##")
  print(RULE)
  print("#############     APPEND FILE HISTORY      ###########")
  print(RULE)
  print("This %s has been appended in the following order:" % description)
  print(RULE)
  for file_name in appended_files:
    print(file_name)
  print(RULE)
  print("This %s has the following dictionary items:" % description)
  print(RULE)


def print_columns(names, stride=2):
  """
  Print a list of names in columns (this prints the names in rows of stride names)

  arguments:
    names  list of names to print
    stride number of names per row
  """
  for count, name in enumerate(names):
    if count % stride or count == len(names) - 1:
      print("    ", name)
    else:
      print("    ", name, end="")
