#!/bin/bash
# Build CMEMS current files for the fixed-rule dates (summers 1 Jul, winters 6 Jan, Ministry sea states) + waves
cd /data/iberenshtein/oil_figs/ext
P=/data/iberenshtein/micromamba/envs/opendrift/bin/python
mkdir -p currents logs waves
$P -u fetch_waves.py 2006-12-01 2026-03-31 waves/cmems_mod_glo_wav_my_0.2deg_PT3H-i_2006_2026.nc > logs/waves.log 2>&1 &
DATES=""
for y in 2007 2008 2009 2010 2011 2012 2013 2014 2015 2016 2021 2022 2023 2024 2025; do DATES="$DATES ${y}0106 ${y}0701"; done
DATES="$DATES 20070925 20080126 20080717 20101209"
echo $DATES > logs/fixed_dates.txt
build() { [ -s currents/currents$1_42_days.nc ] || $P -u build_cmems_currents.py $1 currents > logs/cur_$1.log 2>&1; echo "$1 $(tail -c 120 logs/cur_$1.log | tr '\n' ' ')" >> logs/cur_done.txt; }
export -f build; export P
echo $DATES | tr ' ' '\n' | grep . | xargs -P 3 -I{} bash -c 'build {}'
wait
echo ALLDONE >> logs/cur_done.txt
