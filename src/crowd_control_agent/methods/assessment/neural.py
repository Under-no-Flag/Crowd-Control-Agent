"""Fit the comparison's no-confirmation neural surrogate in the Alphapose environment."""
import json
import sys


def fit(data):
    import numpy as np
    import sklearn
    from sklearn.neural_network import MLPRegressor
    from sklearn.preprocessing import StandardScaler
    x=np.asarray(data["x"],dtype=float)
    y=np.asarray(data["y"],dtype=float)
    sx,sy=StandardScaler().fit(x),StandardScaler().fit(y)
    model=MLPRegressor(hidden_layer_sizes=(8,),activation="tanh",solver="lbfgs",
                       alpha=.1,max_iter=600,random_state=1811)
    model.fit(sx.transform(x),sy.transform(y))
    values=sy.inverse_transform(model.predict(sx.transform(data["predict"])))
    return {"predictions":values.tolist(),"interpreter":sys.executable,"sklearn":sklearn.__version__,
            "fit_samples":len(x),"iterations":model.n_iter_}


if __name__=="__main__":
    print(json.dumps(fit(json.load(sys.stdin)),allow_nan=False))
