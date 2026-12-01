# A3: copy of readRData.R with a third exit code.
# 11 = Diff (unchanged test), 12 = Inconclusive (new), 10 = No Diff.
args <- commandArgs(trailingOnly = TRUE)
inputFile <-args[1]

load(inputFile, loaded <- new.env())
out <- loaded[["output"]]
if(max(out[[1]]) > 0) {
        quit(status = 11)
} else if (length(out) >= 6 && any(out[[6]] == "Inconclusive")) {
        quit(status = 12)
} else {
        quit(status = 10)
}
