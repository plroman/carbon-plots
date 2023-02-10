#!/usr/bin/env python3
# Takes input .txt file formatted by fab logs and output a csv of op/s and latency

import io
import math
import matplotlib.cbook as cbook
import matplotlib.colors as col
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import os
import pandas as pd
import re
import string
import sys

# local import
import utils


### OSDI22
# prefixThroughput = "^TPS: "
### NSDI23
prefixThroughput = "^OPS \(peak perceived\): "
prefixLatency = "^Op Latency: "
prefixReplicas = "Number of replicas: "


def printToBuffer(line, buffer):
    print(line, file = buffer)
    # print(line)



def parseInputOSDI(filename, isLatency):
    print("Reading file: " +  filename)

    if not os.path.isfile(filename):
        print("Incorrect file: " + filename)
        return

    outCsvFilename = re.sub("\.txt", ".csv", filename)

    with open(filename) as file:
        # Prepare csv output
        bufferCsv    = io.StringIO("")
        if isLatency:
            printToBuffer("op avg,op std,lat avg,lat std", bufferCsv)
        else:
            printToBuffer("replicas,op avg,op std", bufferCsv)

        splitOp = ""
        splitLa = ""
        splitRe = ""
        line = file.readline()
        while line:
            line = line.strip()
            # print(line) # debug

            ### New point to consider
            if isLatency:
                ### Latency-throughput plot

                if re.match(prefixReplicas, line):
                    splitOp = re.split(r' ', line)
                if re.match(prefixLatency, line):
                    splitLa = re.split(r' ', line)

                    avgOp = splitOp[1]
                    stdOp = splitOp[3]
                    avgLa = splitLa[2]
                    stdLa = splitLa[4]
                    printToBuffer("{},{},{},{}".format(avgOp, stdOp, avgLa, stdLa), bufferCsv)

            else:
                ### Replicas-throughput plot
                if re.match(prefixReplicas, line):
                    splitRe = re.split(r' ', line)
                if re.match(prefixThroughput, line):
                    splitOp = re.split(r' ', line)

                    replicas = splitRe[3]
                    avgOp = splitOp[1]
                    stdOp = splitOp[3]

                    printToBuffer("{},{},{}".format(replicas, avgOp, stdOp), bufferCsv)

            # Prepare next loop
            line = file.readline()

        # Reposition the cursor of each buffer
        bufferCsv.seek(0)

        pandasCsv = pd.read_csv(bufferCsv)
        pandasCsv.to_csv(outCsvFilename)
        print("File created: " +  outCsvFilename)
        print(pandasCsv)





def parseInputNSDI(filename, isLatency):
    print("Reading file: " +  filename)

    if not os.path.isfile(filename):
        print("Incorrect file: " + filename)
        return

    outCsvFilename = re.sub("\.txt", ".csv", filename)

    with open(filename) as file:
        # Prepare csv output
        bufferCsv    = io.StringIO("")
        if isLatency:
            printToBuffer("op avg,op std,lat avg,lat std", bufferCsv)
        else:
            printToBuffer("replicas,op avg,op std", bufferCsv)

        splitOp = ""
        splitLa = ""
        splitRe = ""
        line = file.readline()
        throughputPerReplica = []
        while line:
            line = line.strip()
            # print(line) # debug

            ### New point to consider
            if isLatency:
                ### Latency-throughput plot

                if re.match(prefixReplicas, line):
                    splitOp = re.split(r' ', line)
                if re.match(prefixLatency, line):
                    splitLa = re.split(r' ', line)

                    avgOp = splitOp[1]
                    stdOp = splitOp[3]
                    avgLa = splitLa[2]
                    stdLa = splitLa[4]
                    printToBuffer("{},{},{},{}".format(avgOp, stdOp, avgLa, stdLa), bufferCsv)

            else:
                ### Replicas-throughput plot
                # if re.match(prefixReplicas, line):
                #     splitRe = re.split(r' ', line)
                if re.match(prefixThroughput, line):
                    splitOp = re.split(r' ', line)
                    # print(splitOp[3])
                    throughputPerReplica.append(splitOp[3])

                    # replicas = splitRe[3]
                    # avgOp = splitOp[1]
                    # stdOp = splitOp[3]

                    # printToBuffer("{},{},{}".format(replicas, avgOp, stdOp), bufferCsv)

            # Prepare next loop
            line = file.readline()

        # Repositionate the cursor of each buffer
        bufferCsv.seek(0)


        print("- List of read throughput, one item per replica")

        # Remove commas in numbers
        # print(throughputPerReplica)
        for i, op in enumerate(throughputPerReplica):
            throughputPerReplica[i] = throughputPerReplica[i].replace(",", "")
        # print(throughputPerReplica)

        # Numpy array for stats
        npThroughputPerReplica = np.array(throughputPerReplica, dtype=np.uint64)
        print(npThroughputPerReplica)

        print("- Stats over that list")
        print("avg: {}".format(np.mean(npThroughputPerReplica)))
        print("std: {}".format(np.std(npThroughputPerReplica)))
        print("min: {}".format(np.min(npThroughputPerReplica)))
        print("01th: {}".format(np.quantile(npThroughputPerReplica, 0.01)))
        print("25th: {}".format(np.quantile(npThroughputPerReplica, 0.25)))
        print("50th: {}".format(np.quantile(npThroughputPerReplica, 0.50)))
        print("75th: {}".format(np.quantile(npThroughputPerReplica, 0.75)))
        print("99th: {}".format(np.quantile(npThroughputPerReplica, 0.99)))
        print("max: {}".format(np.max(npThroughputPerReplica)))

        # pandasCsv = pd.read_csv(bufferCsv)
        # pandasCsv.to_csv(outCsvFilename)
        # print("File created: " +  outCsvFilename)
        # print(pandasCsv)



#####
##### Main
#####


if __name__ == "__main__":
    utils.init()

    if len(sys.argv) == 2:
        # parseInputOSDI(sys.argv[1], isLatency=True)
        parseInputNSDI(sys.argv[1], isLatency=False)
    else:
        "Script takes exactly 1 argument: the fab output file to parse"
