"""Category daily forecasting. Chronological selection and untouched 56-day test.

Ridge regression uses only known calendar features and a bounded trend. No test
values enter training, hyperparameter selection or model choice.
"""
from datetime import timedelta
import numpy as np
import pandas as pd


def features(dates,origin):
    ds=pd.DatetimeIndex(dates);t=np.asarray((ds-pd.Timestamp(origin)).days,dtype=float)
    dow=np.asarray(ds.dayofweek)
    return np.column_stack([np.ones(len(ds)),t/730,np.sin(2*np.pi*t/365.25),np.cos(2*np.pi*t/365.25),np.array([np.isin(dow,[i]).astype(float) for i in range(1,7)]).T,np.isin(ds.month,[10,11]).astype(float),np.isin(ds.month,[11,12,1,2]).astype(float)])


def ridge_predict(train_dates,y,predict_dates,alpha=8):
    x=features(train_dates,train_dates[0]);z=features(predict_dates,train_dates[0])
    penalty=np.eye(x.shape[1])*alpha;penalty[0,0]=0
    beta=np.linalg.solve(x.T@x+penalty,x.T@y)
    return np.maximum(0,z@beta)


def seasonal_naive(y,h):
    if not len(y):return np.zeros(h)
    return np.resize(y[-7:] if len(y)>=7 else np.array([np.mean(y)]),h)


def evaluate(y,p):
    return dict(mae=float(np.mean(abs(y-p))),wape=float(abs(y-p).sum()/abs(y).sum()) if abs(y).sum() else None)


def forecast_categories(s,start,end):
    result=[];scores=[]
    full_dates=pd.date_range(start,end)
    for cat in sorted(s.category.unique()):
        observed=s[s.category.eq(cat)].groupby('order_date').fulfilled_qty.sum()
        y=observed.reindex(full_dates.strftime('%Y-%m-%d'),fill_value=0).to_numpy(dtype=float)
        split=len(y)-56
        train,truth=y[:split],y[split:]
        train_dates,test_dates=full_dates[:split],full_dates[split:]
        baseline=seasonal_naive(train,56); model=ridge_predict(train_dates,train,test_dates)
        # Model is chosen exclusively on a 28-day pre-test validation period.
        inner=len(train)-28
        val_base=seasonal_naive(train[:inner],28)
        val_model=ridge_predict(train_dates[:inner],train[:inner],train_dates[inner:])
        chosen='Calendar ridge' if evaluate(train[inner:],val_model)['mae']<evaluate(train[inner:],val_base)['mae'] else 'Seasonal naive'
        for name,pred in [('Seasonal naive',baseline),('Calendar ridge',model)]:
            scores.append(dict(category=cat,model=name,selected=name==chosen,train_end=str(train_dates[-1].date()),test_start=str(test_dates[0].date()),test_end=str(test_dates[-1].date()),test_days=56,**evaluate(truth,pred)))
        future_dates=pd.date_range(pd.Timestamp(end)+timedelta(days=1),periods=30)
        future=ridge_predict(full_dates,y,future_dates) if chosen=='Calendar ridge' else seasonal_naive(y,30)
        val_residual=abs(train[inner:]-(val_model if chosen=='Calendar ridge' else val_base))
        error=float(np.quantile(val_residual,.90))
        for d,actual,bp,mp in zip(test_dates,truth,baseline,model):
            result.append(dict(category=cat,date=str(d.date()),kind='Backtest',actual=float(actual),baseline=float(bp),forecast=float(mp if chosen=='Calendar ridge' else bp),lower=None,upper=None,model=chosen))
        for d,pred in zip(future_dates,future):
            result.append(dict(category=cat,date=str(d.date()),kind='Future',actual=None,baseline=None,forecast=float(pred),lower=max(0,float(pred-error)),upper=float(pred+error),model=chosen))
    return pd.DataFrame(result),pd.DataFrame(scores)
