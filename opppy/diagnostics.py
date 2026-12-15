# ---------------------------*-python-*----------------------------------------#
# file   diagnostics.py
# note   Optional diagnostic messages for OPPPY.
# -----------------------------------------------------------------------------#
"""
Optional diagnostic messages

OPPPY reports diagnostics (file counts, progress, notices about the files that were
written) through the ``opppy`` logger instead of printing them. Nothing but warnings
and errors is shown unless the verbosity is raised. Library users can configure the
``opppy`` logger like any other Python logger. The command line entry points add the
``-vb/--verbose`` and ``-qt/--quiet`` options with :func:`add_verbosity_options`.

A log file that records the command line and every answer typed at an interactive prompt can be
requested with :func:`set_log_file` (the ``-lf/--log_file`` option), so a session can be reviewed
later and repeated.

The default verbosity and log file can be set once in the environment with the ``OPPPY_VERBOSITY``
(``quiet``, ``warning``, ``info``, or ``debug``) and ``OPPPY_LOG_FILE`` environment variables.
The command line options take precedence over the environment, see :func:`configure`.

.. autosummary::

  logger
  set_verbosity
  info_enabled
  set_log_file
  configure
  ask
  add_verbosity_options
"""

import logging
import os
import sys

VERBOSITY_VARIABLE = "OPPPY_VERBOSITY"
LOG_FILE_VARIABLE = "OPPPY_LOG_FILE"

_ENVIRONMENT_LEVELS = {
  "quiet": logging.ERROR,
  "error": logging.ERROR,
  "warning": logging.WARNING,
  "info": logging.INFO,
  "verbose": logging.INFO,
  "debug": logging.DEBUG,
}

logger = logging.getLogger("opppy")

_handler = None
_file_handler = None


class _StderrHandler(logging.StreamHandler):
  """
  Stream handler that writes to the current sys.stderr (e.g. when it is redirected)
  """

  def __init__(self):
    logging.Handler.__init__(self)

  @property
  def stream(self):
    return sys.stderr


def set_verbosity(verbose=0, quiet=False):
  """
  Send the OPPPY diagnostics to stderr at the requested level.

  arguments:
    verbose 0 for warnings and errors only, 1 to include informational
            diagnostics, and 2 or more to include debugging diagnostics
    quiet   only show errors (this takes precedence over verbose)
  """
  global _handler
  if _handler is None:
    _handler = _StderrHandler()
    _handler.setFormatter(logging.Formatter("%(levelname)s: %(message)s"))
    logger.addHandler(_handler)
    # the messages are written by the handler above, do not repeat them for the root logger
    logger.propagate = False
  if quiet:
    level = logging.ERROR
  elif verbose >= 2:
    level = logging.DEBUG
  elif verbose == 1:
    level = logging.INFO
  else:
    level = logging.WARNING
  _handler.setLevel(level)
  _update_logger_level()


def _update_logger_level():
  """
  The logger passes on everything the handlers can use. The screen and log file handlers
  each filter with their own level.
  """
  levels = [handler.level for handler in (_handler, _file_handler) if handler is not None]
  logger.setLevel(min(levels))


def configure(verbose=None, quiet=None, log_file=None):
  """
  Set the verbosity and the log file from the command line options with the
  OPPPY_VERBOSITY and OPPPY_LOG_FILE environment variables as the defaults.

  A verbosity or log file that was given on the command line is always used. Otherwise
  OPPPY_VERBOSITY (quiet, warning, info, or debug) and OPPPY_LOG_FILE are used if they are
  set. Warnings and errors are shown if neither one is given.

  arguments:
    verbose number of times that --verbose was given, or None if it was not given
    quiet   True if --quiet was given, or None if it was not given
    log_file name of the log file from the command line or None
  """
  invalid = None
  if quiet:
    set_verbosity(quiet=True)
  elif verbose:
    set_verbosity(verbose=verbose)
  else:
    value = os.environ.get(VERBOSITY_VARIABLE, "").strip().lower()
    if value and value not in _ENVIRONMENT_LEVELS:
      invalid = value
    # the same range of levels that --verbose and --quiet select
    set_verbosity()
    if value in _ENVIRONMENT_LEVELS:
      _handler.setLevel(_ENVIRONMENT_LEVELS[value])
      _update_logger_level()
  if invalid is not None:
    logger.warning(
      "ignoring %s=%s (use quiet, warning, info, or debug)", VERBOSITY_VARIABLE, invalid
    )
  log_file = log_file or os.environ.get(LOG_FILE_VARIABLE, "").strip()
  if log_file:
    set_log_file(log_file)


def info_enabled():
  """
  True if informational diagnostics are being shown. This is used to skip work (the progress
  bar and the dictionary summaries) that is only useful when someone is looking at it, and it
  does not depend on a log file that records more than is shown.
  """
  if _file_handler is not None:
    # the logger level also covers what is only recorded in the log file
    return _handler.level <= logging.INFO
  return logger.isEnabledFor(logging.INFO)


def set_log_file(file_name):
  """
  Record all of the diagnostics, down to the debug messages, with a time stamp in a log file. The
  command line and the answers typed at the interactive prompts are recorded so a session can
  be reviewed and repeated later. The messages that are shown on the screen are not changed.

  arguments:
    file_name name of the log file (new messages are appended to an existing file)
  """
  global _file_handler
  if _handler is None:
    # make sure warnings and errors are still shown on the screen
    set_verbosity()
  if _file_handler is not None:
    logger.removeHandler(_file_handler)
    _file_handler.close()
  _file_handler = logging.FileHandler(file_name, mode="a")
  _file_handler.setLevel(logging.DEBUG)
  _file_handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s: %(message)s"))
  logger.addHandler(_file_handler)
  # the log file is written by the handler above, do not repeat it for the root logger
  logger.propagate = False
  _update_logger_level()


def ask(prompt):
  """
  Ask the user a question on the command line and record the answer in the log

  arguments:
    prompt question to show

  returns the answer that was typed
  """
  answer = input(prompt)
  logger.info("prompt: %s | answer: %s", prompt.strip(), answer)
  return answer


def add_verbosity_options(parser):
  """
  Add the diagnostic verbosity options to an argparse parser

  arguments:
    parser argparse parser or sub-parser
  """
  group = parser.add_argument_group("diagnostics")
  group.add_argument(
    "-vb",
    "--verbose",
    dest="verbose",
    action="count",
    default=None,
    help="print informational diagnostics (use twice for debugging diagnostics), the default "
    "can be set with the environment variable %s" % VERBOSITY_VARIABLE,
  )
  group.add_argument(
    "-qt",
    "--quiet",
    dest="quiet",
    action="store_true",
    default=None,
    help="only print errors",
  )
  group.add_argument(
    "-lf",
    "--log_file",
    dest="log_file",
    default=None,
    help="append a log of the command line and the interactive answers to this file, the "
    "default can be set with the environment variable %s" % LOG_FILE_VARIABLE,
  )
