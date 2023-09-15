#!/usr/bin/env python3

import math
import matplotlib.cbook as cbook
import matplotlib.colors as col
import matplotlib.pyplot as plt
import matplotlib.ticker as ticker
import numpy as np
import pandas as pd
import re
import string

# local import
import utils


#####
##### Global vars are for lazy people
#####

BAR_FORMAT = {
    "0": {"hatch": "--", "facecolor": "white", "edgecolor": "tab:blue"},
    "1": {"hatch": "xx", "facecolor": "white", "edgecolor": "tab:green"},
    "2": {"hatch": "\\\\",  "facecolor": "white", "edgecolor": "red"},
    "3": {"hatch": "||", "facecolor": "white", "edgecolor": "black"},
}

LINE_FORMAT = {
    "Carbon": {"marker": "+", "linestyle": "solid", "color": "tab:green"},
    "Algorand": {"marker": "s", "linestyle": "dashed", "color": "tab:blue"},
    "Quorum": {"marker": "o", "linestyle": "dotted", "color": "red"},
    "FastPay": {"marker": "x", "linestyle": "dashdot", "color": "tab:orange"},
    #
    #0 = Carbon
    "No-Agg": {"marker": "^", "linestyle": "dashdot", "color": "orange"},
    "No-Buckets": {"marker": "v", "linestyle": "dashed", "color": "darkred"},
    "Collocated": {"marker": "x", "linestyle": "dotted", "color": "royalblue"},
    # 4: {"marker": "+", "linestyle": "solid", "color": "tab:green"},
}
LINE_FORMAT["All"] = LINE_FORMAT["Carbon"]








##########
########## Carbon figs
##########


# def _dummyfab():
#     plt.figure()
#     markers = cycle(['o', 'v', 's', 'p', 'D', 'P'])
#     self.results.sort(key=self._natural_keys, reverse=(type == 'tps'))
#     for result in self.results:
#         y_values, y_err = y_axis(result)
#         x_values = self._variable(result)
#         if len(y_values) != len(y_err) or len(y_err) != len(x_values):
#             raise PlotError('Unequal number of x, y, and y_err values')
#         plt.errorbar(
#             x_values, y_values, yerr=y_err, label=z_axis(result),
#             linestyle='dotted', marker=next(markers), capsize=3
#         )

#     plt.xscale('log')
#     x = [10, 100, 1000, 10000, 100000, 1000000, 10000000]
#     plt.legend(loc='lower center', bbox_to_anchor=(0.5, 1), ncol=2)

#     plt.xlim(xmin=1)
#     plt.ylim(bottom=0)
#     plt.xlabel(x_label)
#     plt.ylabel(y_label[0])
#     plt.xticks(x)
#     plt.grid()
#     ax = plt.gca()

#     # ax.xaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
#     ax.yaxis.set_major_formatter(StrMethodFormatter('{x:,.0f}'))
#     for x in ['pdf', 'png']:
#         plt.savefig(PathMaker.plot_file(type, x), bbox_inches='tight')





# def _oldPlotLatencyThroughput(fileList, labelList):
#     fig, ax = plt.subplots(1, 1, **utils.FIG_SIZE_ONE_COL)
#     utils.commonFigFormat(ax)

#     # for file in fileList:
#     for i, file in enumerate(fileList):
#         csv = pd.read_csv(file, index_col=0)

#         x = csv["tx avg"]
#         y = csv["lat avg"]
#         yerr = csv["lat std"]
#         ax.errorbar(x, y,
#             # yerr=[yerrmin, yerrmax],
#             yerr=yerr,
#             label=labelList[i],
#             # errorevery=markPeriod,
#             # markevery=markPeriod,
#             # rasterized=True,
#             markerfacecolor="none",
#             **LINE_FORMAT[i]
#             )

#     ax.set_xlabel("Throughput [tx/s]")
#     ax.set_ylabel("Latency [s]")

#     ax.set_ylim(0)
#     ax.set_xlim(1)

#     # print(csv["tx avg"].array)

