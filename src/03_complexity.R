#!/usr/bin/env Rscript
# Fitness and eigenvalue complexity on toy and demo.

.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
library(economiccomplexity)
library(jsonlite)

args <- commandArgs(trailingOnly = FALSE)
file_arg <- sub("^--file=", "", args[grep("^--file=", args)])
root <- normalizePath(file.path(dirname(file_arg), ".."))
tables <- file.path(root, "output/tables")
dir.create(tables, recursive = TRUE, showWarnings = FALSE)

toy <- read.csv(file.path(root, "data/raw/toy_exports.csv"), stringsAsFactors = FALSE)
bi_toy <- balassa_index(toy, discrete = TRUE)
fit_toy <- complexity_measures(bi_toy, method = "fitness")
eig_toy <- complexity_measures(bi_toy, method = "eigenvalues")
toy_out <- list(
  note = "Fitness matches the economic story on this toy. Eigenvalues can flip sign.",
  fitness_country = as.list(fit_toy$complexity_index_country),
  fitness_product = as.list(fit_toy$complexity_index_product),
  eci_eigenvalues = as.list(eig_toy$complexity_index_country),
  pci_eigenvalues = as.list(eig_toy$complexity_index_product)
)
write_json(toy_out, file.path(tables, "toy_complexity_r.json"), auto_unbox = TRUE, pretty = TRUE, digits = 8)
cat("toy fitness\n")
print(fit_toy$complexity_index_country)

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
