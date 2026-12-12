#!/usr/bin/env Rscript
# Syntax only. Simulated enter ~ density | country + product, linear probability.
# The coefficient is not a finding. Do not put this table in a paper.

.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
library(fixest)
library(jsonlite)

args <- commandArgs(trailingOnly = FALSE)
file_arg <- sub("^--file=", "", args[grep("^--file=", args)])
root <- normalizePath(file.path(dirname(file_arg), ".."))
tables <- file.path(root, "output/tables")
dir.create(tables, recursive = TRUE, showWarnings = FALSE)

set.seed(1)
n_c <- 20
n_p <- 30
grid <- expand.grid(
  country = paste0("C", seq_len(n_c)),
  product = paste0("P", seq_len(n_p)),
  stringsAsFactors = FALSE
)
grid$density <- runif(nrow(grid))
grid$enter <- as.integer(grid$density + rnorm(nrow(grid), sd = 0.2) > 0.5)
# Linear probability with two-way FE. Logistic two-way FE can drop the only regressor
# as collinear on small draws. Syntax demonstration, not a finding.
m <- feols(enter ~ density | country + product, data = grid)
out <- list(
  note = "Simulated data. Coefficient is not a research finding. Stata equivalent not run: reghdfe enter density, absorb(country product) vce(cluster country)",
  n_rows = nrow(grid),
  estimator = "feols (linear probability, country and product FE)",
  density_coef = unname(coef(m)["density"])
)
write_json(out, file.path(tables, "simulate_entry.json"), auto_unbox = TRUE, pretty = TRUE, digits = 8)
cat("wrote simulate_entry.json density_coef=", out$density_coef, "\n")
cat("Syntax demonstration only.\n")
