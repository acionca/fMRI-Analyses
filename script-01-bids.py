import os
import os.path as op
import pandas as pd
import pydicom


def filter_modality(
    dcm_folder,
    include_list=["t2w", "dwi_dti", "mprage", "fmap", "func_bold"],
    exclude_list=["TENSOR", "ColFA", "ADC", "TRACEW", "FA"],
):

    should_include = False
    should_exclude = False

    for incl in include_list:
        if incl.lower() in dcm_folder.lower():
            should_include = True

    for excl in exclude_list:
        if excl.lower() in dcm_folder.lower():
            should_exclude = True

    return should_include and not should_exclude


def rename_dicom_header(dcm_file):
    ds = pydicom.dcmread(dcm_file)
    ds.PatientID = str(ds.PatientName)
    ds.save_as(dcm_file)
    return str(ds.PatientName)


def fix_participant_tsv(path_to_participant_tsv):

    part_df = pd.read_csv(path_to_participant_tsv, sep="\t")
    part_id = part_df["participant_id"].values

    cov_mask = ["covp" in p.lower() for p in part_id]
    traj_mask = ["trajp" in p.lower() for p in part_id]

    part_df.loc[cov_mask, "group"] = "Cov"
    part_df.loc[traj_mask, "group"] = "Traj"

    part_df.to_csv(path_to_participant_tsv, sep="\t", index=False)


def main():
    dicom_dir = "/Users/acionca/data/Trajectory/TRAJ-EXPORT-250806"
    bidsdir = "/Users/acionca/data/Trajectory/bids"

    os.makedirs(bidsdir, exist_ok=True)
    heudiconv_cmd = [
        "heudiconv ",
        "-f reproin.py ",
        "-b ",
        "--ses 4y ",
        "--minmeta ",
        "-o {bidsdir} ",
        "--locator Trajectory ",
        "--files {subdir}",
    ]
    heudiconv_cmd = " ".join(heudiconv_cmd)

    all_sub_folder = [
        d for d in os.listdir(dicom_dir) if op.isdir(op.join(dicom_dir, d))
    ]
    for sub_folder in all_sub_folder:
        print("sub folder", sub_folder)
        sub_path = op.join(dicom_dir, sub_folder)
        for seqname in os.listdir(sub_path):
            seqpath = op.join(sub_path, seqname)

            to_keep = filter_modality(seqpath)

            if not to_keep:
                os.system(f"rm -r {seqpath}")
                continue
            else:
                print(f"\tFixing dicom header for {op.basename(seqpath)}")

            sub = None
            if not op.isfile(seqpath):
                for f in os.listdir(seqpath):
                    sub = rename_dicom_header(op.join(seqpath, f))

        print(sub)
        subsplit = sub.split("^")[-1].lower()
        if "traj" in subsplit:
            subsplit = "traj" + subsplit.split("_")[-1]
        elif "cov" in subsplit:
            subsplit = "cov" + subsplit.split("_")[-1]

        sub = "sub-{}".format(subsplit)

        # Renaming original dicom files including sub label
        if op.isfile(f"{sub_path}.7z"):
            os.rename(
                f"{sub_path}.7z", sub_path.replace(sub_folder, f"{sub}-DICOM" + ".7z")
            )

        if op.isdir(op.join(bidsdir, "Trajectory", sub)):
            print(f"Sub {sub} already exists in BIDS directory, skipping.")
            continue

        os.system(heudiconv_cmd.format(bidsdir=bidsdir, subdir=sub_path))

        # Removing the original dicom folder after conversion
        # os.system(f"rm -r {sub_path}")

    # Fixing the participants.tsv file with group labels
    fix_participant_tsv(op.join(bidsdir, "Trajectory", "participants.tsv"))


if __name__ == "__main__":
    main()