#     ### Throughput: 100,000 -> 100k
#     ax.set_xticks([200*1000, 400*1000, 600*1000, 800*1000, 1000*1000])
#     ax.xaxis.set_minor_locator(ticker.MultipleLocator(100*1000))
#     ax.set_xticklabels(["200k", "400k", "600k", "800k", "1M"])

#     ### Latency ms -> s
#     ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, pos: "%.0f" % (x/1000)))
#     ax.yaxis.set_major_locator(ticker.MultipleLocator(10*1000))
#     ax.yaxis.set_minor_locator(ticker.MultipleLocator(5*1000))

#     ### Log attempt
#     # ax.set_xscale('log')
#     # ax.set_yscale('log')
#     # ax.xaxis.set_major_locator(ticker.LogLocator(base=10, numticks=10))
#     # ax.xaxis.set_minor_locator(ticker.LogLocator(base=10, numticks=10)) #, subs=[x/10 for x in range(1,10)]))
    
#     ax.legend(**utils.FORMAT_LEGEND, ncol=3, columnspacing=1)

#     utils.saveFig("latency_throughput.pdf")





def plotLatencyThroughput(fileListA, fileListB, fileListC, labelListA, labelListB, labelListC):
    fig, ax = plt.subplots(1, 3, **utils.FIG_SIZE_ONE_COL, sharey=True, squeeze=True)
    nbRows, nbCols = len(ax), len(ax)

    utils.commonFigFormat(ax[0])
    utils.commonFigFormat(ax[1])
    utils.commonFigFormat(ax[2])

    # Remove left border on right part
    ax[1].spines['left'].set_visible(False)
    ax[2].spines['left'].set_visible(False)

    # Add break clips on bottom axis
    utils.addBreakClipsX(ax[0], ax[1])
    utils.addBreakClipsX(ax[1], ax[2])

    # Populate left plot
    for i, file in enumerate(fileListA):
        print(file)
        csv = pd.read_csv(file, index_col=0)

        x = csv["tx avg"]
        y = csv["lat avg"]
        yerr = csv["lat std"]
        ax[0].errorbar(x, y,
            # yerr=[yerrmin, yerrmax],
            yerr=yerr,
            label=labelListA[i],
            # errorevery=markPeriod,
            # markevery=markPeriod,
            # rasterized=True,
            markerfacecolor="none",
            **LINE_FORMAT[labelListA[i]]
            )

    # Populate middle plot
    for i, file in enumerate(fileListB):
        csv = pd.read_csv(file, index_col=0)

        x = csv["tx avg"]
        y = csv["lat avg"]
        yerr = csv["lat std"]
        ax[1].errorbar(x, y,
            # yerr=[yerrmin, yerrmax],
            yerr=yerr,
            label=labelListB[i],
            # errorevery=markPeriod,
            # markevery=markPeriod,
            # rasterized=True,
            markerfacecolor="none",
            **LINE_FORMAT[labelListB[i]]
            )

    # Populate right plot
    for i, file in enumerate(fileListC):
        csv = pd.read_csv(file, index_col=0)

        x = csv["tx avg"]
        y = csv["lat avg"]
        yerr = csv["lat std"]
        ax[2].errorbar(x, y,
            # yerr=[yerrmin, yerrmax],
            yerr=yerr,
            label=labelListC[i],
            # errorevery=markPeriod,
            # markevery=markPeriod,
            # rasterized=True,
            markerfacecolor="none",
            **LINE_FORMAT[labelListC[i]]
            )

    ax[0].set_xlabel("Throughput [tx/s]")
    ax[1].set_xlabel("")
    ax[2].set_xlabel("")
    ax[0].set_ylabel("Latency [s]")
    ax[1].set_ylabel("")
    ax[2].set_ylabel("")

    ax[0].set_xlim(400, 1100)
    ax[1].set_xlim(2*1000, 6.5*1000)
    ax[2].set_xlim(1000, 1250*1000)
    # ax[0].set_ylim(0, 33*1000)
    ax[0].set_ylim(0, 25*1000)

    # print(csv["tx avg"].array)

    ### X axis
    ax[0].xaxis.set_major_locator(ticker.MultipleLocator(200))
    ax[0].xaxis.set_minor_locator(ticker.MultipleLocator(100))

    ax[1].xaxis.set_major_locator(ticker.MultipleLocator(2*1000))
    ax[1].xaxis.set_minor_locator(ticker.MultipleLocator(1000))

    ax[2].set_xticks([10*1000, 400*1000, 800*1000, 1200*1000])
    ax[2].xaxis.set_minor_locator(ticker.MultipleLocator(200*1000))
    ax[2].set_xticklabels(["10k", "400k", "800k", "1.2M"])
    
    # ax.xaxis.set_major_formatter(lambda x, pos: round(x/(1000)))
    # ax.xaxis.set_major_locator(ticker.MultipleLocator(200*1000))
    # ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, pos: "%.0fk" % (x/1000)))
    # ax.xaxis.set_minor_formatter(ticker.FuncFormatter(lambda x, pos: "%.0fk" % (x/1000)))

    ### Log attempt
    # ax.set_xscale('log')
    # ax.set_yscale('log')
    # ax.xaxis.set_major_locator(ticker.LogLocator(base=10, numticks=10))
    # ax.xaxis.set_minor_locator(ticker.LogLocator(base=10, numticks=10)) #, subs=[x/10 for x in range(1,10)]))

    ### Y axis
    ax[0].yaxis.set_major_locator(ticker.MultipleLocator(8*1000))
    ax[0].yaxis.set_minor_locator(ticker.MultipleLocator(4*1000))
    # Latency ms -> s
    ax[0].yaxis.set_major_formatter(ticker.FuncFormatter(lambda x, pos: "%.0f" % (x/1000)))

    fig.legend(**utils.FORMAT_LEGEND, ncol=4, columnspacing=0.8, loc='upper center', bbox_to_anchor=(0.47, 1.15))

    utils.saveFig("latency-throughput.pdf")





