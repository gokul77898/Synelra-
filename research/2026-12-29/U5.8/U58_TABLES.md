# U5.8 tables

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

Means across 16 independent seeds. All seed scores (private record) · Bootstrap intervals (private record) · Training curves (private record) · Calibration by threshold (private record).

## Frozen block 1

|Arm|A|B|C|D|F|G|trainD|heldstored|heldtop|heldAUC|
|---|---|---|---|---|---|---|---|---|---|---|
|u55|1.0158|0.5482|0.6081|0.3548|0.8590|0.5345|0.3408|0.8086|0.6243|0.3153|
|u56|1.1916|0.5635|0.6048|0.3659|0.8566|0.5436|0.3695|0.9863|0.2181|0.8371|
|u57|1.3415|0.5729|0.5964|0.3477|0.8627|0.5308|0.3539|0.8171|0.6074|0.4987|
|ordinary|1.4547|0.5609|0.3457|0.4290|0.8490|0.5369|0.3619|0.8561|0.0000|0.5000|
|heuristic|1.2572|0.5573|0.5482|0.3542|0.8676|0.5365|0.3581|0.8112|0.7454|0.8933|
|u58|0.9740|0.5023|0.5553|0.3678|0.8155|0.5334|0.3507|0.8112|0.5931|0.5959|
|off|1.0158|0.5482|0.6081|0.3548|0.8590|0.5345|0.3408|0.8086|0.6243|0.3153|
|constant|0.9973|0.5065|0.5651|0.3835|0.8070|0.5347|0.3684|0.8014|0.5794|0.5000|
|shuffled|-0.7416|0.2594|0.2487|0.2637|0.2699|0.4970|0.2518|0.8216|0.6068|0.7179|
|disabled|-0.3049|0.2552|0.2611|0.2604|0.2499|0.4954|0.2555|0.8418|0.0000|0.5000|

## Frozen block 2

|Arm|A|B|C|D|F|G|trainD|heldstored|heldtop|heldAUC|
|---|---|---|---|---|---|---|---|---|---|---|
|u55|1.2741|0.5856|0.6471|0.3600|0.9041|0.5408|0.3716|0.8236|0.6465|0.3060|
|u56|1.3571|0.5895|0.6628|0.3978|0.8992|0.5471|0.3998|0.9811|0.2812|0.7662|
|u57|1.8214|0.5977|0.6230|0.3431|0.9055|0.5438|0.3618|0.8164|0.6139|0.5661|
|ordinary|1.7941|0.5902|0.3672|0.4720|0.8933|0.5421|0.4477|0.8522|0.0000|0.5000|
|heuristic|1.6325|0.5941|0.5820|0.3776|0.9072|0.5384|0.3811|0.8099|0.7461|0.9044|
|u58|1.0831|0.5693|0.5684|0.3568|0.8840|0.5417|0.3791|0.8281|0.6387|0.6525|
|off|1.2741|0.5856|0.6471|0.3600|0.9041|0.5408|0.3716|0.8236|0.6465|0.3060|
|constant|1.1107|0.5697|0.6204|0.3848|0.8713|0.5369|0.3911|0.8281|0.6660|0.5000|
|shuffled|-0.7680|0.2695|0.2637|0.3223|0.2730|0.4894|0.2915|0.8197|0.6439|0.6756|
|disabled|-0.3049|0.2552|0.2611|0.2604|0.2499|0.4954|0.2465|0.8418|0.0000|0.5000|

## Paid training events and cumulative motor change

|Arm|stored|top|rank|trustauc|trustbrier|trustece|total|correctnorm|wrongnorm|
|---|---|---|---|---|---|---|---|---|---|
|u55|0.8994|0.6626|0.7364|0.4177|0.5448|0.5519|438.8716|17.4424|11.3963|
|u56|0.9931|0.7466|0.7518|0.5112|0.6364|0.6656|441.3195|22.1094|8.8481|
|u57|0.8956|0.6737|0.7521|0.6557|0.2865|0.2784|504.9296|18.9485|12.5080|
|ordinary|0.9023|0.0000|0.0000|0.5000|1.0000|1.0000|515.1206|0.0000|38.6287|
|heuristic|0.8975|0.8655|0.9642|0.9137|0.1060|0.1756|443.0104|24.7612|4.7791|
|u58|0.8889|0.6448|0.7255|0.6687|0.2989|0.2899|313.5756|12.3119|7.2281|
|off|0.8994|0.6626|0.7364|0.4177|0.5448|0.5519|438.8716|17.4424|11.3963|
|constant|0.8899|0.6417|0.7210|0.5000|0.2955|0.2561|312.0705|12.0490|8.5908|
|shuffled|0.9025|0.4733|0.5247|0.6043|0.3064|0.3185|335.7539|1.3936|1.3366|
|disabled|0.8795|0.0000|0.0000|0.5000|0.0000|0.0020|0.0000|0.0000|0.0000|

