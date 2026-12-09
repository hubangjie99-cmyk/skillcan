"""Reserve one physical parcel in the team's shared register, before OMS create."""
import argparse
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


def reserve(root, parcel, number):
    if not root.is_dir() or not (root / ".team-parcel-register").is_file():
        raise ValueError("Shared register unavailable or missing team marker")
    if not parcel.strip() or not re.fullmatch(r"J\d{8}[a-zA-Z]+\d{2}", number):
        raise ValueError("Invalid physical parcel key or customer order number")
    record = {"parcel": parcel, "number": number,
              "time": datetime.now(timezone.utc).isoformat()}
    for prefix, key in (("parcel", parcel), ("number", number.casefold())):
        marker = root / (prefix + "-" + hashlib.sha256(key.encode()).hexdigest())
        try:
            marker.mkdir()
        except FileExistsError:
            print("HOLD: existing reservation; reconcile register and OMS")
            return 2
        # An interrupted write deliberately leaves a blocking marker.
        (marker / "record.json").write_text(json.dumps(record, ensure_ascii=False),
                                             encoding="utf-8")
    print("RESERVED: query OMS before create")
    return 0


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("shared_register", type=Path)
    parser.add_argument("physical_parcel_key")
    parser.add_argument("customer_order_number")
    args = parser.parse_args()
    sys.exit(reserve(args.shared_register, args.physical_parcel_key,
                     args.customer_order_number))
