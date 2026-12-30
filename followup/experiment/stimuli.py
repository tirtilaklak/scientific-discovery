"""Regenerate the twelve fictional tasks. No archival or participant inputs."""
import json

from reference import FILE, build_table

# The last tuple maps each displayed B row to its original A index. Keep the
# within-label order in browser cases so the guidance follows matched rows.
BROWSER = [
    (("Save a route", "Save a recipe"), "FPFP", "FPFP", (1, 0, 3, 2)),
    (("Move a meeting", "Move a booking"), "FPFFF", "FFFFF", (0, 2, 3, 1, 4)),
    (("Export a chart", "Export a list"), "FFPF", "FPPF", (2, 0, 1, 3)),
]

# (titles, base totals, [(J, M), ...], reference choices, B permutation)
SCIENCE = [
    (("Lake depth", "River flow"), [1, 2],
     [([0, 0], [2, 2]), ([0, 0], [0, 1]), ([0, 0], [3, 0])],
     "MJM", (2, 0, 1)),
    (("Wind speed", "Wave height"), [2, 2],
     [([1, 0], [0, 0]), ([0, 0], [0, 1]), ([0, 0], [2, 0])],
     "JMJ", (0, 2, 1)),
    (("Snow cover", "Cloud cover"), [3, 2],
     [([0, 0], [3, 2]), ([0, 0], [0, 3]), ([1, 0], [0, 0]), ([0, 2], [0, 0])],
     "JMJJ", (1, 0, 2, 3)),
]


def generate():
    cases = []
    for study, specs in (("browser", BROWSER), ("science", SCIENCE)):
        for f, form in enumerate("AB"):
            for pair, spec in enumerate(specs, 1):
                titles, *data, choices, permutation = spec
                indices = permutation if f else range(len(choices))
                case = dict(id=f"{study}-{form}{pair}", study=study, form=form,
                            pair=pair, title=titles[f])
                if study == "browser":
                    case["rows"] = [dict(name=f"Run {k}", auto=data[0][i] == "P")
                                    for k, i in enumerate(indices, 1)]
                else:
                    base, increments = data
                    case["models"] = [["Pine", "Oak"], ["Birch", "Ash"]][f]
                    case["base"] = base
                    case["rows"] = [dict(name=f"Checkpoint {k}", j=increments[i][0], m=increments[i][1])
                                    for k, i in enumerate(indices, 1)]
                case["truth"] = [choices[i] in "PJ" for i in indices]
                case["states"] = build_table(case)
                cases.append(case)
    return cases


if __name__ == "__main__":
    FILE.write_text(json.dumps(generate(), separators=(",", ":")) + "\n", encoding="utf-8")
