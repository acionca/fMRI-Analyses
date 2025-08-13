from genericpath import isfile
import os
import os.path as op

import pandas as pd

from joblib import Parallel, delayed

from nilearn.interfaces import bids


def run_fs(path_to_t1w: str, fs_dir: str, path_to_mask: str):
    sub = "sub-" + bids.parse_bids_filename(path_to_t1w)["sub"]
    brainmask = op.join(path_to_mask, sub, f"{sub}_desc-brain_mask.nii.gz")

    if op.isdir(op.join(fs_dir, sub)):
        print("FreeSurfer directory already exists for", sub)

        if op.isfile(op.join(fs_dir, sub, "scripts", "recon-all.done")):
            print("FreeSurfer recon-all already done for", sub)
        else:
            os.system(
                f"recon-all -s {sub} -all -xmask {brainmask} -mprage -sd {fs_dir}"
            )
            # !recon-all -s {sub} -all -threads 4 -xmask {brainmask} -mprage -sd {sub_dir}
    else:
        os.system(
            f"recon-all -s {sub} -i {path_to_t1w} -all -xmask {brainmask} -mprage -sd {fs_dir}"
        )
    return 1


def fs_summary(fs_dir: str):
    all_fs_sub = sorted([f for f in os.listdir(fs_dir) if "sub" in f])

    # if op.isfile(op.join(fs_dir, "freesurfer_summary.csv")):
    #     fs_summary_df = pd.read_csv(op.join(fs_dir, "freesurfer_summary.csv"))
    # else:
    fs_summary_df = pd.DataFrame(columns=["sub", "fs_done", "last_message", "runtime"])
    fs_summary_df["sub"] = all_fs_sub

    for i, row in fs_summary_df.iterrows():
        sub = row["sub"]
        row_dir = op.join(fs_dir, sub)
        # if not op.exists(op.join(sub_dir, "stats", "aseg.stats")):
        if not op.exists(op.join(row_dir, "scripts", "recon-all.done")):
            fs_summary_df.loc[row.name, "fs_done"] = False
            # fs_summary_df.loc[row.name, "last_message"] = "No aseg.stats file found"
        else:
            fs_summary_df.loc[row.name, "fs_done"] = True
            # fs_summary_df.loc[row.name, "last_message"] = "All good"

        with open(op.join(row_dir, "scripts", "recon-all.log")) as f:
            lines = f.readlines()
            runtime_str = lines[-2].split(" ")[-1]

            if runtime_str != "\n":
                fs_summary_df.loc[row.name, "runtime"] = float(runtime_str)
            else:
                fs_summary_df.loc[row.name, "last_message"] = " ".join(lines[-5:])

    fs_summary_df.to_csv(op.join(fs_dir, "freesurfer_summary.csv"), index=False)


def main():
    # path_to_data = "/Users/acionca/data/CovidCog"
    path_to_data = "/Users/acionca/data/Trajectory/bids/Trajectory"
    sub_dir = op.join(path_to_data, "derivatives", "freesurfer")
    n_jobs = 8

    REMOVE_CSF = False

    all_t1w = bids.get_bids_files(
        path_to_data,
        file_tag="T1w",
        file_type="nii.gz",
        sub_label="*",
        modality_folder="anat",
        filters=None,
    )

    path_to_degado = op.join(path_to_data, "derivatives", "degado")
    os.makedirs(path_to_degado, exist_ok=True)

    print("Skullstripping ...")
    for rawt1 in all_t1w:
        sub = "sub-" + bids.parse_bids_filename(rawt1)["sub"]

        os.makedirs(op.join(path_to_degado, sub), exist_ok=True)

        skullstripped = op.join(
            path_to_degado,
            sub,
            f"{sub}_desc-skullstripped{'NoCSF'*REMOVE_CSF}_T1w.nii.gz",
        )
        brainmask = op.join(path_to_degado, sub, f"{sub}_desc-brain_mask.nii.gz")

        if not op.isfile(skullstripped):
            # !mri_synthstrip --no-csf -i {rawt1} -m {brainmask} -o {skullstripped}
            os.system(
                f"mri_synthstrip {'--no-csf '*REMOVE_CSF}-i {rawt1} -m {brainmask} -o {skullstripped}"
            )

    print("Running FreeSurfer ...")
    os.makedirs(sub_dir, exist_ok=True)

    parallel = Parallel(n_jobs=n_jobs)  # , return_as="generator")
    parallel(delayed(run_fs)(rawt1, sub_dir, path_to_degado) for rawt1 in all_t1w)

    fs_summary(sub_dir)


if __name__ == "__main__":
    main()
