# U6.1 numerical results

> Public evidence copy. Implementation, raw evidence and reproduction artifacts remain private. Original reported measurements are preserved; unavailable artifact links have been converted to plain text.

Brackets are 95% percentile bootstrap intervals on independent seeds. Raw fractions, margins and scores are shown without converting to percentages. The only corrected inferences are in the last table. A = navigation return, B = delayed recall, C = temporal recognition, D = delayed reward, F = alternating actions, G = resource allocation. Mixed is the equal-family score after dividing A by 24.

## Restored historical U6 checkpoints

16 historical seeds, 32 paired histories per seed. Margin is rewarding motor probability minus the largest alternative. Flip is first action disagreement against intact. Fixed and live changes count changed choices per encounter over the complete encounter. Total is mean earned live reward per encounter. Best uses privileged selection and a separate best intervention per task on the same test data.

|Route|Win_95%|Target_p|Margin|Flip|Fixed|Live|Total|
|---|---:|---:|---:|---:|---:|---:|---:|
|intact|0.4121 [0.3682, 0.4609]|0.4177|-0.1178|0.0000|0.0000|0.0000|5.3330|
|bound|0.3486 [0.3105, 0.3877]|0.3443|0.0388|0.6084|4.7500|4.7490|2.2734|
|shared|0.3809 [0.3408, 0.4258]|0.3856|-0.1776|0.0596|0.7305|0.6123|5.0801|
|normalized|0.4258 [0.3760, 0.4785]|0.4529|0.0431|0.2529|2.3086|1.8203|4.4297|
|nearest|0.4297 [0.3818, 0.4775]|0.4339|0.0759|0.5713|4.2910|4.3057|2.7637|
|best|0.5371 [0.4932, 0.5811]|0.5296|0.1748|0.3018|1.5938|1.5430|5.2051|

Frozen six-skill performance after historical mixed training, on separate 24-encounter streams per skill. Best reselects on each of these streams.

|Route|Mixed|A|B|C|D|F|G|
|---|---:|---:|---:|---:|---:|---:|---:|
|intact|0.4916|2.0128|0.5625|0.5833|0.3411|0.8581|0.5208|
|bound|0.2950|1.0675|0.3568|0.2344|0.3646|0.2593|0.5104|
|shared|0.4605|0.9034|0.4961|0.5859|0.2969|0.8212|0.5252|
|normalized|0.4712|2.1649|0.6042|0.4766|0.4323|0.6934|0.5304|
|nearest|0.3426|1.1826|0.4674|0.2552|0.5000|0.2830|0.5009|
|best|0.5523|2.5560|0.6094|0.6042|0.5599|0.8583|0.5755|

## Fresh stage 1 · opposite maps after paired lead-ins

24 pairs per seed and controller. The target is always the actual first motor payoff, even when received later.

|Model|Win_95%|D|F|P(target)|Margin|Total|
|---|---:|---:|---:|---:|---:|---:|
|u55|0.4466 [0.4128, 0.4818]|0.3646|0.5286|0.4441|-0.0634|5.5872|
|u6|0.4701 [0.4440, 0.4961]|0.3828|0.5573|0.4655|0.0094|5.5833|
|normalized|0.5690 [0.5299, 0.6068]|0.6432|0.4948|0.5602|0.2562|4.5443|
|routed|0.6810 [0.6510, 0.7109]|0.8307|0.5312|0.6772|0.4572|4.3268|
|off|0.3880 [0.3477, 0.4297]|0.3177|0.4583|0.3909|-0.0846|4.5677|
|random|0.3633 [0.3242, 0.4062]|0.3073|0.4193|0.3639|-0.1127|3.9792|
|shared|0.4297 [0.3971, 0.4648]|0.3047|0.5547|0.4336|-0.0674|5.5195|
|ordinary|0.4102 [0.3737, 0.4479]|0.4193|0.4010|0.4198|-0.0692|5.6094|
|disabled|0.2422 [0.2109, 0.2708]|0.2500|0.2344|0.2406|-0.2015|1.6458|
|oracle|0.7591 [0.7174, 0.8008]|0.8568|0.6615|0.7489|0.5748|4.2708|
|additive|0.4583 [0.4180, 0.5104]|0.3672|0.5495|0.4507|-0.0138|5.5026|

|Routed_intervention|Win_95%|P(target)|Margin|Flip|Total|
|---|---:|---:|---:|---:|---:|
|intact|0.6810 [0.6510, 0.7109]|0.6772|0.4572|0.0000|4.3268|
|swap|0.1315 [0.1016, 0.1641]|0.1279|-0.6486|0.6914|3.0026|
|relevant|0.3646 [0.3333, 0.3958]|0.3751|0.0006|0.3776|3.8008|
|irrelevant|0.6810 [0.6510, 0.7109]|0.6772|0.4572|0.0000|4.3268|

