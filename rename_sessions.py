from curses.ascii import isdigit
import os
import os.path as op

from nilearn.interfaces import bids


def main():
    # bidsdir = "/Users/acionca/data/Trajectory/bids/Trajectory"
    bidsdir = "/Users/acionca/data/CovidCog/derivatives/fmriprep-25.1.4"
    # bidsdir = "/Users/acionca/data/CovidCog"

    sublist = [sub for sub in os.listdir(bidsdir) if "sub-" in sub]
    sublist = [sub for sub in sublist if op.isdir(op.join(bidsdir, sub))]

    # Filtering existing Covp and HC subfolders
    sublist = [sub for sub in sublist if "Covp" not in sub]
    sublist = [sub for sub in sublist if not op.isdir(op.join(bidsdir, sub, "ses-6m"))]

    all_files = [
        bids.get_bids_files(bidsdir, sub_label=sub.split("-")[-1]) for sub in sublist
    ]

    for sub, file_list in zip(sublist, all_files):
        print(sub)

        print(sub.split("-")[-1])
        # all_files = bids.get_bids_files(bidsdir, sub_label=sub.split("-")[-1])
        # # all_files = bids.get_bids_files(bidsdir, filters=[("sub", sub.split("-")[-1])])
        print(f"Found {len(file_list)} files for {sub}")

        ses = "ses-6m"
        sub_NoSes = sub.replace("-P", "-Covp")
        sub_NoSes = sub_NoSes.replace("-HC", "-Covhc")
        if "P2" in sub:
            ses = "ses-1y"
            sub_NoSes = sub_NoSes.replace("P2", "")

        for f in file_list:
            print(f)
            if "figures" in f:
                rename_f = f.replace(f"{sub}/", f"{sub_NoSes}/")
            else:
                rename_f = f.replace(f"{sub}/", f"{sub_NoSes}/{ses}/")
            rename_f = rename_f.replace(f"{sub}_", f"{sub_NoSes}_{ses}_")

            print(f"\t-> {rename_f}")
            os.makedirs(op.dirname(rename_f), exist_ok=True)
            os.system(f"mv {f} {rename_f}")

        if op.isdir(op.join(bidsdir, sub, "log")):
            print(f"moving logs: {op.join(bidsdir, sub, "log")} {op.join(bidsdir, sub_NoSes, "log")}")
            os.system(f"mv {op.join(bidsdir, sub, "log")} {op.join(bidsdir, sub_NoSes, "log")}")


if __name__ == "__main__":
    main()
