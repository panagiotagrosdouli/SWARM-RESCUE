"""Independent retrospective goal acceptance. No ground-truth control input."""
import math

def evaluate_waypoints(rows,limit=.23):
    if not math.isfinite(limit) or limit<=0:raise ValueError("invalid error threshold")
    errors=[]
    for row in rows:
        try:
            a,b=row["goal"],row["truth"]
            if row["fresh"] is not True or len(a)!=2 or len(b)!=2 or not all(math.isfinite(x) for x in (*a,*b)):raise ValueError()
            e=math.dist(a,b)
        except (ValueError,TypeError,KeyError):e=None
        errors.append(e)
    return {"limit_m":limit,"count":len(rows),"errors_m":errors,
            "max_error_m":max((e for e in errors if e is not None),default=None),
            "passed":bool(errors) and all(e is not None and e<=limit for e in errors)}
