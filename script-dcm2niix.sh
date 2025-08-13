#!/bin/bash

TRAJDIR="/Users/acionca/data/Trajectory"
EXPORTDIR=$TRAJDIR/TRAJ-EXPORT-250806

NIFTIDIR=$TRAJDIR/nifti
BIDSDIR=$TRAJDIR/bids

# /Users/acionca/data/Trajectory/bids/Trajectory/sub-P093
BIDSSUBDIR=$BIDSDIR/Trajectory

mkdir -p $NIFTIDIR
mkdir -p $BIDSDIR

# dcm2niix -ba n -z o -i y -f sub-%n/sub-%n_%c_%p_echo-%e  -o $NIFTIDIR $EXPORTDIR

heudiconv -f reproin.py -b --ses 4y --minmeta -o $BIDSDIR --locator Trajectory --files $EXPORTDIR
# heudiconv -f reproin --command ls -o $BIDSDIR --files $EXPORTDIR