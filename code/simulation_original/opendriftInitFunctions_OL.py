##(OpenDrift version 1.14.8)
##python 3.12
##pip 23.3.1
from datetime import timedelta

from dask.local import release_data
from opendrift.readers import reader_netCDF_CF_generic
from opendrift.models.openoil import OpenOil
from opendrift.models.oceandrift import OceanDrift
#from IPython.display import clear_output
from collections import namedtuple
import os
import glob
import gc
import numpy as np
from random import sample
import random


SpillSite = namedtuple('Spillsite', ['name', 'lon', 'lat', 'z'])

# parameters
spillSites = [SpillSite(name='E54', lon=33.8529, lat=32.2637, z=-700),
              SpillSite(name='E65', lon=34.063029, lat=31.923470, z=-700),
              SpillSite(name='H', lon=33.419625, lat=33.066910, z=-1300),
              SpillSite(name='I', lon=33.860217, lat=33.353644, z=-1600),
              SpillSite(name='G', lon=33.346193, lat=32.717234, z=-1050),
              SpillSite(name='Tamar', lon=34.010577, lat=33.000471, z=-1350)]
#spillSites = [SpillSite(name='Tamar', lon=33.9514, lat=33.0783, z=-1422)]
inputFolder = 'D:\\Assaf_Igal_currents_storage\\'
outputFolder = 'C:\\Users\\olapidot\\Oil_spills_extents\\output\\Large_spill'
outFileNameSuffix = ''
windFileName = 'WindData.nc'
waveFileName = 'cmems_mod_glo_wav_my_0.2deg_PT3H-i_1772748068516.nc'
oilType = ['SABLE ISLAND CONDENSATE']
oilType2=['GENERIC MEDIUM CRUDE']
spillDuration = 14*24
hourlyRelaese=100 # cubic meter (m3) per hour # 1 for 300 tons scenario #10 for 3000 tons scenario #100 for 3000 tons scenario
numOfDroplets = 3000
randPosFactor = 0

def initModel(inputFolder, outputFolder, windFileName,waveFileName, currentsFileName, spillSite, oilType, spillDuration, outFileNameSuffix, numOfDroplets, randPosFactor):
  gc.collect() # Manually trigger garbage collection
  o = OpenOil(loglevel=20)  # Set loglevel to 0 for debug information
  reader_wind = reader_netCDF_CF_generic.Reader(inputFolder+windFileName)
  reader_wave = reader_netCDF_CF_generic.Reader(inputFolder + waveFileName)
  reader_currentHighRes = reader_netCDF_CF_generic.Reader(inputFolder+"highRes/"+currentsFileName)
  reader_currentLowRes = reader_netCDF_CF_generic.Reader(inputFolder+"lowRes/"+currentsFileName)
  #o.add_reader(reader_currentHighRes, first=True)
  #o.add_reader(reader_currentLowRes, first=False)
  o.add_reader(reader_currentLowRes)
  o.add_reader(reader_wind)
  o.add_reader(reader_wave)
  o.set_config('drift:vertical_mixing', True)
  o.set_config('seed:droplet_diameter_min_subsea', 0.000001)
  o.set_config('seed:droplet_diameter_max_subsea', 0.0005)
  o.set_config('general:seafloor_action', 'deactivate')
  o.set_config('general:use_auto_landmask', True) ##OL addition
  o.set_config('general:coastline_action', 'stranding') ##OL addition
  o.set_config('processes:biodegradation', True)
  o.set_config('biodegradation:method', 'Adcroft')
  o.set_config('drift:horizontal_diffusivity', 1)

  time = [reader_currentLowRes.start_time,
          reader_currentLowRes.start_time + timedelta(hours=spillDuration)]
  o.seed_elements(lon=(spillSite.lon+random.uniform(-randPosFactor, randPosFactor)), lat=(spillSite.lat+random.uniform(-randPosFactor, randPosFactor)), radius=50, number=numOfDroplets,
                  time=time, z=spillSite.z, oil_type=oilType, m3_per_hour=hourlyRelaese)
  return o

