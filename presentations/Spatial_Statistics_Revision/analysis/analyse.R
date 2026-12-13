# Reproduce HW4 validation; add CRPS and a spatially calibrated normality diagnostic.
# Run: Rscript presentations/Spatial_Statistics_Revision/analysis/analyse.R
args <- commandArgs(FALSE)
script <- sub('^--file=', '', args[grep('^--file=',args)][1])
analysis_dir <- dirname(normalizePath(script))
repo_root <- normalizePath(file.path(analysis_dir,'../../..'))
out <- file.path(analysis_dir,'../results'); dir.create(out,recursive=TRUE,showWarnings=FALSE)
stopifnot(requireNamespace('geoR',quietly=TRUE))
source(file.path(analysis_dir,'hw4_functions.R'))
crps_normal <- function(y,mu,v) {
 s<-sqrt(v); z<-(y-mu)/s
 s*(z*(2*pnorm(z)-1)+2*dnorm(z)-1/sqrt(pi))
}
crps_lognormal <- function(y,mu,v) {
 stopifnot(all(y>0));s<-sqrt(v);z<-(log(y)-mu)/s
 y*(2*pnorm(z)-1)-2*exp(mu+v/2)*(pnorm(z-s)+pnorm(s/sqrt(2))-1)
}
set.seed(3996)
fold <- sample(rep(1:5,length.out=nrow(dat)))
write.csv(data.frame(ID=dat$ID,Fold=fold),file.path(out,'folds.csv'),row.names=FALSE)
all_predictions<-vector('list',nrow(candidates)); scores<-vector('list',nrow(candidates));fitlog<-list()
for(j in seq_len(nrow(candidates))) {
 p<-data.frame(Mean=rep(NA_real_,nrow(dat)),Lower=NA_real_,Upper=NA_real_,mu=NA_real_,variance=NA_real_)
 for(k in 1:5) {
  test<-fold==k
  f<-fit_one(dat[!test,],candidates[j,])
  p[test,]<-predict_one(f,dat[test,],candidates[j,])
  fitlog[[length(fitlog)+1]]<-data.frame(Model=j,Fold=k,Rejected=f$rejected,Loglik=f$fit$loglik,Partial_sill=f$fit$cov.pars[1],Range=f$fit$cov.pars[2],Nugget=f$fit$nugget)
 }
 crps<-if(candidates$Scale[j]=='Log')crps_lognormal(dat$rain,p$mu,p$variance) else crps_normal(dat$rain,p$mu,p$variance)
 stopifnot(all(crps>=0))
 p$IS95<-(p$Upper-p$Lower)+40*pmax(p$Lower-dat$rain,0)+40*pmax(dat$rain-p$Upper,0)
 p$CRPS<-crps;p$Squared_error<-(p$Mean-dat$rain)^2
 all_predictions[[j]]<-cbind(Model=j,ID=dat$ID,Fold=fold,Observed=dat$rain,p)
 scores[[j]]<-cbind(candidates[j,],score_predictions(dat$rain,p),CRPS=mean(crps))
 cat('Completed model',j,'IS',scores[[j]]$IS95,'RMSE',scores[[j]]$RMSE,'CRPS',scores[[j]]$CRPS,'\n');flush.console()
 saveRDS(list(predictions=all_predictions,scores=scores),file.path(out,'validation_checkpoint.rds'))
}
scores<-do.call(rbind,scores)
for(m in c('IS95','RMSE','CRPS')) scores[[paste0('Rank_',m)]]<-rank(scores[[m]],ties.method='min')
write.csv(scores[order(scores$IS95),],file.path(out,'candidate_scores.csv'),row.names=FALSE)
write.csv(do.call(rbind,all_predictions),file.path(out,'out_of_fold_predictions.csv'),row.names=FALSE)
write.csv(do.call(rbind,fitlog),file.path(out,'fit_log.csv'),row.names=FALSE)
write.csv(dat,file.path(out,'stations_1970.csv'),row.names=FALSE)
# Prediction-score agreement and exact ties are evaluated at full numerical precision.
rank_cor<-cor(scores[c('IS95','RMSE','CRPS')],method='spearman')
write.csv(rank_cor,file.path(out,'rank_correlations.csv'))
cat('Score winners\n');print(scores[c(which.min(scores$IS95),which.min(scores$RMSE),which.min(scores$CRPS)),])
cat('Exact IS ties:',anyDuplicated(scores$IS95),'\n')
# Full-data selected model, to confirm the published parameter values.
choice<-candidates[which.min(scores$IS95),];final<-fit_one(dat,choice)
write.csv(data.frame(Intercept=final$fit$beta[1],Elevation=final$fit$beta[2],Partial_sill=final$fit$cov.pars[1],Nugget=final$fit$nugget,Range=final$fit$cov.pars[2]),file.path(out,'final_ml_parameters.csv'),row.names=FALSE)
# Calibrate Shapiro-Wilk W on the SAME exploratory OLS residuals as the Q-Q plots.
# Under each response scale's working Gaussian spatial null, fit an elevation+x+y
# mean and spherical covariance by ML. Simulate at the actual 189 locations;
# refit the OLS trend in every simulation before computing W.
# W uses OLS residuals, not fitted covariance parameters; covariance is a fitted
# nuisance parameter in the bootstrap data-generating model. Thus refitting the
# covariance in replicates would not change the replicate statistic.
# This is a plug-in, model-conditional diagnostic, not proof of joint Gaussianity.
B<-9999L;X<-model.matrix(~elev+east+north,dat);D<-as.matrix(dist(dat[c('x','y')]))
skewness<-function(z)mean((z-mean(z))^3)/mean((z-mean(z))^2)^1.5
normality<-list();qqdata<-list()
for(i in 1:2) {
 sc<-c('Raw','Log')[i];z<-if(sc=='Log')log(dat$rain) else dat$rain
 candidate<-data.frame(Scale=sc,Trend='Elevation_xy',Covariance='spherical')
 nullfit<-fit_one(dat,candidate)$fit
 Sigma<-matrix(geoR::cov.spatial(as.vector(D),cov.model='spherical',cov.pars=nullfit$cov.pars),nrow(D))
 diag(Sigma)<-diag(Sigma)+nullfit$nugget
 L<-t(chol(Sigma));fit<-lm.fit(X,z);obs<-shapiro.test(fit$residuals)
 set.seed(73100+i)
 Z<-matrix(rnorm(nrow(dat)*B),nrow(dat),B)
 simulated<-drop(X%*%nullfit$beta)+L%*%Z
 residuals_sim<-qr.resid(qr(X),simulated)
 Wsim<-apply(residuals_sim,2,function(r)unname(shapiro.test(r)$statistic))
 count<-sum(Wsim<=unname(obs$statistic));pboot<-(count+1)/(B+1)
 normality[[i]]<-data.frame(Scale=sc,N=nrow(dat),W=unname(obs$statistic),Naive_iid_p=obs$p.value,Spatial_bootstrap_p=pboot,Replicates=B,Extreme=count,MC_SE=sqrt(pboot*(1-pboot)/(B+1)),Skewness=skewness(fit$residuals),Null_partial_sill=nullfit$cov.pars[1],Null_nugget=nullfit$nugget,Null_range=nullfit$cov.pars[2])
 qqdata[[i]]<-data.frame(Scale=sc,Theoretical=qnorm(ppoints(nrow(dat))),Residual=sort(fit$residuals))
 write.csv(data.frame(W=Wsim),file.path(out,paste0('bootstrap_W_',tolower(sc),'.csv')),row.names=FALSE)
 cat('Normality',sc,'W',obs$statistic,'spatial p',pboot,'iid p',obs$p.value,'\n');flush.console()
}
write.csv(do.call(rbind,normality),file.path(out,'normality.csv'),row.names=FALSE)
write.csv(do.call(rbind,qqdata),file.path(out,'qq_residuals.csv'),row.names=FALSE)
saveRDS(list(final=final,normality=normality,scores=scores),file.path(out,'analysis.rds'))
writeLines(trimws(capture.output(sessionInfo()),which='right'),file.path(out,'sessionInfo.txt'))
cat('All analyses completed.\n')