A is navigation return. B recall, C temporal recognition, D delayed reward and F alternation are fractions. G is resource score. Stored and top use every paid D event. Rank conditions on availability. The ordinary comparator timestamps its bank write, which is not a complete description of decaying eligibility. A constant label or constant score is reported at the .5 AUROC convention. Totals are sums of per-step norms.

## Pooled paired probe outcomes

|Arm|Top correct|Events|High|High drops|All drops|Mean norm|Mean ΔP|Flips|Won|Lost|Net|
|---|---|---|---|---|---|---|---|---|---|---|---|
|u55|1|9045|73|8|909|0.0309|0.000926|23|13|4|9|
|u55|0|4632|153|9|539|0.0394|0.001583|17|13|1|12|
|u56|1|11020|17|1|1062|0.0321|0.001107|32|18|5|13|
|u56|0|3752|63|12|438|0.0377|0.001814|15|9|2|7|
|u57|1|9279|3689|304|948|0.0327|0.001354|25|14|4|10|
|u57|0|4462|967|124|555|0.0449|0.001647|28|13|10|3|
|ordinary|1|0|0|0|0|—|—|0|0|0|0|
|ordinary|0|15545|15545|2782|2782|0.0398|0.0025|100|61|19|42|
|heuristic|1|12312|10572|1090|1283|0.0322|0.001203|42|23|5|18|
|heuristic|0|1881|389|51|247|0.0407|0.001502|5|2|2|0|
|u58|1|9087|3222|336|959|0.0217|0.000939|24|16|4|12|
|u58|0|4924|958|118|475|0.0235|0.001015|7|7|0|7|
|off|1|9045|73|8|909|0.0309|0.000926|23|13|4|9|
|off|0|4632|153|9|539|0.0394|0.001583|17|13|1|12|
|constant|1|9360|0|0|932|0.0206|0.000989|28|17|4|13|
|constant|0|5223|0|0|534|0.0263|0.001406|10|5|0|5|
|shuffled|1|4903|554|13|119|0.0045|0.000295|3|2|0|2|
|shuffled|0|5529|1468|82|184|0.0039|0.000111|3|0|2|-2|
|disabled|1|0|0|0|0|—|—|0|0|0|0|
|disabled|0|9637|0|0|0|0.0000|0.0|0|0|0|0|

High means score ≥ .50. Drops exceed .001 in rewarding probability. Only high drops with incorrect top count toward the gate harm endpoint. The paired probe rolls back the motor step. Net is actual reward difference summed over matched decisions. Different controllers earn different numbers of payments.

## 18 directed advancement tests

|Comparison|Null|Change [95% interval]|Paired dz|Holm p|Result|
|---|---|---|---|---|---|
|AUROC vs salience|0.01|-0.3158 [-0.3288, -0.3020]|-11.2748|1|fail|
|AUROC vs recency|0.01|-0.1861 [-0.2121, -0.1582]|-3.2499|1|fail|
|U57 minus U58 harm|0|0.0002 [-0.0009, 0.0012]|0.0688|1|fail|
|total ratio|0.5|0.7151 [0.7046, 0.7258]|32.1925|0.00027466|pass|
|correctnorm ratio|0.4|0.7073 [0.6650, 0.7455]|8.2984|0.00027466|pass|
|P gain vs rollback|0.0002|0.0010 [0.0008, 0.0011]|2.8128|0.00027466|pass|
|Net wins vs rollback|0|0.7500 [0.1875, 1.4375]|0.5809|0.30469|fail|
|D vs u55|0.02|-0.0033 [-0.0443, 0.0365]|-0.0382|1|fail|
|D vs constant|0|-0.0280 [-0.0814, 0.0247]|-0.2509|1|fail|
|D vs heuristic|0|-0.0208 [-0.0618, 0.0241]|-0.2310|1|fail|
|D vs shuffled|0|0.0345 [-0.0469, 0.1217]|0.1936|1|fail|
|D vs disabled|0|0.0964 [0.0312, 0.1602]|0.7107|0.10126|fail|
|A vs u55|-0.1|-0.1910 [-0.3884, -0.0079]|-0.4826|1|fail|
|B vs u55|-0.02|-0.0163 [-0.0303, -0.0033]|-0.5745|1|fail|
|C vs u55|-0.02|-0.0788 [-0.1211, -0.0345]|-0.8570|1|fail|
|F vs u55|-0.02|-0.0201 [-0.0275, -0.0126]|-1.2949|1|fail|
|G vs u55|-0.02|0.0009 [-0.0078, 0.0100]|0.0469|0.0027466|pass|
|heldtop vs u55|-0.02|-0.0078 [-0.0391, 0.0247]|-0.1171|1|fail|

