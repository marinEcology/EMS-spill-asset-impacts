from opendriftInitFunctions_OL_HighRes import *

# run manually in groups of 6: 0-11 currents, oiltype-oiltype2
for ss in spillSites:
  runForSpecificCurrentsFile(0,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(0,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(1,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(1,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(2,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(2,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(3,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(3,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(4,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(4,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(5,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(5,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(6,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(6,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(7,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(7,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(8,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(8,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(9,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(9,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(10,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(10,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(11,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType, spillDuration,randPosFactor)
  runForSpecificCurrentsFile(11,inputFolder, outputFolder, windFileName, waveFileName, ss, oilType2, spillDuration,randPosFactor)

  #runForSpecificCurrentsFile(11,inputFolder, outputFolder, windFileName, ss, oilType2, spillDuration,randPosFactor)
  #for ss in spillSites:
#  runForAllCurrents(inputFolder, outputFolder, windFileName, ss, oilType, spillDuration)
#  runForAllCurrents(inputFolder, outputFolder, windFileName, ss, oilType2, spillDuration)
