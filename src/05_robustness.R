#!/usr/bin/env Rscript
# Robustness that could have failed: fitness vs eigenvalues; RCA cutoff 0.5 vs 1 on the practice table.

.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
library(economiccomplexity)
library(jsonlite)

args <- commandArgs(trailingOnly = FALSE)
file_arg <- sub("^--file=", "", args[grep("^--file=", args)])
root <- normalizePath(file.path(dirname(file_arg), ".."))
tables <- file.path(root, "output/tables")
dir.create(tables, recursive = TRUE, showWarnings = FALSE)

practice <- read.csv(file.path(root, "data/raw/practice_exports.csv"), stringsAsFactors = FALSE)
bi1 <- balassa_index(practice, discrete = TRUE, cutoff = 1)
bi05 <- balassa_index(practice, discrete = TRUE, cutoff = 0.5)
fit1 <- complexity_measures(bi1, method = "fitness")$complexity_index_country
eig1 <- complexity_measures(bi1, method = "eigenvalues")$complexity_index_country
fit05 <- complexity_measures(bi05, method = "fitness")$complexity_index_country

demo_path <- file.path(tables, "demo_complexity_r.json")
stopifnot(file.exists(demo_path))
demo <- fromJSON(demo_path)
fit <- unlist(demo$fitness)
eig <- unlist(demo$eci_eigenvalues)
fit_rank <- rank(-fit, ties.method = "min")
eig_rank <- rank(-eig, ties.method = "min")

bd_eig_first <- unname(eig_rank["Bangladesh"] == 1)
out <- list(
  practice_fitness_cutoff_1 = as.list(fit1),
  practice_eigen_cutoff_1 = as.list(eig1),
  practice_fitness_cutoff_0.5 = as.list(fit05),
  demo_fitness_rank_bangladesh = unname(fit_rank["Bangladesh"]),
  demo_eigen_rank_bangladesh = unname(eig_rank["Bangladesh"]),
  demo_fitness_rank_japan = unname(fit_rank["Japan"]),
  demo_eigen_rank_japan = unname(eig_rank["Japan"]),
  refuse_eigen_rank = isTRUE(bd_eig_first),
  note = "If Bangladesh is eigenvalue rank 1, do not brief that rank. Fitness is the economic story on this sample."
)
write_json(out, file.path(tables, "robustness.json"), auto_unbox = TRUE, pretty = TRUE, digits = 8)
cat("robustness.json\n")
print(out[c("demo_fitness_rank_bangladesh", "demo_eigen_rank_bangladesh", "refuse_eigen_rank")])
if (isTRUE(bd_eig_first)) {
  cat("CHECK FAILED-AS-EXPECTED: eigenvalue ranks Bangladesh first. Finding withheld.\n")
}
