# egypt-national-id

Read the 14 digits of an Egyptian national ID number: date of birth, age, sex, and the governorate where the birth was registered.

```bash
python idcard.py 29001010123456 29001010123446 29001019912345
```

```
29001010123456  born 1990-01-01  male  Cairo  (age 36)
29001010123446  born 1990-01-01  female  Cairo  (age 36)
29001019912345  unknown governorate code '99'

Structure only. The last digit is a check digit and this tool does not
verify it; a number that passes here can still be wrong or invented.
```

## The problem

Every Egyptian form asks for the national ID number, and almost every form treats it as 14 characters to be stored. But the number is structured: it carries the holder's date of birth, sex and the governorate where the birth was registered. That means a typo can be caught before it is saved, without asking the person anything, and a record that already holds the number can show a date of birth that agrees with it or does not.

This reads the structure and says plainly when a number cannot be real.

## What it does

- Accepts the number with or without spaces, and in Arabic-Indic digits (٠١٢٣٤٥٦٧٨٩).
- Reads: century digit, date of birth, governorate code, serial, sex from the thirteenth digit.
- Computes the age on the day you run it.
- Rejects, with the reason: a length other than 14, a first digit that is not 2 or 3, a date that does not exist (30 February), a date in the future, and a governorate code that is not in the table.
- Takes several numbers in one run, and `--json` for use from another program.

## Where the structure comes from

| Digits | Meaning |
|---|---|
| 1 | century: `2` for 1900-1999, `3` for 2000-2099 |
| 2-7 | date of birth, YYMMDD |
| 8-9 | governorate of registration |
| 10-13 | serial number; the thirteenth digit is odd for male, even for female |
| 14 | check digit |

The governorate table in `idcard.py` is the published code list: 01 Cairo, 02 Alexandria, 03 Port Said, 04 Suez, 11-19 the Delta governorates, 21-29 Upper Egypt, 31-35 the frontier governorates, and 88 for births outside Egypt. Source: the national ID code table published at [vlenseg.com](https://vlenseg.com/ar/تحليل-الرقم-القومي-المصري/), checked on **2026-12-22**, with the same structure described in the Arabic Wikipedia article on the national ID card.

## The one thing this deliberately does not do

**It does not verify the check digit.** The fourteenth digit is a check digit, and the algorithm behind it is described in several places, but this repository could not confirm it against an authoritative source, so it is not implemented rather than implemented from memory. A number that passes every rule here can still be invented; only the civil registry can confirm that a number belongs to a person.

That is also why the tool never claims a number is "valid" — it says which fields it could read, and why it could not read the others.

## Privacy

- No network access. The number never leaves the machine.
- Nothing is written to disk and nothing is logged.
- Use it on your own number, or on numbers you are entitled to process. Decoding a birth date and a sex from a number is not consent to hold either.

## Run it

Python 3.8 or newer, no packages.

```bash
git clone https://github.com/escanor-A/egypt-national-id.git
cd egypt-national-id
python idcard.py 29001010123456
python idcard.py ٢٩٠٠١٠١٠١٢٣٤٥٦
python idcard.py 29001010123456 --json
```

The examples above are invented numbers that follow the format, not anyone's ID.

## Tests

```bash
python -m unittest -v test_idcard
```

The tests cover Arabic digits, a 1990 and a 2000 number, male and female, three governorates including births abroad, a wrong length, a bad century digit, an impossible date, a future date, an unknown governorate code, and the age calculation on and off the birthday. They need no network.

## Layout

```
idcard.py        the governorate table, the reader, the checks
test_idcard.py   unit tests for all of it
```

## Licence

MIT.
