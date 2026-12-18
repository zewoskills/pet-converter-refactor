import os, sys, json
from datetime import datetime

ACTIVE = "weight"
FROM_UNIT = "kg"
TO_UNIT = "lb"
HISTORY = []


def factor(category, unit):
    if category == "weight":
        if unit == "kg":
            return 1000
        elif unit == "g":
            return 1
        elif unit == "lb":
            return 453.59237
        elif unit == "oz":
            return 28.349523125
    elif category == "length":
        if unit == "cm":
            return 1
        elif unit == "m":
            return 100
        elif unit == "in":
            return 2.54
        elif unit == "ft":
            return 30.48
    return None


def convert(value, from_id, to_id):
    if ACTIVE == "temperature":
        if from_id == "f":
            celsius = (value - 32) * 5 / 9
        else:
            celsius = value
        if to_id == "f":
            return celsius * 9 / 5 + 32
        return celsius
    return value * factor(ACTIVE, from_id) / factor(ACTIVE, to_id)


def format_result(value):
    s = "{:,.4f}".format(round(value, 4)).rstrip("0")
    if s.endswith("."):
        s = s[:-1]
    return s.replace(",", "\u00a0").replace(".", ",")


def save(line, history=[]):
    history.append(line)
    HISTORY.append(line)
    f = open("history.txt", "a")
    f.write("%s | %s\n" % (datetime.now().strftime("%Y-%m-%d %H:%M"), line))


def show(raw):
    try:
        value = float(raw.replace(",", "."))
    except:
        print("Введите число, чтобы увидеть результат.")
        return "—"
    if value != value or value == float("inf") or value == float("-inf"):
        print("Введите число, чтобы увидеть результат.")
        return "—"
    if ACTIVE != "temperature" and value < 0:
        print("Вес и рост не могут быть отрицательными.")
        return "—"
    res = format_result(convert(value, FROM_UNIT, TO_UNIT))
    line = "%s %s = %s %s" % (raw, FROM_UNIT, res, TO_UNIT)
    print(line)
    save(line)
    return res


def main():
    global ACTIVE, FROM_UNIT, TO_UNIT
    amount = "12.5"
    print("ЛАПКИ — конвертер единиц для питомцев")
    show(amount)
    while True:
        print("1) вес  2) рост  3) температура  4) значение  5) из  6) в  7) поменять  8) история  9) выход")
        c = input("> ")
        if c == "1":
            ACTIVE = "weight"
            FROM_UNIT = "kg"
            TO_UNIT = "lb"
            show(amount)
        elif c == "2":
            ACTIVE = "length"
            FROM_UNIT = "cm"
            TO_UNIT = "in"
            show(amount)
        elif c == "3":
            ACTIVE = "temperature"
            FROM_UNIT = "c"
            TO_UNIT = "f"
            show(amount)
        elif c == "4":
            amount = input("значение: ")
            show(amount)
        elif c == "5":
            u = input("из единицы (kg g lb oz cm m in ft c f): ")
            if ACTIVE == "temperature" and u not in ("c", "f"):
                print("???")
            elif ACTIVE != "temperature" and factor(ACTIVE, u) is None:
                print("???")
            else:
                FROM_UNIT = u
                show(amount)
        elif c == "6":
            u = input("в единицу (kg g lb oz cm m in ft c f): ")
            if ACTIVE == "temperature" and u not in ("c", "f"):
                print("???")
            elif ACTIVE != "temperature" and factor(ACTIVE, u) is None:
                print("???")
            else:
                TO_UNIT = u
                show(amount)
        elif c == "7":
            FROM_UNIT, TO_UNIT = TO_UNIT, FROM_UNIT
            show(amount)
        elif c == "8":
            for h in HISTORY:
                print(h)
        elif c == "9":
            break
        else:
            print("???")


if __name__ == "__main__":
    main()
