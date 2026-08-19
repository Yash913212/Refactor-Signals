import os
import sys

# Override __file__ in sys.modules so unittest loader doesn't fail on dual file/dir discovery
_this_dir = os.path.dirname(os.path.abspath(__file__))
_tests_py = os.path.join(os.path.dirname(_this_dir), "tests.py")
if "orders.tests" in sys.modules:
    sys.modules["orders.tests"].__file__ = _tests_py
