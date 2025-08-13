from genericpath import isfile
import os
import os.path as op

import numpy as np
import pandas as pd

from datetime import datetime
import time

# fmriprep-docker /Users/acionca/data/CovidCog /Users/acionca/data/CovidCog/derivatives/fmriprep-24.1.1 participant --skip_bids_validation --participant-label sub-HC05 -w /tmp/fmriprep -d fmriprep="/Users/acionca/data/CovidCog/derivatives/fmriprep-24.1.1" --use-syn-sdc --fs-license-file $FREESURFER_HOME/license.txt


def run_fmriprep(bidsdir, savedir, options):
    """
    Run fMRIPrep on the specified BIDS directory.

    Parameters:
    - bidsdir: str, path to the BIDS directory
    - savedir: str, path to save the output
    - options: str, additional command line options for fMRIPrep
    """

    os.system(f"fmriprep-docker {bidsdir} {savedir} participant {options}")


def main():
    bidsdir = "/Users/acionca/data/CovidCog"
    bidsdir = "/Users/acionca/data/Trajectory/bids/Trajectory"
    savedir = op.join(bidsdir, "derivatives", "fmriprep-25.1.4")
    fs_dir = op.join(bidsdir, "derivatives", "freesurfer")

    n_parallel = 2

    if not op.isdir(savedir):
        os.makedirs(savedir)

    if not op.isfile(op.join(savedir, "participants.tsv")):
        part_df = pd.DataFrame(
            columns=["participant_id", "ses", "group", "fmriprep", "runtime"]
        )
    else:
        part_df = pd.read_csv(op.join(savedir, "participants.tsv"), sep="\t")

    all_subs = sorted([d for d in os.listdir(bidsdir) if "sub" in d])
    part_df["participant_id"] = all_subs

    for sub in all_subs:
        sub_fltr = part_df["participant_id"] == sub

        if "HC" in sub:
            part_df.loc[sub_fltr, "group"] = "HC"
        elif "Covp" in sub:
            part_df.loc[sub_fltr, "group"] = "Cov"
        elif "Trajp" in sub:
            part_df.loc[sub_fltr, "group"] = "Traj"
        else:
            part_df.loc[sub_fltr, "group"] = "Unknown"

        # Check if fMRIPrep has already been run for this participant
        already_done = part_df.loc[sub_fltr, "fmriprep"].values[0] == 1
        if already_done:
            continue
        elif part_df.loc[sub_fltr, "fmriprep"].values[0] == 0:
            print(f"There was an error with {sub}. Please check the logs.")
            continue

        print(f"Processing {sub}, do you wish to continue?")
        print("-" * 40)
        time.sleep(30)

        options = [
            f"--participant-label {sub}",
            "--skip_bids_validation",
            "-w /tmp/fmriprep",
            f"-d fmriprep={savedir}",
            # "--use-syn-sdc",
            "--fs-license-file $FREESURFER_HOME/license.txt",
            "-i nipreps/fmriprep",
            f"--fs-subjects-dir {fs_dir}",
            "--md-only-boilerplate",
            "--fs-no-resume",
        ]
        options = " ".join(options)

        t_start = datetime.now()

        # Run fMRIPrep
        run_fmriprep(bidsdir, savedir, options)

        lastlog = os.listdir(op.join(savedir, sub, "log"))[-1]
        crash_loc = os.listdir(op.join(savedir, sub, "log", lastlog))

        if len(crash_loc) > 1:
            part_df.loc[sub_fltr, "fmriprep"] = 0
            print(f"fMRIPrep failed for {sub}. Check logs at {crash_loc[0]}")
        else:
            part_df.loc[sub_fltr, "fmriprep"] = 1

            t_stop = datetime.now()
            runtime = t_stop - t_start

            part_df.loc[sub_fltr, "runtime"] = (
                runtime.seconds / 3600
            )  # Store runtime in hours

        part_df.to_csv(op.join(savedir, "participants.tsv"), sep="\t", index=False)
        print("-" * 40)
        print(f"\tDone processing {sub} !")
        print("-" * 40)


if __name__ == "__main__":
    main()
