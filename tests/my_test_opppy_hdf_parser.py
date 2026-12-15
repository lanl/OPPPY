# a simple example opppy hdf parser
import sys

import h5py

from opppy.diagnostics import logger

sys.path.append("..")


class my_test_opppy_hdf_parser:
  """
  An example OPPPY dump parser that can extract data from a simple ASCII dump file
  """

  def __init__(self):
    # initialize the cycle parsing data
    logger.debug("Initializing my_test_opppy_hdf_parser")

  def build_data_dictionary(self, filename, dump_keys=None):
    hdf_file = h5py.File(filename, "r")
    data = {}
    keys = hdf_file.keys()

    data = {}
    for key in keys:
      logger.debug("reading hdf key %s", key)
      data[key] = hdf_file[key][:]

    hdf_file.close()

    return data
