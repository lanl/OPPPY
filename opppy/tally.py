# ---------------------------*-python-*----------------------------------------#
# file   tally.py
# author mathew cleveland
# date   February 2019
# note   Copyright (C) 2019, Los Alamos National Security, LLC.
#        All rights reserved.
# -----------------------------------------------------------------------------#
"""
Utilities to extract cycle tally data

.. autosummary::

  append_tally_data
  append_tally_cycle_data
  print_pickle_tally
  print_tally_data
  append_tally_dictionary
  build_tally_dictionary_list
"""

# ----------------------------------------------------------#
#  The main code for generating an output pickle file
# ----------------------------------------------------------#

import datetime
import math
import platform

import numpy as np

if "linux" in platform.system().lower():
  from multiprocessing import Manager, Process, cpu_count
else:
  # Protect against multiprocessing fork issue on Windows and Mac
  from multiprocess import Manager, Process, cpu_count

from opppy.diagnostics import info_enabled, logger
from opppy.errors import OPPPYDataError, check_version
from opppy.output import extract_cycle_data, get_output_lines
from opppy.pickle_utils import RULE, print_columns, print_pickle_header, read_pickle
from opppy.progress import progress
from opppy.version import __version__


def append_tally_data(cycle_data, data, sort_key_string):
  """
  This function appends a dictionary of tally cycle data to an
  existing dictionary

  arguments:
    tally_cycle_data - python dictionary of tally data
    data - python dictionary of data
    sort_key_string - string used to access the sorting data in the 'cycle_info' dictionary

  Output:
    data - python dictionary of appended data
  """
  try:
    cycle_info = cycle_data.pop("cycle_info")
    cycle_value = cycle_info[sort_key_string]
  except (KeyError, AttributeError, TypeError) as error:
    raise OPPPYDataError(
      "No cycle info was found: the cycle data must have a 'cycle_info' dictionary "
      "with the sort key '%s'" % sort_key_string
    ) from error

  # Check that the problem data for the cycle matches the current data
  # problem data.
  if "problem_data" in data:
    problem_data = data.pop("problem_data")
    cycle_problem_data = cycle_data.pop("problem_data")
    for key in list(cycle_problem_data.keys()):
      if key in problem_data:
        if isinstance(cycle_problem_data[key], (list, tuple, np.ndarray)):
          if len(problem_data[key]) != len(cycle_problem_data[key]):
            raise OPPPYDataError(
              "Problem data doesn't match: len(previous_problem_data[%s]) = %d, "
              "len(cycle_problem_data[%s]) = %d"
              % (key, len(problem_data[key]), key, len(cycle_problem_data[key]))
            )
          for index, problem_value, cycle_value in zip(
            list(range(len(problem_data[key]))), problem_data[key], cycle_problem_data[key]
          ):
            if problem_value != cycle_value:
              raise OPPPYDataError(
                "Problem data doesn't match: previous_problem_data[%s][%d] = %s, "
                "cycle_problem_data[%s][%d] = %s"
                % (key, index, problem_value, key, index, cycle_value)
              )
        elif problem_data[key] != cycle_problem_data[key]:
          raise OPPPYDataError(
            "Problem data doesn't match: previous_problem_data[%s] = %s, "
            "cycle_problem_data[%s] = %s" % (key, problem_data[key], key, cycle_problem_data[key])
          )
      else:
        problem_data[key] = cycle_problem_data[key]
    data["problem_data"] = problem_data
  else:
    if "problem_data" in cycle_data:
      data["problem_data"] = cycle_data.pop("problem_data")

  if "tally_cycle_data" in data:
    append_tally_cycle_data(data, cycle_data, cycle_info, sort_key_string)
  else:
    data["tally_cycle_data"] = [cycle_data]
    for subkey in list(cycle_info):
      data[subkey] = [cycle_info[subkey]]

  return data


def append_tally_cycle_data(tally_data, cycle_data, cycle_info, sort_key_string):
  """
  Append tally cycle data into the tally_data

  arguments:
  tally_data - a Python dictionary of tally_data
  cycle_data - a Python dictionary of cycle_data
  cycle_info - a Python dictioanry of cycle_info
  sort_key_string - the string key used to access the data from cycle_info
    dictionary to sort the data
  """
  # get the current cycle time
  time = cycle_info[sort_key_string]
  # get the list of cycle times in the tally_data
  times = tally_data[sort_key_string]
  number_of_time_steps = len(times)
  reversed_time = reversed(times)
  for index, data_time in zip(list(range(number_of_time_steps, 0, -1)), reversed_time):
    if data_time == time:
      # replace the cycle data
      tally_data["tally_cycle_data"][-1] = cycle_data
      # replace the cycle_info data
      for subkey in list(cycle_info):
        tally_data[subkey][-1] = cycle_info[subkey]
      break
    elif data_time > time:
      # pop the old data off the data arrays
      tally_data["tally_cycle_data"].pop(-1)
      for subkey in list(cycle_info):
        tally_data[subkey].pop(-1)
    else:
      # extend existing arrays
      tally_data["tally_cycle_data"].append(cycle_data)
      # fill the cycle_info data
      for subkey in list(cycle_info):
        tally_data[subkey].append(cycle_info[subkey])
      break