## 24 exploratory two-sided comparisons

|Comparison|Null|Change [95% interval]|Paired dz|Holm p|Result|
|---|---|---|---|---|---|
|A vs u56|0|-0.2740 [-0.4842, -0.0637]|-0.6244|0.31238|uncertain|
|B vs u56|0|-0.0202 [-0.0316, -0.0098]|-0.8909|0.035156|detected|
|C vs u56|0|-0.0944 [-0.1348, -0.0488]|-1.0364|0.033722|detected|
|D vs u56|0|-0.0410 [-0.0768, -0.0033]|-0.5278|0.60291|uncertain|
|F vs u56|0|-0.0152 [-0.0214, -0.0091]|-1.1714|0.0085449|detected|
|G vs u56|0|-0.0054 [-0.0187, 0.0072]|-0.2011|1|uncertain|
|A vs u57|0|-0.7383 [-0.9872, -0.5214]|-1.4986|0.00073242|detected|
|B vs u57|0|-0.0283 [-0.0426, -0.0146]|-0.9756|0.024933|detected|
|C vs u57|0|-0.0547 [-0.0898, -0.0221]|-0.7680|0.10162|uncertain|
|D vs u57|0|0.0137 [-0.0280, 0.0618]|0.1420|1|uncertain|
|F vs u57|0|-0.0215 [-0.0282, -0.0142]|-1.4678|0.0053711|detected|
|G vs u57|0|-0.0022 [-0.0150, 0.0104]|-0.0807|1|uncertain|
|A vs ordinary|0|-0.7109 [-1.0055, -0.4247]|-1.1640|0.0083313|detected|
|B vs ordinary|0|-0.0208 [-0.0358, -0.0072]|-0.6873|0.20508|uncertain|
|C vs ordinary|0|0.2012 [0.1504, 0.2572]|1.7914|0.00073242|detected|
|D vs ordinary|0|-0.1152 [-0.1647, -0.0625]|-1.0603|0.024933|detected|
|F vs ordinary|0|-0.0093 [-0.0187, 0.0016]|-0.4261|1|uncertain|
|G vs ordinary|0|-0.0004 [-0.0117, 0.0095]|-0.0194|1|uncertain|
|A vs constant|0|-0.0276 [-0.1762, 0.1316]|-0.0847|1|uncertain|
|B vs constant|0|-0.0003 [-0.0120, 0.0107]|-0.0136|1|uncertain|
|C vs constant|0|-0.0521 [-0.0879, -0.0169]|-0.6925|0.2067|uncertain|
|D vs constant|0|-0.0280 [-0.0814, 0.0247]|-0.2509|1|uncertain|
|F vs constant|0|0.0127 [0.0014, 0.0252]|0.5027|0.60291|uncertain|
|G vs constant|0|0.0048 [-0.0022, 0.0115]|0.3330|1|uncertain|

Intervals are pointwise. Paired standardized effects use zero as the reference, while decision tests subtract the registered threshold. Deltas for the two activity ratios use division instead of subtraction.

## Development hypotheses

|Arm|AUROC|Brier|ECE|Frozen D|Total L2|
|---|---|---|---|---|---|
|u55|0.4222|0.5041|0.5021|0.3316|279.7269|
|fit|0.4831|0.3031|0.2444|0.3316|191.4705|
|action|0.6030|0.4489|0.4511|0.3038|152.6194|
|gap|0.6957|0.3042|0.3079|0.3611|191.1027|
|explore|0.5261|0.5479|0.5481|0.3594|283.7259|
