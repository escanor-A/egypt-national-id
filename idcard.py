"""Read the 14 digits of an Egyptian national ID number.

The number is not a random string: it carries the century, the date of birth,
the governorate where the birth was registered, and the holder's sex. This
reads those fields and rejects the numbers that cannot be real, with the
reason, so a form can catch a typo before it is saved.

Nothing leaves the machine and nothing is stored.

    python idcard.py 29001010123456
    python idcard.py ٢٩٠٠١٠١٠١٢٣٤٥٦ --json
"""

import argparse
import json
from datetime import date, datetime

# Governorate of registration, digits 8 and 9. Source: the code table published
# with the national ID documentation (vlenseg.com, checked 2026-12-22).
GOVERNORATES = {
    "01": "Cairo",
    "02": "Alexandria",
    "03": "Port Said",
    "04": "Suez",
    "11": "Damietta",
    "12": "Dakahlia",
    "13": "Sharqia",
    "14": "Qalyubia",
    "15": "Kafr El Sheikh",
    "16": "Gharbia",
    "17": "Monufia",
    "18": "Beheira",
    "19": "Ismailia",
    "21": "Giza",
    "22": "Beni Suef",
    "23": "Fayoum",
    "24": "Minya",
    "25": "Asyut",
    "26": "Sohag",
    "27": "Qena",
    "28": "Aswan",
    "29": "Luxor",
    "31": "Red Sea",
    "32": "New Valley",
    "33": "Matrouh",
    "34": "North Sinai",
    "35": "South Sinai",
    "88": "Born outside Egypt",
}

CENTURIES = {"2": 1900, "3": 2000}

ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def normalise(text):
    """Keep the digits, converting Arabic-Indic digits to plain ones."""
    return "".join(character for character in text.translate(ARABIC_DIGITS) if character.isdigit())


def parse(text, today=None):
    """Read a national ID number.

    Returns a dict of the fields it carries. Raises ValueError with the reason
    when the number cannot be a real one.
    """
    today = today or date.today()
    number = normalise(text)
    if len(number) != 14:
        raise ValueError("a national ID has 14 digits, this one has {}".format(len(number)))
    if number[0] not in CENTURIES:
        raise ValueError("the first digit must be 2 (born 1900-1999) or 3 (born 2000-2099), not {!r}".format(number[0]))

    century = CENTURIES[number[0]]
    year = century + int(number[1:3])
    month = int(number[3:5])
    day = int(number[5:7])
    try:
        born = date(year, month, day)
    except ValueError:
        raise ValueError("the digits 2 to 7 give {} as a date of birth, which does not exist".format(number[1:7]))
    if born > today:
        raise ValueError("the date of birth {} is in the future".format(born.isoformat()))

    governorate = GOVERNORATES.get(number[7:9])
    if governorate is None:
        raise ValueError("unknown governorate code {!r}".format(number[7:9]))

    serial = number[9:13]
    sex = "male" if int(number[12]) % 2 == 1 else "female"

    return {
        "number": number,
        "born": born.isoformat(),
        "age": age_on(born, today),
        "sex": sex,
        "governorate": governorate,
        "governorate_code": number[7:9],
        "serial": serial,
    }


def age_on(born, today):
    """Age in whole years on a given day."""
    years = today.year - born.year
    if (today.month, today.day) < (born.month, born.day):
        years -= 1
    return years


def main():
    parser = argparse.ArgumentParser(description="Read the fields inside an Egyptian national ID number.")
    parser.add_argument("numbers", nargs="+", help="one or more 14-digit numbers")
    parser.add_argument("--json", action="store_true", help="print the result as JSON")
    args = parser.parse_args()

    results = []
    for text in args.numbers:
        try:
            results.append(parse(text))
        except ValueError as error:
            results.append({"input": text, "error": str(error)})

    if args.json:
        print(json.dumps(results, indent=2))
        return

    for result in results:
        if "error" in result:
            print("{:<18} {}".format(result["input"], result["error"]))
            continue
        print("{}  born {}  {}  {}  (age {})".format(
            result["number"], result["born"], result["sex"],
            result["governorate"], result["age"]))
    print()
    print("Structure only. The last digit is a check digit and this tool does not")
    print("verify it; a number that passes here can still be wrong or invented.")


if __name__ == "__main__":
    main()
