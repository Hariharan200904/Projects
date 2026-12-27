"""Download OULAD and save it as CSV files in data/oulad.

Uses the copy published on GitHub by the dataset's first author
(https://github.com/jakubkuzilek/oulad, CC BY 4.0). The original is at
https://analyse.kmi.open.ac.uk/open-dataset. If you download it from there,
unzip it into data/oulad and skip this script.
"""

import urllib.request
from pathlib import Path

import rdata

SOURCE = "https://raw.githubusercontent.com/jakubkuzilek/oulad/master/data/"
FILES = {
    "course": "courses",
    "student": "studentInfo",
    "student_registration": "studentRegistration",
    "vle": "vle",
    "student_vle": "studentVle",
}


def main(folder="data/oulad"):
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    for name, csv_name in FILES.items():
        print(f"Getting {csv_name}. The click data is large and can take several minutes.")
        path, _ = urllib.request.urlretrieve(f"{SOURCE}{name}.rda")
        table = rdata.read_rda(path)[name]
        table.to_csv(folder / f"{csv_name}.csv", index=False)
        Path(path).unlink()


if __name__ == "__main__":
    main()
