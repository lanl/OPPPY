# ---------------------------*-python-*----------------------------------------#
# file   errors.py
# note   Exceptions raised by OPPPY and a helper for reporting them on the
#        command line.
# -----------------------------------------------------------------------------#
"""
OPPPY exceptions and command line error reporting

Library functions raise an :class:`OPPPYError` (or one of its subclasses) with a
helpful message instead of printing the message and exiting. Command line entry
points report the message with :func:`cli_command` and exit with a non-zero status.

.. autosummary::

  OPPPYError
  OPPPYInputError
  OPPPYDataError
  OPPPYVersionError
  check_version
  cli_command
"""

import functools
import os
import shlex
import sys

from opppy.diagnostics import configure, logger
from opppy.version import __version__


class OPPPYError(Exception):
  """
  Base class for all of the errors raised by OPPPY
  """


class OPPPYInputError(OPPPYError, ValueError):
  """
  An argument, option, or user supplied parser is not valid
  """


class OPPPYDataError(OPPPYError, ValueError):
  """
  The data being processed is inconsistent or does not support the request
  """


class OPPPYVersionError(OPPPYError):
  """
  A data dictionary was built with a different version of OPPPY
  """


def check_version(data, description="data dictionary", hint=""):
  """
  Check that a data dictionary was built with this version of OPPPY

  arguments:
    data        data dictionary with an OPPPY 'version' key
    description name of the data used in the error message
    hint        optional advice added to the end of the error message

  raises:
    OPPPYVersionError if the version is missing or does not match
  """
  if "version" in data and data["version"] == __version__:
    return
  if "version" in data:
    built_with = "was built with version " + str(data["version"])
  else:
    built_with = "has no version"
  message = "%s does not match this version of OPPPY (it %s, this is version %s)" % (
    description,
    built_with,
    __version__,
  )
  raise OPPPYVersionError(message + ("." + " " + hint if hint else ""))


def cli_command(function):
  """
  Wrap a command line handler (the func default of an argparse sub-parser).

  The verbosity and log file options added by
  :func:`opppy.diagnostics.add_verbosity_options` (or the OPPPY_VERBOSITY and OPPPY_LOG_FILE
  environment variables) are applied before the handler runs and the version, working
  directory and command line are written to the log file. Any :class:`OPPPYError` raised by the
  handler is reported as ``Error: <message>`` on stderr and the process exits
  with a status of 1.

  arguments:
    function the handler that is called with the parsed arguments
  """

  @functools.wraps(function)
  def wrapper(args, *other_args, **other_kwargs):
    configure(
      getattr(args, "verbose", None), getattr(args, "quiet", None), getattr(args, "log_file", None)
    )
    logger.info("OPPPY version %s", __version__)
    logger.info("working directory: %s", os.getcwd())
    logger.info("command line: %s", shlex.join(sys.argv))
    try:
      return function(args, *other_args, **other_kwargs)
    except OPPPYError as error:
      print("Error: " + str(error), file=sys.stderr)
      sys.exit(1)

  return wrapper
