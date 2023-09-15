#!/usr/bin/env python3
### Transform data distribution into statistics data

import json
import io
import math
import matplotlib.cbook as cbook
import matplotlib.colors as col
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import os
# from os import path
import pandas as pd
import re
import string
import sys

### local import
import utils





##########
########## Parsing utils
##########

OPERATIONS_SORTED_LIST = [
    ("avg",  lambda x: sum([v for v in x]) / len(x) if len(x) > 0 else np.nan),
    ("std",  lambda x: np.std(x)                    if len(x) > 0 else np.nan),
    ("min",  lambda x: x[0]                         if len(x) > 0 else np.nan),
    ("1th",  lambda x: quantile(x, 0.01)            if len(x) > 0 else np.nan),
    ("5th",  lambda x: quantile(x, 0.05)            if len(x) > 0 else np.nan),
    ("10th", lambda x: quantile(x, 0.10)            if len(x) > 0 else np.nan),
    ("25th", lambda x: quantile(x, 0.25)            if len(x) > 0 else np.nan),
    ("50th", lambda x: quantile(x, 0.50)            if len(x) > 0 else np.nan),
    ("75th", lambda x: quantile(x, 0.75)            if len(x) > 0 else np.nan),
    ("90th", lambda x: quantile(x, 0.90)            if len(x) > 0 else np.nan),
    ("95th", lambda x: quantile(x, 0.95)            if len(x) > 0 else np.nan),
    ("99th", lambda x: quantile(x, 0.99)            if len(x) > 0 else np.nan),
    ("max",  lambda x: x[len(x) - 1]                if len(x) > 0 else np.nan),
    ]


# quantile function with ordered list (much faster than np.quantile)
# From https://stackoverflow.com/questions/2374640/how-do-i-calculate-percentiles-with-python-numpy
def quantile(N, percent, key=lambda x:x):
    """
    Find the quantile of a list of values.

    @parameter N - is a list of values. Note N MUST BE already sorted.
    @parameter percent - a float value from 0.0 to 1.0.
    @parameter key - optional key function to compute value from each element of N.

    @return - the quantile of the values
    """
    if not N:
        return None
    k = (len(N)-1) * percent
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return key(N[int(k)])
    d0 = key(N[int(f)]) * (c-k)
    d1 = key(N[int(c)]) * (k-f)
    return d0+d1

### Add a column to a dataframe per stat function for a given distribution
def addStatsColumns(df, columnPrefix, distribution):
    sortedDistribution = sorted(distribution)
    for label, function in OPERATIONS_SORTED_LIST:
        column = "{} {}".format(columnPrefix, label)
        df[column] = function(sortedDistribution)





##########
########## Parsing
##########

def parseBaselinesGeneric(csvPrefix, parameterKey, system, dataDir, latencyFactor=10**3, withByteRate=False):
    """
    The input dataDir contains one directory per workload/payload, each of which contains
    one json file per run. Generates a csv with header
    ",system,workload|payload,[op stats],[lat stats]". One row per workload|payload.
    """

    ### Find dirs that have the right prefix
    # dataDirPath = os.path.join(os.path.dirname(sys.argv[0]), dataDir)
    dataDirPath = os.path.abspath(dataDir)
    dirs = []
    with os.scandir(dataDirPath) as it:
        for entry in it:
            if entry.name.startswith(parameterKey) and entry.is_dir():
                dirs.append(entry.path)
    dirs = sorted(dirs)

    ### Parse the dirs to load all jsons
    allData = {}
    for dirPath in dirs:
        dirName = os.path.basename(dirPath)
        parameter = re.sub("{}-".format(parameterKey), "", dirName)
        parameter = int(parameter)

        ### Fill data structure with each run's json
        allData[parameter] = []
        with os.scandir(dirPath) as it:
            # print(dirPath)
            for entry in it:
                if entry.name.endswith('.json') and entry.is_file():
                    # print("{}/{}".format(dirPath,entry.name))
                    with open(entry.path) as f:
                        allData[parameter].append(json.load(f))

    ### Fill dataframe used for csv output
    dfOut = pd.DataFrame()
    for parameterIndex, parameter in enumerate(allData):
        # Make a row per parameter value and fill it with many stats
        dfRow = pd.DataFrame(index=[parameterIndex])
        dfRow["system"] = system
        dfRow[parameterKey] = parameter

        ### Add the average throughput column, the only one available :(
        throughputs = []
        for run in allData[parameter]:
            throughputs.append(run["throughput-avg"])
        # dfRow["op avg"] = np.mean(throughputs)
        dfRow["tx avg"] = np.mean(throughputs) # We use tx, not op, in Carbon

        ### Aggregate all latency values and add a column per stat function
        latencies = []
        for run in allData[parameter]:
            for singleValue in run["latency"]:
                # Uniformize units: seconds -> milliseconds
                latencies.append(singleValue * latencyFactor)
        addStatsColumns(dfRow, "lat", latencies)

        dfOut = pd.concat([dfOut, dfRow])

    fileOut = utils.DIR_STATS + "/{}-{}.csv".format(csvPrefix, system)
    dfOut.to_csv(fileOut)
    print("Generated {}".format(fileOut))



#####
##### Main
#####

if __name__ == "__main__":
    ### Comma plot
    parseBaselinesGeneric("comma", "workload", "fastpay", "agg-data-hatchery/comma-64-fastpay", latencyFactor=10**(-3)) # fastpay results are in microsec

    ### System sizes plot
    for size in ["16", "32"]:
        parseBaselinesGeneric("system-{}".format(size), "system", "fastpay", "agg-data-hatchery/system-sizes-fastpay-{}".format(size), latencyFactor=10**(-3)) # fastpay results are in microsec