## Stages 2 and 3 · switching and retention

Before and after refer to mixed opposing-pair accuracy across all encounters around C training. Switch and stay are pre-C. Loss is before minus after. Restore columns replace old common contacts, old bound contacts or the entire earlier motor array with mask.

|Model|Before|Switch|Stay|Third|After|Loss|Common|Bound|Both|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|u55|0.4593|0.4387|0.4608|0.5684|0.3789|0.0804|0.4492|0.3809|0.4554|
|u6|0.4854|0.3549|0.4879|0.5983|0.3913|0.0941|0.4795|0.3949|0.4840|
|normalized|0.5547|0.2241|0.5679|0.4375|0.4779|0.0768|0.5182|0.5212|0.5537|
|routed|0.6549|0.1493|0.6757|0.4141|0.5368|0.1182|0.5638|0.5938|0.6188|
|off|0.4059|0.4092|0.4063|0.4128|0.3522|0.0537|0.3942|0.3646|0.4082|
|random|0.3659|0.4157|0.3645|0.3398|0.3444|0.0215|0.3506|0.3506|0.3630|
|shared|0.4447|0.4257|0.4440|0.5827|0.3587|0.0859|0.4401|0.3636|0.4450|
|ordinary|0.4264|0.4525|0.4261|0.3906|0.4105|0.0160|0.4212|0.4144|0.4163|
|disabled|0.2487|0.2855|0.2473|0.2292|0.2484|0.0003|0.2484|0.2484|0.2484|
|oracle|0.7575|0.7242|0.7588|0.4635|0.7445|0.0130|0.7578|0.7445|0.7578|
|additive|0.4707|0.3533|0.4743|0.5723|0.3779|0.0928|0.4619|0.3809|0.4665|

## Stage 4 · new timing and unfamiliar combinations

Prior refers to the post-C state. Frozen accuracy is evaluated independently of live learning. Reward counts every earned payoff on the full online tape.

|Model|Prior_frozen|Fresh_frozen|Prior_live|Fresh_live|Prior_reward|Fresh_reward|
|---|---:|---:|---:|---:|---:|---:|
|u55|0.3548|0.2464|0.3577|0.3053|406.1875|188.5625|
|u6|0.3545|0.2493|0.3587|0.2786|386.5625|172.6875|
|normalized|0.4154|0.2484|0.4242|0.2988|347.1250|216.8750|
|routed|0.4440|0.2507|0.4535|0.2985|338.5000|210.0000|
|off|0.3252|0.2575|0.3285|0.2904|354.3750|213.1875|
|random|0.3415|0.2507|0.3428|0.2692|316.0000|192.4375|
|shared|0.3473|0.2467|0.3545|0.2764|390.0000|175.5625|
|ordinary|0.4092|0.2467|0.4102|0.2839|422.3750|189.2500|
|disabled|0.2503|0.2507|0.2503|0.2507|145.1875|145.1250|
|oracle|0.7441|0.2422|0.7513|0.3363|400.3750|223.3125|
|additive|0.3496|0.2490|0.3561|0.2764|386.3750|171.6875|

## Stage 5 · persistent schedule

Each row trains from scratch for 32,640 interactions before a 5,952-decision frozen evaluation. CPU seconds include training and evaluation.

|Model|Mixed_95%|Reward|A|B|C|D|F|G|CPU_s|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|u55|0.4855 [0.4741, 0.4968]|1543.8050|1.9583|0.5586|0.5098|0.3574|0.8801|0.5258|0.7616|
|u6|0.4751 [0.4608, 0.4889]|1494.3925|1.7150|0.5436|0.5436|0.3177|0.8645|0.5098|0.6270|
|normalized|0.4492 [0.4375, 0.4607]|1332.8300|2.0230|0.5492|0.3750|0.4798|0.6986|0.5082|0.6969|
|routed|0.4599 [0.4425, 0.4763]|1289.8425|1.7171|0.5482|0.3639|0.5833|0.6775|0.5150|0.6719|
|off|0.4052 [0.3941, 0.4151]|1220.8550|0.6626|0.4658|0.3874|0.3014|0.7431|0.5056|0.7322|
|random|0.3900 [0.3744, 0.4065]|1080.6175|0.8691|0.4440|0.3841|0.3555|0.6000|0.5200|0.6681|
|shared|0.4737 [0.4589, 0.4882]|1454.2050|1.2632|0.5592|0.5332|0.3125|0.8629|0.5219|0.6577|
|ordinary|0.4743 [0.4622, 0.4867]|1490.9550|1.4702|0.5573|0.3691|0.4570|0.8796|0.5215|0.5729|
|disabled|0.2367 [0.2273, 0.2462]|466.1550|-0.5036|0.2409|0.2266|0.2448|0.2466|0.4824|0.4981|
|oracle|0.5390 [0.5306, 0.5471]|1551.7800|4.4228|0.5843|0.4622|0.8333|0.6409|0.5289|0.6479|
|additive|0.4694 [0.4542, 0.4833]|1456.2925|1.4666|0.5290|0.5540|0.3073|0.8543|0.5109|0.6098|

