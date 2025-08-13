#!/bin/bash

BIDSDIR="/Users/acionca/data/Trajectory/bids/Trajectory"
DERIVATIVES="$BIDSDIR/derivatives"

#/fmriprep-25.1.4

# MRIQC on raw data
docker run --read-only --tmpfs /run --tmpfs /tmp -it --rm \
-v $BIDSDIR:/data:ro \
-v $DERIVATIVES/mriqc-raw:/out \
nipreps/mriqc:latest /data /out participant \
--fd_thresh 0.5
# --participant_label 001 002 003