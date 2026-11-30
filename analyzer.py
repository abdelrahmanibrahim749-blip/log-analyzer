import sys
# analyzer.py - Login Log Analyzer (Step 6: handle messy input)

LOG_FILE = "sample_logs/login_events.log"
THRESHOLD = 5   # flag an IP if it has this many failures or more

def read_lines(path):
    """Open the log file and return a list of its non-empty lines."""
    lines = []
    with open(path, "r", encoding="utf-8") as file:
        for raw_line in file:
            line = raw_line.strip()
            if line:
                lines.append(line)
    return lines

def parse_line(line):
    """Split one log line into its parts.
    Return a dictionary, or None if the line is not in the expected format."""
    parts = line.split()

    # NEW: a good line has exactly 5 parts
    if len(parts) != 5:
        return None

    date = parts[0]
    time = parts[1]
    result = parts[2].upper()   # treat failed / Failed / FAILED the same

    # NEW: the result must be FAILED or SUCCESS
    if result not in ("FAILED", "SUCCESS"):
        return None

    # NEW: the 4th and 5th parts must start with "user=" and "ip="
    if not parts[3].startswith("user=") or not parts[4].startswith("ip="):
        return None

    user = parts[3].replace("user=", "")
    ip = parts[4].replace("ip=", "")

    return {"date": date, "time": time, "result": result, "user": user, "ip": ip}


def main():
       # Use the file name typed after "python analyzer.py", or the default one
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        path = LOG_FILE

    try:
        lines = read_lines(path)
    except FileNotFoundError:
        print(f"Error: could not find the log file '{path}'.")
        print("Check the file name, and run this from the log-analyzer folder.")
        return

    failed_by_ip = {}
    total_failed = 0
    total_success = 0
    skipped = 0   # NEW: how many lines we could not understand

    for line in lines:
        event = parse_line(line)

        # NEW: skip lines that are not in the expected format
        if event is None:
            skipped = skipped + 1
            continue   # jump to the next line

        ip = event["ip"]
        if event["result"] == "FAILED":
            total_failed = total_failed + 1
            failed_by_ip[ip] = failed_by_ip.get(ip, 0) + 1
        elif event["result"] == "SUCCESS":
            total_success = total_success + 1

    # Find the IPs that reach the threshold
    flagged = []
    for ip, count in failed_by_ip.items():
        if count >= THRESHOLD:
            flagged.append(ip)

    # Print the report
    print("=" * 40)
    print("LOGIN LOG REPORT")
    print("=" * 40)
    print(f"Total lines:       {len(lines)}")
    print(f"Failed logins:     {total_failed}")
    print(f"Successful logins: {total_success}")
    print(f"Skipped lines:     {skipped}")   # NEW

    print("\nFailed attempts per IP:")
    for ip, count in failed_by_ip.items():
        if ip in flagged:
            print(f"  {ip}: {count}   <-- FLAGGED")
        else:
            print(f"  {ip}: {count}")

    print(f"\nFlagged IPs ({THRESHOLD} or more failures): {len(flagged)}")
    if flagged:
        for ip in flagged:
            print(f"  - {ip}")
    else:
        print("  None")


if __name__ == "__main__":
    main()