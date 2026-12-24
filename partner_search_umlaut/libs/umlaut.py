# Copyright 2023 Camptocamp SA
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl)
import re

UMLAUT_MAPPING = {
    "ä": "ae",
    "Ä": "Ae",
    "ö": "oe",
    "Ö": "Oe",
    "ü": "ue",
    "Ü": "Ue",
    "ß": "ss",
}


UMLAUT_RE = re.compile("[{}]".format("".join(UMLAUT_MAPPING)))
NON_UMLAUT_RE = re.compile("[{}]".format("".join(UMLAUT_MAPPING.values())))


def remove_umlaut(string):
    for umlaut_char, non_umlaut_char in UMLAUT_MAPPING.items():
        string = string.replace(umlaut_char, non_umlaut_char)
    return string


def replace_with_umlaut(string):
    for umlaut_char, non_umlaut_char in UMLAUT_MAPPING.items():
        string = string.replace(non_umlaut_char, umlaut_char)
    return string