## Stage 5 · original schedule

Each row trains from scratch for 32,640 interactions before a 5,952-decision frozen evaluation. CPU seconds include training and evaluation.

|Model|Mixed_95%|Reward|A|B|C|D|F|G|CPU_s|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|u55|0.4955 [0.4856, 0.5053]|1482.9550|1.3342|0.5544|0.6393|0.3190|0.8703|0.5343|0.7698|
|u6|0.4796 [0.4677, 0.4914]|1432.9300|1.2610|0.5251|0.6276|0.3027|0.8417|0.5282|0.6229|
|normalized|0.4154 [0.4036, 0.4280]|1200.2925|1.0929|0.4850|0.4414|0.3366|0.6790|0.5048|0.7061|
|routed|0.4285 [0.4189, 0.4387]|1212.4925|1.0878|0.4857|0.5078|0.3307|0.6810|0.5202|0.6728|
|off|0.4281 [0.4148, 0.4408]|1221.8175|0.5378|0.4528|0.5365|0.2962|0.7410|0.5197|0.7387|
|random|0.4090 [0.3967, 0.4210]|1145.0050|0.7299|0.4395|0.4961|0.3040|0.6629|0.5211|0.6684|
|shared|0.4885 [0.4757, 0.5007]|1441.3800|1.1478|0.5547|0.6211|0.3275|0.8522|0.5276|0.6631|
|ordinary|0.4506 [0.4346, 0.4674]|1466.3050|1.4439|0.5570|0.3314|0.3555|0.8700|0.5299|0.5767|
|disabled|0.2377 [0.2289, 0.2470]|468.0925|-0.4925|0.2386|0.2233|0.2513|0.2461|0.4876|0.5015|
|oracle|0.5452 [0.5363, 0.5537]|1552.3425|4.2744|0.5811|0.4707|0.8561|0.6502|0.5347|0.6558|
|additive|0.4726 [0.4599, 0.4842]|1389.8425|1.0700|0.5036|0.6445|0.2975|0.8248|0.5204|0.6122|

## Locked statistical gate

Positive differences favor U6.1. Paired is absolute accuracy. Hits count the seeds strictly above the registered margin. Non-inferiority margins are negative.

|Test|Margin|Estimate|Low|High|Hits|P|Holm|Pass|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|paired|0.55|0.6810|0.6510|0.7109|16/16|0.000015|0.000229|1|
|swap|0.02|0.5495|0.5052|0.5911|16/16|0.000015|0.000229|1|
|lesion|0.02|0.3164|0.2891|0.3464|16/16|0.000015|0.000229|1|
|u6|0.02|0.2109|0.1875|0.2344|16/16|0.000015|0.000229|1|
|normalized|0.02|0.1120|0.0846|0.1393|16/16|0.000015|0.000229|1|
|off|0.02|0.2930|0.2526|0.3320|16/16|0.000015|0.000229|1|
|random|0.02|0.3177|0.2682|0.3620|16/16|0.000015|0.000229|1|
|switching|0.01|0.1696|0.1462|0.1940|16/16|0.000015|0.000229|1|
|interference|0.01|0.0107|-0.0176|0.0397|10/16|0.227249|1.000000|0|
|loss|0.01|-0.0241|-0.0531|0.0046|4/16|0.989365|1.000000|0|
|retention|-0.02|0.1455|0.1097|0.1862|16/16|0.000015|0.000229|1|
|acquire|-0.02|-0.1842|-0.2448|-0.1204|2/16|0.999741|1.000000|0|
|original|0.01|-0.0670|-0.0744|-0.0596|0/16|1.000000|1.000000|0|
|persistent|0.01|-0.0256|-0.0431|-0.0099|3/16|0.997910|1.000000|0|
|reward|0|-253.9625|-293.0134|-214.0247|0/16|1.000000|1.000000|0|
