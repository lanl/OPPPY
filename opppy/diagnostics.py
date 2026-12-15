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

.. autosummary::

  logger
  set_verbosity
  add_verbosity_options
"""

import logging
import sys

logger = logging.getLogger("opppy")

_handler = None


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
  logger.setLevel(level)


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
    default=0,
    help="print informational diagnostics (use twice for debugging diagnostics)",
  )
  group.add_argument(
    "-qt",
    "--quiet",
    dest="quiet",
    action="store_true",
    default=False,
    help="only print errors",
  )
