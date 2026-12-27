#!/usr/bin/env Rscript
# Balassa RCA and M for the practice table, via economiccomplexity.

.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
library(economiccomplexity)
library(jsonlite)

args <- commandArgs(trailingOnly = FALSE)
file_arg <- sub("^--file=", "", args[grep("^--file=", args)])
root <- normalizePath(file.path(dirname(file_arg), ".."))
tables <- file.path(root, "output/tables")
dir.create(tables, recursive = TRUE, showWarnings = FALSE)

trade <- read.csv(file.path(root, "data/raw/practice_exports.csv"), stringsAsFactors = FALSE)
bi <- balassa_index(trade, discrete = TRUE)
bi_cont <- balassa_index(trade, discrete = FALSE)
M <- as.matrix(bi)
out <- list(
  engine = "economiccomplexity",
  rca_cutoff = 1,
  matrix_m = lapply(seq_len(nrow(M)), function(i) as.list(M[i, ])),
  rca = lapply(seq_len(nrow(bi_cont)), function(i) as.list(bi_cont[i, ])),
  diversity = as.list(rowSums(M)),
  ubiquity = as.list(colSums(M))
)
names(out$matrix_m) <- rownames(M)
names(out$rca) <- rownames(bi_cont)
write_json(out, file.path(tables, "practice_rca_r.json"), auto_unbox = TRUE, pretty = TRUE, digits = 8)
cat("wrote output/tables/practice_rca_r.json\n")
print(M)
