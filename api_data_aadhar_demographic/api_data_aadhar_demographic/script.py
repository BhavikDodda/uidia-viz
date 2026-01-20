import csv
import glob
import os
from collections import defaultdict


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    pattern = os.path.join(base_dir, "api_data_aadhar_demographic_*.csv")
    files = sorted(glob.glob(pattern))

    if not files:
        raise SystemExit(f"No demographic CSV files found matching: {pattern}")

    total_by_pincode_state: dict[tuple[str, str], int] = defaultdict(int)

    required_cols = {
        "state",
        "pincode",
        "demo_age_5_17",
        "demo_age_17_",
    }

    for fp in files:
        with open(fp, "r", newline="", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            if not reader.fieldnames:
                raise SystemExit(f"Missing header in file: {fp}")

            missing = required_cols - set(reader.fieldnames)
            if missing:
                raise SystemExit(f"Missing columns {sorted(missing)} in file: {fp}")

            for row in reader:
                state = str(row["state"]).strip()
                pincode = str(row["pincode"]).strip()

                a1 = int(row["demo_age_5_17"] or 0)
                a2 = int(row["demo_age_17_"] or 0)

                total_by_pincode_state[(pincode, state)] += a1 + a2

    out_path = os.path.join(base_dir, "pincode_total_demographic.csv")
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["pincode", "state", "total_enrollment"])
        for pincode, state in sorted(total_by_pincode_state.keys()):
            writer.writerow([pincode, state, total_by_pincode_state[(pincode, state)]])

    print(f"Input files: {len(files)}")
    print(f"Unique pincode-state pairs: {len(total_by_pincode_state)}")
    print(f"Wrote: {out_path}")


if __name__ == "__main__":
    main()
