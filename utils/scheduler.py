"""
Module: utils/scheduler.py
Helper functions (not required by bot.py but useful for extension)
"""
from datetime import datetime
def parse_indonesia_date(s):
    return datetime.strptime(s, "%d/%m/%Y %H:%M")
