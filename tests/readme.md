# Kobold Clash - Test Suite

This directory contains the automated test suite for *Kobold Clash*. The suite uses `pytest` to validate core engine algorithms, state logic, and game initializations without requiring a full graphical display window to open.

## Prerequisites

Before running the tests, ensure you have `pytest` installed in your Python environment:

### bash
pip install pytest

## To run tests
py -m pytest

## Line coverage
Install cov:
python -m pip install pytest-cov

Run:
py -m pytest --cov=. --cov-report=term-missing

## Registry tests
`test_registries.py` creates every item, rune, weapon, effect, trap, decoration, enemy and ability, and uses each one in the real game. New content is tested as soon as it is registered.

Content that does not work yet is listed in `KNOWN_BROKEN`, and shows up as `xfailed`. When you fix something its test fails with `XPASS(strict)` until you remove it from the list.

### Show everything that is broken
py -m pytest tests/test_registries.py -rx

### Test one thing
py -m pytest tests/test_registries.py -k bow
