from sklearn.ensemble import IsolationForest

def detect_anomalies(df, contamination=0.1):
    model = IsolationForest(contamination=contamination)
    features = df[["value","level_code","msg_len"]]
    df["anomaly"] = model.fit_predict(features)
    return df
