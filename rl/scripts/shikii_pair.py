"""同じ道どうしの差。python shikii_pair.py 基準の名前 (shikii_runs*.pt を読む)"""
import glob, sys, torch
k = {}
for f in sorted(glob.glob("/project/out/shikii_runs*.pt")): k.update(torch.load(f)["keep"])
a = sys.argv[1]
for b in k:
    m = k[a][0] & k[b][0]; e = k[a][2][m] - k[b][2][m]; t = k[a][1][m] - k[b][1][m]
    print("[PAIR]", a, "-", b, "揺れ差 %.3f ± %.3f (%.1f%%) 時間差 %.2f 秒" % (e.mean(), 1.96 * e.std() / m.sum() ** .5, 100 * e.mean() / k[b][2][m].mean(), t.mean()))
