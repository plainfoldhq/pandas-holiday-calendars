"""The README recipes, run as tests. Keep them in sync with README.md."""
import os
import sys
import unittest

import numpy as np
import pandas as pd
from pandas.tseries.holiday import USFederalHolidayCalendar
from pandas.tseries.offsets import CBMonthEnd, CustomBusinessDay

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from pandas_holiday_calendars import (EuroT2Calendar, NYSECalendar, USFederalCalendar,  # noqa: E402
                                      business_day, busdaycalendar, check_range)


class Readme(unittest.TestCase):
    def test_add_business_days(self):
        nyse = business_day(NYSECalendar)
        self.assertEqual(pd.Timestamp("2027-07-02") + 1 * nyse, pd.Timestamp("2027-07-06"))
        self.assertEqual(pd.Timestamp("2027-11-23") + 3 * nyse, pd.Timestamp("2027-11-29"))
        self.assertEqual(pd.Timestamp("2027-07-06") - 1 * nyse, pd.Timestamp("2027-07-02"))

    def test_count_between(self):
        bc = busdaycalendar("NYSECalendar")
        self.assertEqual(np.busday_count("2027-12-01", "2028-01-01", busdaycal=bc), 22)
        self.assertFalse(np.is_busday("2027-12-24", busdaycal=bc))
        self.assertEqual(str(np.busday_offset("2027-12-23", 1, busdaycal=bc)), "2027-12-27")

    def test_date_range(self):
        r = pd.bdate_range("2027-12-20", "2028-01-05", freq=business_day(NYSECalendar))
        self.assertEqual(list(r.strftime("%Y-%m-%d")), [
            "2027-12-20", "2027-12-21", "2027-12-22", "2027-12-23", "2027-12-27", "2027-12-28",
            "2027-12-29", "2027-12-30", "2027-12-31", "2028-01-03", "2028-01-04", "2028-01-05"])

    def test_month_end(self):
        me = pd.date_range("2027-01-01", "2027-12-31", freq=CBMonthEnd(calendar=NYSECalendar()))
        self.assertEqual(me.strftime("%Y-%m-%d").tolist(), [
            "2027-01-29", "2027-02-26", "2027-03-31", "2027-04-30", "2027-05-28", "2027-06-30",
            "2027-07-30", "2027-08-31", "2027-09-30", "2027-10-29", "2027-11-30", "2027-12-31"])
        names = NYSECalendar().holidays("2027-01-01", "2027-12-31", return_name=True)
        self.assertEqual(names[pd.Timestamp("2027-03-26")], "Good Friday")
        self.assertEqual(names[pd.Timestamp("2027-07-05")], "Independence Day (observed)")
        self.assertEqual(len(names), 10)

    def test_union(self):
        span = ("2027-01-01", "2029-12-31")
        both = NYSECalendar().holidays(*span).union(EuroT2Calendar().holidays(*span))
        self.assertEqual(len(both), 36)
        x, nyse = CustomBusinessDay(holidays=both), business_day(NYSECalendar)
        self.assertEqual(pd.Timestamp("2027-03-25") + 1 * nyse, pd.Timestamp("2027-03-29"))
        self.assertEqual(pd.Timestamp("2027-03-25") + 1 * x, pd.Timestamp("2027-03-30"))
        self.assertEqual(pd.Timestamp("2028-04-28") + 1 * nyse, pd.Timestamp("2028-05-01"))
        self.assertEqual(pd.Timestamp("2028-04-28") + 1 * x, pd.Timestamp("2028-05-02"))

    def test_pandas_builtin_us_federal(self):
        ours = USFederalCalendar().holidays("2000-01-01", "2050-12-31")
        theirs = USFederalHolidayCalendar().holidays("2000-01-01", "2050-12-31")
        # verified with pandas 2.2.3 and 3.1.1: same 539 dates
        self.assertEqual(len(ours), 539)
        self.assertEqual(len(theirs.symmetric_difference(ours)), 0)

    def test_coverage_warning(self):
        t2 = business_day("EuroT2Calendar")
        self.assertEqual(pd.Timestamp("2030-04-22") - 1 * t2, pd.Timestamp("2030-04-19"))
        with self.assertRaises(ValueError) as cm:
            check_range("EuroT2Calendar", "2027-01-01", "2030-06-30")
        self.assertTrue(str(cm.exception).startswith("EuroT2Calendar covers 2027-2029; 2027-01-01..2030-06-30 is outside. The paid full set has "))


if __name__ == "__main__":
    unittest.main()
