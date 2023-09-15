#!/usr/bin/env python3
# Parse logs of a fastpay run obtained from a hatchery

import glob
import json
#import numpy as np
import os
import re
import string
import sys


RUN_LENGTH = 120 # seconds

### subPattern is much slower than searchPattern so we keep them separate for fast search
latencyConfig = {}
latencyConfig['prefix'] = 'honest_client_'
latencyConfig['suffix'] = '.err'
latencyConfig['searchPattern'] = r' Transfer confirmed after '
latencyConfig['subPattern'] = r'^.* Transfer confirmed after ([0-9]+) us$'
# ex: [date INFO  client] Transfer confirmed after 1242209 us

throughputConfig = {}
throughputConfig['prefix'] = 'load-'
throughputConfig['suffix'] = '.out'
throughputConfig['searchPattern'] = r' throughput='
throughputConfig['subPattern'] = r'^.*throughput=([0-9]+) .*$'
throughputConfig['subPatternTimestamp'] = r'^\[([0-9]+)\] .*$'
# ex: [timestamp] orders=2106 in-flight=1053 throughput=1574 target-load=1562


def extract(dirName):
    ### Use relative directory name
    if not os.path.isdir(dirName):
        print("Not a directory: " + dirName)
    dirPath = os.path.relpath(dirName).rstrip('/') # remove righ-most slashes

    ### Get all useful files
    latencyFiles = glob.glob("{}/**/{}*{}".format(dirPath, latencyConfig['prefix'], latencyConfig['suffix']), recursive=True)
    throughputFiles = glob.glob("{}/**/{}*{}".format(dirPath, throughputConfig['prefix'], throughputConfig['suffix']), recursive=True)

    ### Throughput: each file contains a list of throughputs that must be averaged per file, then summed at the end to have the total run throughput
    ### Caveat: must remove the first few numbers, recompute run length, and trim latency dataset equivalently
    throughputs = []
    skippedRatios = []
    skipLinesThroughput = 1
    for filename in throughputFiles:
        lineNumber = 0
        throughputsPerFile = []

        with open(filename) as file:
            for line in file:
                line = line.strip() # Remove return character
                if re.search(throughputConfig["searchPattern"], line):
                    ### Skip the first lines to remove low throughput artifact due to warm up
                    lineNumber += 1
                    if lineNumber-1 < skipLinesThroughput:
                        continue

                    ### Read throughput
                    value = re.sub(throughputConfig["subPattern"], r'\1', line)
                    throughputsPerFile.append(int(value))

        ### Compute how many items were actually used when read
        skippedRatio = 1 - len(throughputsPerFile) / lineNumber
        skippedRatios.append(skippedRatio)

        throughputRunAvg = sum([v for v in throughputsPerFile]) / len(throughputsPerFile) if len(throughputsPerFile) > 0 else 0
        throughputs.append(throughputRunAvg)

    ### Compute how many latency items to remove when considering the actually useful run length
    skippedRatioAvg = sum([v for v in skippedRatios]) / len(skippedRatios) if len(skippedRatios) > 0 else 0
    
    ### Latency: each file contains a list of latencies forming the latency distribution over the run
    latencies = []
    latenciesPerFile = []
    for filename in latencyFiles:
        latenciesPerFile = []

        with open(filename) as file:
            for line in file:
                line = line.strip() # Remove return character
                if re.search(latencyConfig["searchPattern"], line):
                    value = re.sub(latencyConfig["subPattern"], r'\1', line)
                    latenciesPerFile.append(int(value))

        ### Remove first values that could be outliers due to low throughput
        skipLatencies = round(skippedRatioAvg * len(latenciesPerFile))
        latencies = latencies + latenciesPerFile[skipLatencies:]

    throughputAvg = sum([v for v in throughputs])
    latencyAvg = sum([v for v in latencies]) / len(latencies) if len(latencies) > 0 else 0
    print("throughput: {}\t latency: {}\t skippedRatio: {}".format(throughputAvg, latencyAvg, skippedRatioAvg))
    
    ### Generate and store json
    data = {}
    data['throughput-avg'] = throughputAvg
    data['latency-avg'] = latencyAvg
    data['latency'] = latencies
    prefix = dirPath.rstrip('/') # remove righ-most slashes
    fileName = '{}.json'.format(prefix)
    with open(fileName, 'w') as f:
        json.dump(data, f)
    print("Created json file: " + fileName)


            
#####
##### Main
#####

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Expected one argument: directory containing (recursively) all .{err,out} files for one run")
        sys.exit(1)

    extract(sys.argv[1])