def print_pickle_tally(args):
  """
  print_pickle_tally -
    This function prints all relevant data in a pickle tally file

    arguments:
      args - argeparse data structure with the list of pickle file names (pickle_files)

    raises:
      OPPPYInputError if a pickle file does not exist
      OPPPYDataError if a pickle file cannot be read
  """
  for pickle_file_name in args.pickle_files:
    data = read_pickle(pickle_file_name)
    print(RULE)
    print("#############    Data for ", pickle_file_name.split("/")[-1], "  #################")
    print_tally_data(data)


def print_tally_data(data):
  """
  print_tally_data -
    List the data available in the python tally dictionary

    arguments:
     data - python dictionary data to be read
  """
  print_pickle_header(data, data.get("appended_files", []), "tally_data")
  problem_data = data.get("problem_data", {})
  print("cycle_info data:")
  for key in sorted(problem_data.get("cycle_info_keys", [])):
    values = data.get(key, [])
    print("  #_of_entries = ", len(values))
    if len(values) > 0:
      print("    ", "min_" + key, " = ", min(values), "\n    ", "max_" + key, " = ", max(values))
  print("")

  print("problem_data keys:")
  for key in sorted(problem_data.keys()):
    if type(problem_data[key]) is not list:
      print("  " + key)
  print("")

  print("cycle_data keys:")
  for key in sorted(problem_data.keys()):
    if type(problem_data[key]) is list:
      if key == "cycle_info_keys":
        continue
      print("  dictionary - " + key)
      print_columns(problem_data[key])
  print("")
  print(RULE)


def append_tally_dictionary(data, output_files, opppy_parser, append_date=False, nthreads=0):
  """
  Append tally data from a list of output_files to a user provided dictionary using a user proved
  opppy_parser. By default this function will use the multiprocessing option to parallelize the
  parsing of multiple dumps.'


  arguments:
      data opppy input dictionary to be append to (must have a 'verion' opppy key)
      output_files a list of output files to parse
      opppy_parser a user defined OPPPY tally parser for the output files
      append_date bool to specify if the data should be appended to the file
          name for tracking purposes
  """
  check_version(data)

  time = ""
  if append_date:
    time = time + "." + datetime.datetime.now().strftime("%Y%m%d%H%M%S")
  for file_name in output_files:
    if "appended_files" in data:
      data["appended_files"].append(file_name.split("/")[-1] + time)
    else:
      data["appended_files"] = [file_name.split("/")[-1] + time]
  count = 0
  total = len(output_files)
  logger.info("Number of files to be read: %d", total)
  nthreads = cpu_count() if nthreads < 0 else nthreads
  if nthreads > 0:

    def thread_all(file_name, file_index, result_l):
      thread_cycle_string_list = get_output_lines(
        file_name,
        opppy_parser.cycle_opening_string,
        opppy_parser.cycle_closing_string,
        opppy_parser.file_end_string,
      )
      thread_data = []
      for cycle_string in thread_cycle_string_list:
        thread_data.append(extract_cycle_data(cycle_string, opppy_parser))
      result_l[file_index] = thread_data

    logger.info("Number of threads used for processing: %d", nthreads)
    for stride in range(math.ceil(float(total) / float(nthreads))):
      files = output_files[nthreads * stride : min(nthreads * (stride + 1), len(output_files))]
      with Manager() as manager:
        result_l = manager.list(range(len(files)))
        threads = []
        for file_index, file_name in enumerate(files):
          thread = Process(
            target=thread_all,
            args=(
              file_name,
              file_index,
              result_l,
            ),
          )
          thread.start()
          threads.append(thread)
        for thread in threads:
          thread.join()
          count += 1
          progress(count, total, "of input files read")
        for file_data in result_l:
          for cycle_data in file_data:
            data = append_tally_data(cycle_data, data, opppy_parser.sort_key_string)
        del result_l
        del threads
  else:
    for file_name in output_files:
      cycle_string_list = get_output_lines(
        file_name,
        opppy_parser.cycle_opening_string,
        opppy_parser.cycle_closing_string,
        opppy_parser.file_end_string,
      )
      for cycle_string in cycle_string_list:
        cycle_data = extract_cycle_data(cycle_string, opppy_parser)
        data = append_tally_data(cycle_data, data, opppy_parser.sort_key_string)
      count += 1
      progress(count, total, "of input files read")

  if info_enabled():
    print_tally_data(data)


def build_tally_dictionary_list(file_lists, opppy_parser, nthreads=0):
  """
  append_pickle -
    This function generates a opppy output dictionary
    data from an output file.

    args:
      args - Parsed input arguments
  """
  dictionary_data = []
  dictionary_names = []
  for output_files in file_lists:
    # add a data name to go with the data sets
    dictionary_names.append(output_files[0])
    # build a new dictionary
    data = {}
    data["version"] = __version__
    append_tally_dictionary(data, output_files, opppy_parser, nthreads=nthreads)
    dictionary_data.append(data)

  return dictionary_data, dictionary_names
