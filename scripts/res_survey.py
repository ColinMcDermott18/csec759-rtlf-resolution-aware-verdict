import sys, glob, os, csv
import numpy as np
from math import gcd
from functools import reduce
Q = "datasets/measurements_qualitative"
libs = ["NSS-3.87","GNUTLS-3.7.8","BOTAN-2.19.3","TLSLITE_NG-0.8.0-alpha43","MBEDTLS-3.3.0","MATRIXSSL-4.6.0"]
out = open("derived/res_survey.csv","w",newline="")
w = csv.writer(out)
w.writerow(["lib","attack","file","n_base","n_mod","R","uvf","median_base","median_mod"])
for lib in libs:
    for att in ["Bleichenbacher","PaddingOracle","Lucky13"]:
        for f in sorted(glob.glob(f"{Q}/{lib}/{att}/*.csv")):
            b=[];m=[]
            with open(f) as fh:
                next(fh)
                for line in fh:
                    k,v = line.rstrip("\n").split(",")
                    (b if k.strip()=="BASELINE" else m).append(int(float(v)))
            a=np.array(b+m,dtype=np.int64)
            u=np.unique(a)
            d=np.diff(u)
            R=int(reduce(gcd,d.tolist())) if len(d) else 0
            w.writerow([lib,att,os.path.basename(f),len(b),len(m),R,round(len(u)/len(a),4),int(np.median(b)),int(np.median(m))])
        print(lib,att,"done",flush=True)
out.close()
