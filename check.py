"""Сверка контрольных значений пяти учебных наборов."""
import json
from pathlib import Path


def load(name):
    data = json.loads((Path(__file__).resolve().parent / (name + "-mock.json")).read_text(encoding="utf-8"))
    assert data["mock"] is True
    return data


def payments(name):
    data = load(name)
    rows = data["transactions"]
    done = [row for row in rows if row["status"] == "completed"]
    amounts = [row["amountKopecks"] for row in done if row["type"] != "internal"]
    income = sum(n for n in amounts if n > 0)
    expenses = -sum(n for n in amounts if n < 0)
    expected = data["summary"]
    assert (len(rows), len(done)) == (expected["count"], expected["completedCount"])
    assert (income, expenses, income - expenses) == (
        expected["inflowKopecks"], expected["outflowKopecks"], expected["netChangeKopecks"])
    print(name, len(rows), "операций. Доходы и расходы в копейках", income, expenses)


def check():
    if not __debug__:
        raise RuntimeError("Запустите Python без флага -O и PYTHONOPTIMIZE.")
    payments("payment-history-week")
    payments("payment-history")
    data = load("llm-training")
    current = data["current"]
    assert current["step"] == data["history"][-1]["step"] == 68000
    assert 100 * current["step"] / data["config"]["totalSteps"] == data["progress"]["progressPct"] == 68
    print("Предобучение", len(data["history"]), "точек, прогресс 68%")
    series = [load("russia-population-2000-2026-" + mode)["history"] for mode in ("by-sex", "50-50")]
    for rows in series:
        assert [r["year"] for r in rows] == list(range(2000, 2027))
        assert all(r["male"] + r["female"] == r["total"] for r in rows)
    assert [r["total"] for r in series[0]] == [r["total"] for r in series[1]]
    assert all(r["male"] == r["female"] for r in series[1])
    print("Оба демографических сценария совпадают по итогам за 27 лет.")


if __name__ == "__main__":
    check()
