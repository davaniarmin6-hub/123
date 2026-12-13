# Functions/data preparation reproduced from the revised HW4 report.
# Repository revision: ecdf7a9a5a1d70750583c21542ffcaf53449bacc
source_data <- new.env()
invisible(load(file.path(repo_root, "homework4/data/RainData.RData"), envir = source_data))
dat <- subset(source_data$dati, anno == 1970)
grid <- source_data$grid
stopifnot(isTRUE(all.equal(grid,
  rbind(source_data$Basquota32, source_data$Calabriaquota32),
  check.attributes = FALSE)))

# I keep all three stations and correct only their regional labels.
region_fix <- c("4085" = "Basilicata", "4086" = "Basilicata",
                "4367" = "Calabria")
dat$Nome_Regione <- as.character(dat$Nome_Regione)
i <- dat$ID %in% as.numeric(names(region_fix))
dat$Nome_Regione[i] <- unname(region_fix[as.character(dat$ID[i])])
stopifnot(nrow(dat) == 189, all(dat$anno == 1970), !anyNA(dat),
  !anyNA(grid), all(dat$totanno > 0), !anyDuplicated(dat$ID),
  !anyDuplicated(dat[c("XUTM", "YUTM")]),
  !anyDuplicated(grid[c("XUTM", "YUTM")]))

add_coordinates <- function(d) {
  d$x <- d$XUTM/1000
  d$y <- d$YUTM/1000
  d$east <- (d$x-1100)/100
  d$north <- (d$y-4400)/100
  d$elev <- d$Quota/1000
  d
}
dat <- add_coordinates(dat)
grid <- add_coordinates(grid)
dat$rain <- dat$totanno

trends <- list(Elevation = ~elev,
               Elevation_xy = ~elev + east + north)
candidates <- expand.grid(Scale = c("Raw", "Log"),
  Trend = names(trends),
  Covariance = c("exponential", "spherical", "matern"),
  stringsAsFactors = FALSE)
candidates$Model <- seq_len(nrow(candidates))
design <- function(d, trend) {
  geoR::trend.spatial(trends[[trend]], d)
}

fit_one <- function(d, candidate) {
  z <- if (candidate$Scale == "Log") log(d$rain) else d$rain
  g <- geoR::as.geodata(data.frame(x = d$x, y = d$y, z = z,
    elev = d$elev, east = d$east, north = d$north), covar.col = 4:6)
  X <- design(d, candidate$Trend)
  s2 <- mean(lm.fit(X, z)$residuals^2)
  fits <- lapply(c(20, 80), function(start) {
    tryCatch(geoR::likfit(g, trend = trends[[candidate$Trend]],
      cov.model = candidate$Covariance, kappa = 1.5, fix.kappa = TRUE,
      ini.cov.pars = c(0.8*s2, start), nugget = 0.2*s2,
      fix.nugget = FALSE, lambda = 1, fix.lambda = TRUE,
      lik.method = "ML", limits = geoR::pars.limits(phi = c(0.5, 1500)),
      messages = FALSE, control = list(maxit = 2000)),
      error = function(e) NULL)
  })
  ok <- vapply(fits, function(m) {
    !is.null(m) && is.finite(m$loglik) &&
      m$info.minimisation.function$convergence == 0
  }, logical(1))
  if (!any(ok)) stop("No converged fit for this candidate.")
  valid <- fits[ok]
  fit <- valid[[which.max(vapply(valid, function(m) m$loglik, numeric(1)))]]
  list(fit = fit, g = g, X = X, rejected = sum(!ok))
}

predict_one <- function(f, locations, candidate) {
  p <- geoR::krige.conv(f$g,
    locations = as.matrix(locations[c("x", "y")]),
    krige = geoR::krige.control(type.krige = "OK", obj.model = f$fit,
      trend.d = f$X, trend.l = design(locations, candidate$Trend),
      micro.scale = 0),
    output = geoR::output.control(signal = FALSE, messages = FALSE))
  mu <- p$predict
  v <- p$krige.var
  stopifnot(all(is.finite(mu)), all(is.finite(v)), all(v > 0))
  lower <- mu - qnorm(0.975)*sqrt(v)
  upper <- mu + qnorm(0.975)*sqrt(v)
  if (candidate$Scale == "Log") {
    answer <- data.frame(Mean = exp(mu + v/2),
                         Lower = exp(lower), Upper = exp(upper))
  } else {
    answer <- data.frame(Mean = mu, Lower = lower, Upper = upper)
  }
  answer$mu <- mu
  answer$variance <- v
  stopifnot(all(is.finite(as.matrix(answer))))
  answer
}

score_predictions <- function(y, p) {
  interval_score <- (p$Upper-p$Lower) +
    40*pmax(p$Lower-y, 0) + 40*pmax(y-p$Upper, 0)
  data.frame(RMSE = sqrt(mean((p$Mean-y)^2)),
    IS95 = mean(interval_score),
    Coverage = 100*mean(y >= p$Lower & y <= p$Upper),
    Width = mean(p$Upper-p$Lower), Bias = mean(p$Mean-y))
}