def plotThroughputScalability(fileListA, fileListB, fileListC, labelListA, labelListB, labelListC):
    # fig, ax = plt.subplots(1, 1, **utils.FIG_SIZE_ONE_COL)
    fig, ax = plt.subplots(3, 1, **utils.FIG_SIZE_ONE_COL_TALL, sharex=True, squeeze=True)

    utils.commonFigFormat(ax[0])
    utils.commonFigFormat(ax[1])
    utils.commonFigFormat(ax[2])

    # Remove left border on right part
    # ax[0].spines['bottom'].set_visible(False)
    # ax[1].spines['bottom'].set_visible(False)

    # Add break clips on bottom axis
    # utils.addBreakClipsY(ax[0], ax[1])
    # utils.addBreakClipsY(ax[1], ax[2])

    handles = []
    # Populate top plot
    for i, file in enumerate(fileListA):
        csv = pd.read_csv(file) #, index_col=0)
        # print(csv)
        # x = csv["replicas"]
        x = csv["index"]
        y = csv["tx avg"]
        yerr = csv["tx std"]
        handles.append(ax[0].errorbar(x, y,
            # yerr=[yerrmin, yerrmax],
            yerr=yerr,
            label=labelListA[i],
            markerfacecolor="none",
            **LINE_FORMAT[labelListA[i]]
            ))

    # Populate middle plot
    for i, file in enumerate(fileListB):
        csv = pd.read_csv(file) #, index_col=0)
        x = csv["index"]
        y = csv["tx avg"]
        yerr = csv["tx std"]
        handles.append(ax[1].errorbar(x, y,
            # yerr=[yerrmin, yerrmax],
            yerr=yerr,
            label=labelListB[i],
            markerfacecolor="none",
            **LINE_FORMAT[labelListB[i]]
            ))

    # Populate bottom plot
    for i, file in enumerate(fileListC):
        csv = pd.read_csv(file) #, index_col=0)
        x = csv["index"]
        y = csv["tx avg"]
        yerr = csv["tx std"]
        handles.append(ax[2].errorbar(x, y,
            # yerr=[yerrmin, yerrmax],
            yerr=yerr,
            label=labelListC[i],
            markerfacecolor="none",
            **LINE_FORMAT[labelListC[i]]
            ))

    ax[2].set_xlabel("#validators & #brokers")
    ax[1].set_ylabel("Throughput [tx/s]")

    ax[2].set_xlim(2.7,5.3)
    ax[2].set_xticks([3, 4, 5])
    ax[2].set_xticklabels([16, 32, 64])

    ### For collocated curve
    # ax.set_xlim(0.5,5.5)
    # ax.set_xticks([1, 2, 3, 4, 5])
    # ax.set_xticklabels([4, 7, 16, 32, 64])

    ### Y axis
    ax[0].set_ylim(1000*1000, 1200*1000)
    # ax[0].yaxis.set_minor_locator(ticker.MultipleLocator(100*1000))
    # ax[0].yaxis.set_minor_formatter(ticker.FuncFormatter(lambda x, pos: "%.0f" % (x/1000)))
    ax[0].set_yticks([1000*1000, 1100*1000, 1200*1000])
    ax[0].set_yticklabels(["1M", "1.1M", "1.2M"])

    ax[1].set_ylim(400*1000, 550*1000)
    # ax[0].yaxis.set_minor_locator(ticker.MultipleLocator(100*1000))
    # ax[0].yaxis.set_minor_formatter(ticker.FuncFormatter(lambda x, pos: "%.0f" % (x/1000)))
    ax[1].set_yticks([400*1000, 450*1000, 500*1000])
    ax[1].set_yticklabels(["400k", "450k", "500k"])

    ax[2].set_ylim(0*1000, 150*1000)
    # ax[2].yaxis.set_minor_locator(ticker.MultipleLocator(25*1000))
    # ax[2].yaxis.set_minor_formatter(ticker.FuncFormatter(lambda x, pos: "%.0f" % (x/1000)))
    ax[2].set_yticks([0*1000, 50*1000, 100*1000])
    ax[2].set_yticklabels(["0", "50k", "100k"])



    fig.legend(**utils.FORMAT_LEGEND, handles=handles[0:4], ncol=4, columnspacing=1,
        bbox_to_anchor=(0.45, 1.03), loc='center',
        # borderaxespad=1, columnspacing=0.5, labelspacing=0.1
        )

    ### Collocated curve
    # legendA = ax.legend(**utils.FORMAT_LEGEND, handles=handles[0:3], ncol=4, 
    #     bbox_to_anchor=(0.43, 0.7), loc='center',
    #     # borderaxespad=1, columnspacing=0.5, labelspacing=0.1
    #     )
    # ax.add_artist(legendA)
    # ax.legend(**utils.FORMAT_LEGEND, handles=handles[3:4],
    #     bbox_to_anchor=(0.219, 0.485), loc='center',
    #     )

    utils.saveFig("throughput-replicas.pdf")





