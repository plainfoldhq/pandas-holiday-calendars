import sys

from . import info

if sys.argv[1:] == ["info"]:
    print(info())
else:
    print("usage: python -m pandas_holiday_calendars info")
    sys.exit(2)
