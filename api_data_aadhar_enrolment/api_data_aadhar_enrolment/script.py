import csv
import glob
import os
from collections import defaultdict


def main() -> None:
    base_dir = os.path.dirname(os.path.abspath(__file__))
    pattern = os.path.join(base_dir, "api_data_aadhar_enrolment_*.csv")
    files = sorted(glob.glob(pattern))

    if not files:
        raise SystemExit(f"No enrolment CSV files found matching: {pattern}")

    total_by_pincode_state: dict[tuple[str, str], int] = defaultdict(int)

    required_cols = {
        "state",
        "pincode",
        "age_0_5",
        "age_5_17",
        "age_18_greater",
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
                a0 = int(row["age_0_5"] or 0)
                a1 = int(row["age_5_17"] or 0)
                a2 = int(row["age_18_greater"] or 0)
                total_by_pincode_state[(pincode, state)] += a0 + a1 + a2

    out_path = os.path.join(base_dir, "pincode_total_enrollment.csv")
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
