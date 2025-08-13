#!/bin/bash

DERIVATIVES=/Users/acionca/data/CovidCog/derivatives
DERIVATIVES=/Users/acionca/data/Trajectory/bids/Trajectory/derivatives

###################################
### Tentative of manual reports ###
###################################

SUBJECTS_DIR=$DERIVATIVES/freesurfer
SAVEDIR=$DERIVATIVES/check_FS_output
# SUBJ=sub-Covp012

if [ ! -d $SAVEDIR ]; then
    mkdir -p $SAVEDIR
fi

for SUBJ in $(ls $SUBJECTS_DIR | grep sub-); do
    freeview \
    -v $SUBJECTS_DIR/$SUBJ/mri/orig.mgz \
    -v $SUBJECTS_DIR/$SUBJ/mri/brainmask.mgz:colormap=jet:colorscale=0,1:opacity=0.3 \
    -f $SUBJECTS_DIR/$SUBJ/surf/lh.pial:edgecolor='255,0,0' \
    -f $SUBJECTS_DIR/$SUBJ/surf/rh.pial:edgecolor='255,0,0' \
    -ss $SAVEDIR/$SUBJ.png
done

####################################
### Automated reports using fsqc ###
####################################

# python run_fsqc \
# --subjects_dir $DERIVATIVES/freesurfer \
# --output_dir $DERIVATIVES/freesurfer-qa \
# --screenshots \
# --skip-existing