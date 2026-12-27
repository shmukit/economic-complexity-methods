#!/usr/bin/env Rscript
# Hidalgo 2007 proximity and density on the practice table; nearest absent products for Bangladesh in the demo.

.libPaths(c(Sys.getenv("R_LIBS_USER"), .libPaths()))
library(economiccomplexity)
library(jsonlite)

args <- commandArgs(trailingOnly = FALSE)
file_arg <- sub("^--file=", "", args[grep("^--file=", args)])
root <- normalizePath(file.path(dirname(file_arg), ".."))
tables <- file.path(root, "output/tables")
dir.create(tables, recursive = TRUE, showWarnings = FALSE)

density_mat <- function(M, phi) {
  products <- colnames(M)
  countries <- rownames(M)
  d <- matrix(NA_real_, nrow = nrow(M), ncol = ncol(M), dimnames = dimnames(M))
  for (p in products) {
    w <- phi[p, products]
    denom <- sum(w)
    for (c in countries) {
      d[c, p] <- if (denom == 0) NA_real_ else sum(M[c, products] * w) / denom
    }
  }
  d
}

practice <- read.csv(file.path(root, "data/raw/practice_exports.csv"), stringsAsFactors = FALSE)
bi <- balassa_index(practice, discrete = TRUE)
pr <- proximity(bi)
M <- as.matrix(bi)
phi <- as.matrix(pr$proximity_product)
dens <- density_mat(M, phi)
practice_out <- list(
  proximity_machines_electronics = unname(phi["machines", "electronics"]),
  proximity_machines_garments = unname(phi["machines", "garments"]),
  density_alpha_machines = unname(dens["Alpha", "machines"]),
  density_gamma_electronics = unname(dens["Gamma", "electronics"])
)
write_json(practice_out, file.path(tables, "practice_proximity_r.json"), auto_unbox = TRUE, pretty = TRUE, digits = 8)
cat("practice-table proximity machines-electronics", practice_out$proximity_machines_electronics, "\n")

demo <- read.csv(file.path(root, "data/raw/demo_exports_hs4_2024.csv"), stringsAsFactors = FALSE)
names(demo)[names(demo) == "hs4"] <- "product"
bi_d <- balassa_index(demo[, c("country", "product", "value")], discrete = TRUE)
pr_d <- proximity(bi_d)
M_d <- as.matrix(bi_d)
phi_d <- as.matrix(pr_d$proximity_product)
dens_d <- density_mat(M_d, phi_d)
bd <- dens_d["Bangladesh", ]
present <- M_d["Bangladesh", ] == 1
absent <- names(bd)[!present]
ord <- order(bd[absent], decreasing = TRUE)
nearest <- absent[ord][seq_len(min(8, length(absent)))]
demo_out <- list(
  note = "Nearest absent HS4 for Bangladesh in this sample. Not an industrial-policy list.",
  nearest_absent = as.list(nearest),
  density = as.list(unname(bd[nearest]))
)
names(demo_out$density) <- nearest
write_json(demo_out, file.path(tables, "demo_nearest_absent_r.json"), auto_unbox = TRUE, pretty = TRUE, digits = 8)
cat("Bangladesh nearest absent (sample)\n")
print(nearest)
