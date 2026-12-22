"""Cartographers: fixed, low-dimensional log-half-life regressions."""
from math import exp, log10
from statistics import mean
from landscape import load

TARGETS = ((103,161), (106,162), (108,164), (110,166))
MODELS = ("coordinates", "bulk_pair", "shell")


def features(z, n, model):
    a = z+n
    x, y = (z-109)/10, (n-160)/20
    if model == "coordinates":
        return [x, y]
    f = [x, y, (z*z/a-44)/4, ((n-z)/a-.18)*50,
         z%2, n%2, (z%2)*(n%2)]
    if model == "bulk_pair":
        return f
    if model != "shell":
        raise ValueError(model)
    return f + [exp(-.5*((v-c)/2)**2) for v,c in
                ((n,152),(n,162),(z,108))]


def solve(matrix, rhs):
    """Partial pivoting for the small regularized normal equations."""
    rows = [list(row)+[val] for row,val in zip(matrix,rhs)]
    for i in range(len(rows)):
        j = max(range(i,len(rows)), key=lambda k: abs(rows[k][i]))
        rows[i],rows[j] = rows[j],rows[i]
        pivot = rows[i][i]
        if abs(pivot) < 1e-12:
            raise ValueError("singular design")
        rows[i] = [v/pivot for v in rows[i]]
        for k,row in enumerate(rows):
            if i != k:
                rows[k] = [v-row[i]*w for v,w in zip(row,rows[i])]
    return [row[-1] for row in rows]


def fit(data, model):
    rows = [features(*key,model) for key in data]
    center = list(map(mean,zip(*rows)))
    columns = [[v-m for v in col] for col,m in zip(zip(*rows),center)]
    y = list(data.values())
    intercept = mean(y)

    def dot(a,b):
        return sum(x*y for x,y in zip(a,b))

    gram = [[dot(a,b)+int(i==j) for j,b in enumerate(columns)]
            for i,a in enumerate(columns)]
    beta = solve(gram,[dot(a,[v-intercept for v in y]) for a in columns])

    def predict(key):
        return intercept+dot(beta,[v-m for v,m in zip(features(*key,model),center)])
    return predict


def forecasts(points):
    train = {k:log10(v.seconds) for k,v in points.items() if v.category=="evaluated"}
    if len(train)!=176 or any(points[k].category!="estimate" for k in TARGETS):
        raise ValueError("Unexpected training window or target overlap")
    rules = {m:fit(train,m) for m in MODELS}
    for key in TARGETS:
        yield key, {"nubase":log10(points[key].seconds),
                    **{m:f(key) for m,f in rules.items()}}


if __name__ == "__main__":
    for key, values in forecasts(load()):
        print(*key, *(f"{m}={v:.8f}" for m,v in values.items()))
