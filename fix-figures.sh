#!/bin/bash

BIDSDIR=/Users/acionca/data/CovidCog
# BIDSDIR=/Users/acionca/data/Trajectory/bids/Trajectory

DERIVATIVES=$BIDSDIR/derivatives/fmriprep-25.1.4

for sub in $(ls -d $DERIVATIVES/*/ | grep sub-); do
    mkdir -p "${sub}figures"

    for ses in $(ls -d "${sub}ses-"* | grep ses-); do
        if [ -d "${ses}/figures" ]; then
            echo "  Processing ${ses}/figures"
            mv "${ses}/figures/*" "${sub}figures/"
        fi
    done

    if [ -d "${sub}figures/figures" ]; then
        echo "  ${sub}figures/figures exists"
        mv "${sub}figures/figures/"* "${sub}figures/"
        rm -r "${sub}figures/figures"
    fi
done