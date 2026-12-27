#!/usr/bin/env Rscript
# Fitness and eigenvalue complexity on the practice table and demo.

.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
library(economiccomplexity)
library(jsonlite)

args <- commandArgs(trailingOnly = FALSE)
file_arg <- sub("^--file=", "", args[grep("^--file=", args)])
root <- normalizePath(file.path(dirname(file_arg), ".."))
tables <- file.path(root, "output/tables")
dir.create(tables, recursive = TRUE, showWarnings = FALSE)

practice <- read.csv(file.path(root, "data/raw/practice_exports.csv"), stringsAsFactors = FALSE)
bi_practice <- balassa_index(practice, discrete = TRUE)
fit_practice <- complexity_measures(bi_practice, method = "fitness")
eig_practice <- complexity_measures(bi_practice, method = "eigenvalues")
practice_out <- list(
  note = "Fitness matches the economic story on this practice table. Eigenvalues can flip sign.",
  fitness_country = as.list(fit_practice$complexity_index_country),
  fitness_product = as.list(fit_practice$complexity_index_product),
  eci_eigenvalues = as.list(eig_practice$complexity_index_country),
  pci_eigenvalues = as.list(eig_practice$complexity_index_product)
)
write_json(practice_out, file.path(tables, "practice_complexity_r.json"), auto_unbox = TRUE, pretty = TRUE, digits = 8)
cat("practice-table fitness\n")
print(fit_practice$complexity_index_country)

demo <- read.csv(file.path(root, "data/raw/demo_exports_hs4_2024.csv"), stringsAsFactors = FALSE)
names(demo)[names(demo) == "hs4"] <- "product"
bi <- balassa_index(demo[, c("country", "product", "value")], discrete = TRUE)
fit <- complexity_measures(bi, method = "fitness")
eig <- complexity_measures(bi, method = "eigenvalues")
M <- as.matrix(bi)
demo_out <- list(
  label = "18-country 2024 HS4 teaching sample. Not Atlas ECI.",
  n_countries = nrow(M),
  n_products = ncol(M),
  rca_cutoff = 1,
  diversity = as.list(rowSums(M)),
  fitness = as.list(fit$complexity_index_country),
  eci_eigenvalues = as.list(eig$complexity_index_country)
)
write_json(demo_out, file.path(tables, "demo_complexity_r.json"), auto_unbox = TRUE, pretty = TRUE, digits = 8)
cat("wrote demo_complexity_r.json\n")
cat("Bangladesh diversity", unname(rowSums(M)["Bangladesh"]), "fitness",
    unname(fit$complexity_index_country["Bangladesh"]), "\n")