def runModel(o, inputFolder, outputFolder, windFileName, waveFileName, currentsFileName, spillSite, oilType, spillDuration, outFileNameSuffix, numOfDroplets,
             mask_falttened=None): ##OL addition
  outName = spillSite.name+"_"+oilType+"_"+currentsFileName[8:-3]+outFileNameSuffix #hardcoded

  if o.result is not None:
    if 'trajectory' in o.result and 'dtype' not in o.result.trajectory.attrs:
      o.result.trajectory.attrs['dtype'] = 'int32'

  o.run(outfile=outputFolder+outName+'_drift.nc')
  #o.plot(fast=True,filename=outputFolder+outName+'_plot')
  #o.animation(fast=True, filename=outputFolder+outName+'_animation.mp4')
  #o.plot_oil_budget(filename=outputFolder+outName+'_budget')
  #o.animate_vertical_distribution(filename=outputFolder+outName+'_vertical.mp4')
  ## snow
  #reader_wind = reader_netCDF_CF_generic.Reader(inputFolder + windFileName)
  #reader_wave = reader_netCDF_CF_generic.Reader(inputFolder + waveFileName)
  #reader_currentLowRes = reader_netCDF_CF_generic.Reader(inputFolder + "lowRes/" + currentsFileName)

  #numOfDroplets = numOfDroplets + 13

  #lon0_flattened = np.asarray(o.get_property("lon")[0]).flatten()
  #lat0_flattened = np.asarray(o.get_property("lat")[0]).flatten()
  #z0_flattened = np.asarray(o.get_property("z")[0]).flatten()

  # Build mask: True where there are NaNs (inactive particles)
  #mask_flattened = np.isnan(lon0_flattened)

  # Indices of active particles
  #false_indices = np.where(~mask_flattened)[0]

  # Randomly sample particles
  #sampled_indices = np.random.choice(false_indices, numOfDroplets, replace=False)

  # Time
  #time0 = np.array(o.get_time_array())[0]


  #sampled_lon = lon0_flattened[sampled_indices]
  #sampled_lat = lat0_flattened[sampled_indices]
  #sampled_z = z0_flattened[sampled_indices]
  #timeIndices = sampled_indices // numOfDroplets
  #sampled_time = time0[timeIndices]

  #sampled_lon = sampled_lon
  #sampled_lat = sampled_lat
  #sampled_z = sampled_z
  #sampled_z = sampled_z-1 # if z=0 the terminal velocity does not work
  #sampled_z = sampled_z # if z=0 the terminal velocity does not work
  #sampled_time = sampled_time.flatten()

  #oSnow = OceanDrift(loglevel=20)  # Set loglevel to 0 for debug information
  #oSnow.add_reader(reader_currentHighRes, first=True)
  #oSnow.add_reader(reader_currentLowRes, first=False)
  #oSnow.add_reader(reader_currentLowRes)
  #oSnow.add_reader(reader_wind)
  #oSnow.add_reader(reader_wave)
  #oSnow.set_config('general:seafloor_action', 'deactivate')
  #oSnow.seed_elements(lon=sampled_lon, lat=sampled_lat,number=numOfDroplets,
  #                  time=sampled_time, z=sampled_z, terminal_velocity=-100/(24*3600))
  #oSnow.run(outfile=outputFolder+'snow/'+outName+'_drift.nc')
  #oSnow.plot(fast=True,filename=outputFolder+'snow/'+outName+'_plot')

def runForAllCurrents(inputFolder, outputFolder, windFileName, waveFileName, spillSite, oilType, spillDuration):
  file_pattern = 'currents* .nc'
  file_paths = glob.glob(os.path.join(inputFolder, file_pattern))
  file_names = [os.path.basename(file_path) for file_path in file_paths]
  for currentsFileName in file_names:
    o = initModel(inputFolder, outputFolder, windFileName, waveFileName, currentsFileName, spillSite, oilType, spillDuration, outFileNameSuffix, numOfDroplets)
    runModel(o, inputFolder, outputFolder, windFileName, waveFileName, currentsFileName, spillSite, oilType, spillDuration, outFileNameSuffix, numOfDroplets)

def runForSpecificCurrentsFile(currentInd, inputFolder, outputFolder, windFileName, waveFileName, spillSite, oilType, spillDuration, randPosFactor):
  oilType = random.choice(oilType)
  file_pattern = 'currents*.nc'
  file_paths = glob.glob(os.path.join(inputFolder+"highRes/", file_pattern))
  file_names = [os.path.basename(file_path) for file_path in file_paths]
  currentsFileName = file_names[currentInd]
  o = initModel(inputFolder, outputFolder, windFileName,waveFileName, currentsFileName, spillSite, oilType, spillDuration,outFileNameSuffix, numOfDroplets, randPosFactor)
  runModel(o, inputFolder, outputFolder, windFileName, waveFileName, currentsFileName, spillSite, oilType, spillDuration,outFileNameSuffix, numOfDroplets)