def plotProcessingTimes(file):
    fig, ax = plt.subplots(1, 1, **utils.FIG_SIZE_ONE_COL_SMALL)
    utils.commonFigFormat(ax)

    bars = []

    csv = pd.read_csv(file, index_col=0)
    ylabels = csv["scheme"]

    # print(csv)
    # print(csv["Verif"])
    # print(csv["Agg pub keys"])
    # print(csv["Agg sigs"])

    # lefts contains the cumulated width of all bars
    lefts = [len(ylabels)]
    bars.append(ax.barh(ylabels, csv["Agg sigs"], label='Signature aggregation',
        align='center', height=0.8,
        **BAR_FORMAT["0"]))

    lefts = lefts + csv["Agg sigs"]
    bars.append(ax.barh(ylabels, csv["Agg pub keys"], label='Public key aggregation', left=lefts,
        align='center', height=0.8,
        **BAR_FORMAT["1"]))

    lefts = lefts + csv["Agg pub keys"]
    bars.append(ax.barh(ylabels, csv["Verif"], label='Signature verification', left=lefts,
        align='center', height=0.8,
        **BAR_FORMAT["2"]))

    lefts = lefts + csv["Verif"]
    bars.append(ax.barh(ylabels, csv["Apply"], label='Application', left=lefts,
        align='center', height=0.8,
        **BAR_FORMAT["3"]))


    ### Value of a bar inside it
    # https://matplotlib.org/3.1.1/gallery/lines_bars_and_markers/horizontal_barchart_distribution.html#sphx-glr-gallery-lines-bars-and-markers-horizontal-barchart-distribution-py
    #     r, g, b, _ = color
    #     text_color = 'white' if r * g * b < 0.5 else 'darkgrey'
    #     for y, (x, c) in enumerate(zip(xcenters, widths)):
    #         ax.text(x, y, str(int(c)), ha='center', va='center',
    #                 color=text_color)
    # ax.legend(ncol=len(category_names), bbox_to_anchor=(0, 1),
    #           loc='lower left', fontsize='small')

    # To invert the x axis and have labels on the right side
    # ax.spines['left'].set_visible(False)
    # ax.spines['right'].set_visible(True)
    # ax.yaxis.set_label_position("right")
    # ax.yaxis.tick_right()
    # ax.set_xlim(135*1000, 0)

    ### Latency us -> ms
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda x, pos: "%.0f" % (x/1000)))
    ax.set_xlabel("Processing time [ms]") #[$\mu$s]

    # Inverse xticks
    ax.set_xlim(0, 135*1000)

    ax.xaxis.set_major_locator(ticker.MultipleLocator(20*1000))
    ax.xaxis.set_minor_locator(ticker.MultipleLocator(10*1000))

    # ax.legend(#handles=[bars[3], bars[2], bars[1], bars[0]],
    #     **utils.FORMAT_LEGEND, ncol=4, loc='center', bbox_to_anchor=(0.365, 1.4),)

    ax.legend(#handles=[bars[3], bars[2], bars[1], bars[0]],
        **utils.FORMAT_LEGEND, ncol=2, loc='center', bbox_to_anchor=(0.28, 1.6))


    utils.saveFig("processing-times.pdf")





