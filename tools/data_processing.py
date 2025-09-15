import pandas as pd
import numpy as np
import sys
sys.path.append("..")


# PATH = 


def dataprep2(symbol:str, tf:str):

    df = pd.read_csv(f"{PATH}/data/{symbol}/{symbol}-{tf}.csv")
    df.columns = ["date", "time", "open", "high", "low", "close", "volume"]
    df["datetime"] = pd.to_datetime(df["date"] + " " + df["time"])
    df = df[["datetime", "open", "high", "low", "close", "volume"]]
    df.set_index("datetime", inplace=True)

    return df

def standardize(X):

    mu = X.mean(axis=0)
    std = X.std(axis=0)
    std = np.where(std == 0, 1, std)

    XS = (X - mu) / std

    return XS