#####
##### Main
#####

if __name__ == "__main__":
    utils.init()

    ### Latency throughput plot (comma)
    labelsA = [ "Algorand", "Quorum" ]
    labelsB = [ "FastPay" ]
    labelsC = [ "Carbon" ] #, "HotStuff" ]
    latencyThroughputFilesA = [ utils.DIR_STATS + "/algorand.csv", utils.DIR_STATS + "/quorum.csv" ]
    latencyThroughputFilesB = [ utils.DIR_STATS + "/comma-fastpay.csv" ]
    latencyThroughputFilesC = [ utils.DIR_STATS + "/carbon_2105_1run.csv" ] #, utils.DIR_STATS + "/hotstuff.csv"]
    plotLatencyThroughput(latencyThroughputFilesA, latencyThroughputFilesB, latencyThroughputFilesC, labelsA, labelsB, labelsC)

    ### NSDI23: Throughput when varying number of validators + collocated curve
    # labels = [ "All", "No-Agg", "No-Buckets" , "Collocated"]
    # latencyThroughputFiles = [ utils.DIR_STATS + "/carbon_replicas.csv", utils.DIR_STATS + "/carbon_replicas_no_bls.csv", utils.DIR_STATS + "/carbon_replicas_no_bucket_no_bls.csv" , utils.DIR_STATS + "/carbon_replicas_colocated_brokers.csv"]
    # plotThroughputScalability(latencyThroughputFiles, labels)

    ### FC23 and after: Throughput when varying number of validators
    labelsA = [ "All" ]
    labelsB = [ "No-Agg" ]
    labelsC = [ "No-Buckets", "FastPay" ]
    latencyThroughputFilesA = [ utils.DIR_STATS + "/carbon_replicas.csv" ]
    latencyThroughputFilesB = [ utils.DIR_STATS + "/carbon_replicas_no_bls.csv" ]
    latencyThroughputFilesC = [ utils.DIR_STATS + "/carbon_replicas_no_bucket_no_bls.csv", utils.DIR_STATS + "/fastpay_replicas.csv"]
    plotThroughputScalability(latencyThroughputFilesA, latencyThroughputFilesB, latencyThroughputFilesC, labelsA, labelsB, labelsC)

    ### Batch processing time barplot
    processingTimesFile = utils.DIR_STATS + "/carbon_processing_times.csv"
    # plotProcessingTimes(processingTimesFile)
