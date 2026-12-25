# 跑步与力量训练术语基线

本文件是建 `glossary.tsv` 时的核对基线，不是可直接复制进正文的锁定表。**项目 glossary 才是唯一权威**：每条术语确认后写入 `glossary.tsv`（`original / zh / category / note / forbidden`），正文只按项目 glossary 书写。

标注说明：
- **官译**：有已确认的简体中文出版版本，优先采用官方译名。
- **推荐**：无官方版本或官方未覆盖，采用大陆跑步、健身、举重圈通行译法。
- **待核**：存在多种译法或无法确认，入表前查证并在 `note` 记录依据。

## 目录

1. 已确认的官方中文版与作者名
2. 跑步训练术语
3. 力量训练术语
4. 解剖与生理术语
5. 伤病、营养与恢复
6. 赛事与装备
7. 高频误译提醒

---

## 一、已确认的官方中文版与作者名

| 原书名 | 作者 | 官方简体中文版 / 说明 | 已确认的关键译名 |
| --- | --- | --- | --- |
| Starting Strength: Basic Barbell Training (3rd ed.) | Mark Rippetoe | 《力量训练基础：用5种杠铃动作极速发展身体实力》，北京科学技术出版社，杨嘉辰译 | 作者“马克·瑞比托”；五大动作“深蹲、推举、卧推、硬拉、力量翻” |
| Practical Programming for Strength Training (3rd ed.) | Mark Rippetoe & Andy Baker | 《力量训练计划：用精准计划极速提升力量和运动表现》，北京科学技术出版社，王龙飞译 | 作者“马克·瑞比托”“安迪·贝克”；“一般适应综合征”“初级训练者／中级训练者／高级训练者”“训练的专项性” |
| Daniels' Running Formula (3rd ed.) | Jack Daniels | 《丹尼尔斯经典跑步训练法：世界最佳跑步教练的跑步公式》，浙江人民出版社，沈慧译；第 4 版暂无官方简体版（台版《丹尼爾博士跑步方程式》） | 作者“杰克·丹尼尔斯”；E 轻松跑、M 马拉松配速跑、T 乳酸门槛跑、I 间歇训练、R 重复训练；VDOT（最大摄氧量） |
| Hansons Marathon Method | Luke Humphrey, Keith Hanson, Kevin Hanson | 《汉森马拉松训练法》，人民邮电出版社，王晓刚译 | “卢克·汉弗莱”“凯斯·汉森”“凯文·汉森”（另有版本作“基斯·汉森”，项目锁定其一） |
| Hansons Half-Marathon Method | Luke Humphrey, Keith Hanson, Kevin Hanson | 《汉森半程马拉松训练法》，机械工业出版社，李新健译 | 同上 |
| Hansons First Marathon | Luke Humphrey, Keith Hanson, Kevin Hanson | 暂无确认官方简体中文版；暂译《汉森首马训练法》，入表前核验 | — |
| The Big Book of Endurance Training and Racing / The MAF Method | Philip Maffetone | 《耐力：无伤、燃脂、轻松的 MAF 训练法》，浙江人民出版社；新版《耐力：无伤、燃脂、轻松的 MAF180 训练法（全新升级版）》 | 作者“菲利普·马费通”；MAF“最大有氧能力”；“180 公式” |
| 80/20 Running | Matt Fitzgerald | 暂无确认官方简体中文版；作者通行译名“马特·菲茨杰拉德” | 80/20 法则；1–5 区 |
| Running to the Top | Arthur Lydiard | 暂无确认官方简体中文版；常见译名《奔向巅峰》／《跑向巅峰》，入表前核验 | 作者“阿瑟·利迪亚德” |

> 作者名、书名入 glossary 的 `original / zh / category=人名或书名 / note`，`note` 写明“官方中文版”或“通行译名（暂无官方版）”。

---

## 二、跑步训练术语

| English | 推荐中文 | 备注 |
| --- | --- | --- |
| pace | 配速 | 与 speed（速度）区分 |
| race pace / goal pace | 比赛配速／目标配速 | |
| easy run / easy pace | 轻松跑／轻松配速 | |
| recovery run | 恢复跑 | |
| long run | 长距离跑 | |
| base run / foundation run | 基础跑 | 80/20 体系的低强度课型 |
| tempo run | 节奏跑；乳酸门槛跑 | Daniels 体系 T 强度官译“乳酸门槛跑”；禁用“速度跑” |
| lactate threshold / LT | 乳酸门槛；乳酸阈 | |
| threshold run | 乳酸门槛跑 | |
| interval / interval training | 间歇跑／间歇训练 | Daniels I 强度官译“间歇训练” |
| repetition / repetitions | 重复训练 | Daniels R 强度官译“重复训练”；力量语境才是“重复次数” |
| fartlek | 法特莱克跑 | 瑞典语“速度游戏”，首次出现可括注 |
| hill repeats | 坡道重复跑 | |
| strides | 加速跑练习 | 不等同 stride（步幅）；首次可写“加速跑（strides）” |
| stride length | 步幅 | |
| stride rate / cadence | 步频 | |
| turnover | 换步频率；步频 | 按上下文锁定 |
| progression run | 渐进加速跑 | |
| long slow distance (LSD) | 长距离慢跑（LSD） | 缩写入 allow_latin |
| tempo | 节奏 | 力量训练语境中 tempo 指动作节奏，需按 category 区分 |
| VO2max / maximal oxygen uptake | 最大摄氧量（VO2max） | 缩写入 allow_latin |
| vVO2max | 最大摄氧量速度（vVO2max） | |
| VDOT | VDOT | Daniels 体系训练强度指标，保留原缩写，首次括注说明 |
| running economy | 跑步经济性 | |
| aerobic capacity | 有氧能力 | |
| anaerobic capacity | 无氧能力 | |
| aerobic base | 有氧基础 | |
| aerobic threshold | 有氧阈 | |
| anaerobic threshold | 无氧阈 | |
| maximal heart rate (HRmax) | 最大心率（HRmax） | |
| resting heart rate | 静息心率 | |
| heart rate zone | 心率区间 | 1–5 区按项目统一“1 区…5 区” |
| MAF (Maximum Aerobic Function) | 最大有氧能力（MAF） | 马费通体系核心术语 |
| MAF Test | MAF测试 | |
| 180 Formula | 180公式 | 最大有氧心率公式 |
| 80/20 Rule | 80/20 法则 | |
| polarized training | 极化训练 | |
| low-intensity / moderate-intensity / high-intensity training | 低强度／中等强度／高强度训练 | |
| periodization | 周期化训练 | |
| macrocycle / mesocycle / microcycle | 大周期／中周期／小周期 | |
| base phase | 基础期 | |
| build phase | 强化期 | |
| peak phase | 巅峰期 | |
| taper | 赛前减量；减量期 | |
| peaking | 巅峰状态调整；出峰 | 入表时二选一并锁定 |
| supercompensation | 超量恢复 | |
| cumulative fatigue | 累积疲劳 | Hansons 体系核心概念 |
| overtraining syndrome | 过度训练综合征 | |
| overuse injury | 过度使用性损伤 | |
| cross-training | 交叉训练 | |
| plyometrics | 增强式训练 | 也译“快速伸缩复合训练”，项目锁定 |
| drills | 技术练习；专项练习 | 按上下文锁定 |
| warm-up / cool-down | 热身／整理活动 | cool-down 统一译“整理活动”，不译“冷身” |
| dynamic / static stretching | 动态拉伸／静态拉伸 | |
| negative split / positive split | 后程加速（负分段）／前程过快（正分段） | 首次括注 |
| personal record (PR) / personal best (PB) | 个人最好成绩（PR／PB） | 缩写入 allow_latin |
| DNF / DNS | 未完赛／未出发 | 缩写入 allow_latin |
| time trial | 计时测试；测试跑 | |
| heat acclimation | 热适应 | |
| altitude training | 高海拔训练 | |

### MAF 专项术语（《The MAF Method》项目补充）

| English | 推荐中文 | 备注 |
| --- | --- | --- |
| overfat | 体脂超标 | 指体脂过量足以损害健康，含体重正常者；不等同 `overweight`（超重）或 `obese`（肥胖）；禁用“过胖”“脂肪过量” |
| overfat pandemic | 体脂超标大流行 | 禁用“肥胖大流行” |
| health and fitness | 健康与体能 | 作者把 fitness 定义为身体活动（含锻炼与运动）的质量；不译“健康与健身” |
| fitness | 体能 | 不译“体适能” |
| aerobic deficiency syndrome (ADS) | 有氧缺陷综合征（ADS） | 首次全称，后文用 ADS |
| MAF HR | MAF心率 | 最大有氧心率区间上限 |
| 180 Formula / MAF180 | 180公式／MAF180 | 正文合写 MAF180，不写“MAF 180”；新版官方书名《耐力：无伤、燃脂、轻松的 MAF180 训练法（全新升级版）》 |
| Two-Week Test | 两周测试 | 禁用“双周测试” |
| bent spine syndrome (BSS) | 弯脊综合征（BSS） | 禁用“弯曲脊柱综合征” |
| HPA axis | 下丘脑—垂体—肾上腺轴（HPA轴） | 首次全称，后文用 HPA轴 |
| junk food / healthy food | 垃圾食品／健康食物 | 不写“垃圾食物” |

### 80/20 专项术语（《80/20 Running》项目补充）

| English | 推荐中文 | 备注 |
| --- | --- | --- |
| 80/20 Rule / 80/20 Running | 80/20法则／80/20跑步法 | 数字与“法则／跑步法”之间不加空格 |
| intensity balance | 强度平衡 | 训练计划表末列；L＝低强度，M/H＝中高强度，M/H＝100−L |
| training zone 1–5 | 1区—5区 | 全书统一“1区”…“5区”，不写“1 区” |
| foundation run | 基础跑 | 80/20 体系低强度课型；与 easy run（轻松跑）区分 |
| recovery run | 恢复跑 | |
| speed play run / speed play | 速度游戏跑／速度游戏 | 不含 fartlek 原词时用“速度游戏”，不写“法特莱克跑” |
| fast finish run | 末段加速跑 | 结尾段提速的课型 |
| tempo run | 节奏跑 | 禁用“速度跑” |
| cruise interval run | 巡航间歇跑 | |
| hill repetition run / hill repetitions | 坡道重复跑 | |
| short / long / mixed interval run | 短间歇跑／长间歇跑／混合间歇跑 | |
| long run with speed play | 含速度游戏的长距离跑 | 计划表中的完整课型名，不拆译 |
| long run with fast finish | 末段加速的长距离跑 | 同上 |
| marathon simulator run | 马拉松模拟跑 | 长距离模拟比赛课 |
| cross-train / cross-training | 做交叉训练／交叉训练 | 计划表课型“交叉训练” |
| base / peak / taper phase | 基础期／巅峰期／减量期 | 计划表阶段行跨列居中 |
| base / peak / taper training | 基础训练／巅峰期训练／赛前减量 | |
| step cycle / microcycle / mesocycle | 阶梯周期／小周期／中周期 | |
| hard-easy principle | 难易原则 | |
| talk test | 说话测试 | 判断强度的简易方法 |
| critical velocity / critical velocity test | 临界速度／临界速度测试 | 不译“临界速率” |
| session RPE | 单次训练RPE | 缩写入 allow_latin |
| Borg Scale of Perceived Exertion | 博格主观用力感觉量表 | |
| running form | 跑姿 | 不写“跑步形式” |
| ground contact time / vertical oscillation | 触地时间／垂直振幅 | 跑步技术指标 |
| mileage | 跑量 | 不译“里程数” |
| nonimpact aerobic exercise | 无冲击有氧运动 | 交叉训练类别 |

> 译名以项目 `glossary.tsv` 为准；本表只作建表基线与核对提示。课型名（如 `fast finish run`）与长距离组合课型应整词锁定，避免计划表里出现同义异译。

---

## 三、力量训练术语

| English | 推荐中文 | 备注 |
| --- | --- | --- |
| strength training | 力量训练 | 书名、泛称 |
| resistance training | 抗阻训练 | 与力量训练近义，按原文用词区分 |
| barbell training | 杠铃训练 | |
| weightlifting | 举重（奥运项目）／举铁（口语） | 按上下文 |
| powerlifting | 力量举 | |
| squat | 深蹲 | |
| back squat / front squat | 后蹲／前蹲 | |
| high-bar squat / low-bar squat | 高杠深蹲／低杠深蹲 | 《力量训练基础》核心区分 |
| deadlift | 硬拉 | |
| conventional deadlift / sumo deadlift | 传统硬拉／相扑硬拉 | |
| Romanian deadlift | 罗马尼亚硬拉 | |
| stiff-leg deadlift | 直腿硬拉 | |
| bench press | 卧推 | |
| overhead press / press | 推举；站姿推举 | 《力量训练基础》五大动作之一译“推举” |
| push press | 借力推举 | |
| power clean | 力量翻 | 官译（《力量训练基础》）；社区常见“高翻”，项目锁定其一，禁用混用 |
| clean | 翻铃 | |
| snatch / clean and jerk | 抓举／挺举 | 举重项目动作 |
| pull-up / chin-up | 引体向上（正握）／引体向上（反握） | 首次括注握法 |
| row / barbell row | 划船／杠铃划船 | |
| dip | 双杠臂屈伸 | |
| lunge / split squat | 弓步／分腿蹲 | |
| Bulgarian split squat | 保加利亚分腿蹲 | |
| hip thrust | 臀推 | |
| calf raise | 提踵 | |
| hip hinge | 髋铰链 | |
| hip drive | 髋部发力 | 《力量训练基础》术语，入表前对照官方版核验 |
| progressive overload | 渐进超负荷 | 禁用“渐进式超负荷” |
| linear progression | 线性进阶 | |
| novice / intermediate / advanced | 初级训练者／中级训练者／高级训练者 | 官译（《力量训练计划》）；也可用“新手”，按 project 统一 |
| training age | 训练年限 | |
| set / rep | 组／次 | |
| work set | 正式组 | |
| warm-up set | 热身组 | |
| 1RM (one-rep max) | 单次最大重量（1RM） | |
| RPE (rate of perceived exertion) | 主观用力感觉（RPE） | 也译“自觉用力程度”，项目锁定 |
| failure / train to failure | 力竭／训练到力竭 | |
| volume | 训练量 | |
| intensity | 强度 | |
| frequency | 频率 | |
| tonnage | 总训练量；总吨位 | |
| deload | 卸负；减载；减量周 | 《力量训练计划》统一用“卸负”，其他项目可按语境用减载/减量周 |
| reset | 重置（降重重新进阶） | |
| stall | 停滞 | |
| periodization | 周期化 | |
| hypertrophy | 肌肥大 | |
| maximal strength | 最大力量 | |
| power | 爆发力 | |
| muscular endurance | 肌肉耐力 | |
| Texas Method | 德州方法 | Rippetoe 体系中级计划；《力量训练计划》中文版译名 |
| HLM (Heavy-Light-Medium) | 重—轻—中计划（HLM） | 缩写入 allow_latin |
| Starting Strength (program) | 力量训练基础模型 | 《力量训练计划》用法；与书名《力量训练基础》对应，不再译“起始力量模型” |
| concentric / eccentric / isometric | 向心／离心／等长 | |
| range of motion (ROM) | 动作幅度 | |
| full range of motion | 全幅度动作 | |
| lockout | 锁定 | |
| sticking point | 粘滞点 | |
| spotter | 保护者 | |
| Valsalva maneuver | 瓦氏动作 | |
| bracing | 躯干支撑；核心绷紧 | |
| lifting belt | 举重腰带 | |
| squat rack / power rack | 深蹲架／力量架 | |
| safety pins | 保护杠 | |
| barbell / plate / collar | 杠铃／杠铃片／卡箍 | |
| bumper plate | 缓冲杠铃片 | |
| chalk | 镁粉 | |
| lifting shoes | 举重鞋 | |
| stretch reflex | 牵张反射 | |
| muscle spindle | 肌梭 | |
| motor unit | 运动单位 | |
| muscle fiber | 肌纤维 | |
| slow-twitch / fast-twitch | 慢肌／快肌 | |
| sarcomere | 肌节 | |

### 《Practical Programming for Strength Training》项目补充

| English | 推荐中文 | 备注 |
| --- | --- | --- |
| volume day / intensity day / recovery day | 训练量日／强度日／恢复日 | 德州方法术语；不写“容量日” |
| dynamic effort (DE) | 动态发力（法）／DE组 | 不写“动态努力” |
| split routine | 分化训练 | |
| Starr Model | 斯塔尔模型 | 人名 Starr 统一“斯塔尔” |
| Heavy-Light-Medium (HLM) | 重—轻—中计划（HLM） | |
| accumulation / transition / peaking phase | 累积阶段／过渡阶段／峰值阶段 | |
| rack pull / halting deadlift / snatch-grip deadlift | 架上拉／分段硬拉／宽握硬拉 | |
| deficit deadlift / pause squat / box squat | 垫高硬拉／停顿深蹲／箱式深蹲 | |
| stiff-leg deadlift (SLDL) / Romanian deadlift (RDL) | 直腿硬拉／罗马尼亚硬拉 | |
| power shrug / good morning | 爆发耸肩／早安式体前屈 | good morning 不简写“早安式” |
| glute-ham raise (GHR) | 臀腘升 | |
| lying / seated triceps extension (LTE / STE) | 仰卧三头伸展／坐姿三头伸展 | |
| triceps pushdown / lat pulldown / chin-up / dip | 三头下压／高位下拉／引体向上／双杠臂屈伸 | |
| push press / tire deadlift / farmer’s walk / tire flip / yoke run | 借力推举／轮胎硬拉／农夫行走／轮胎翻转／轭架跑 | |
| fat-bar press / Swiss bar (Football Bar) | 粗杠推举／瑞士杠（橄榄球杠） | |
| TSFOSB (Two Steps Forward, One Step Back) | 进两步退一步（TSFOSB） | |
| work capacity / neuromuscular efficiency | 工作能力／神经肌肉效率 | |
| sarcopenia / atrophy / proprioception | 肌少症／萎缩／本体感觉 | |
| osteopenia / osteoarthritis / myocardial infarction | 骨质减少／骨关节炎／心肌梗死 | |
| glenohumeral joint / SI joint | 盂肱关节／骶髂关节 | |
| gastrocnemius / soleus / plantaris | 腓肠肌／比目鱼肌／跖肌 | |
| Tanner Stage 4 | 坦纳第4期 | |
| compression of morbidity | 疾病压缩 | |

> 本书与《力量训练基础》为同一系列：书名统一《力量训练计划》，作者“马克·瑞比托”“安迪·贝克”，出版社“阿斯加德公司”；《Strong Enough?》统一《够强了吗？》，《Mean Ol' Mr. Gravity》统一《刻薄的老头重力》。


---

## 四、解剖与生理术语

| English | 推荐中文 | 备注 |
| --- | --- | --- |
| glute / glutes | 臀肌 | 不单译“臀部” |
| gluteus maximus / medius / minimus | 臀大肌／臀中肌／臀小肌 | |
| hamstrings | 腘绳肌 | 禁用“腿后侧”替代肌群名 |
| quadriceps | 股四头肌 | |
| adductors / abductors | 内收肌群／外展肌群 | |
| calves | 小腿肌群 | |
| gastrocnemius / soleus | 腓肠肌／比目鱼肌 | |
| tibialis anterior | 胫骨前肌 | |
| spinal erectors | 竖脊肌 | |
| lats / latissimus dorsi | 背阔肌 | |
| traps / trapezius | 斜方肌 | |
| deltoids | 三角肌 | |
| pectoralis major / pecs | 胸大肌 | |
| triceps / biceps | 肱三头肌／肱二头肌 | |
| forearms | 前臂 | |
| grip | 握法；握距 | 按上下文 |
| core | 核心；核心肌群 | |
| rectus abdominis / abs | 腹直肌 | |
| obliques | 腹斜肌 | |
| hip flexors | 髋屈肌 | |
| lower back | 下背部 | |
| posterior chain | 后链 | |
| iliotibial band (IT band) | 髂胫束 | |
| Achilles tendon | 跟腱 | |
| plantar fascia | 足底筋膜 | |
| tendon / ligament / fascia | 肌腱／韧带／筋膜 | 三者不可混用 |
| glycogen | 糖原 | 不写“糖元” |
| ATP | 三磷酸腺苷（ATP） | 缩写入 allow_latin |
| hemoglobin | 血红蛋白 | |
| lactate | 乳酸 | |
| fat oxidation | 脂肪氧化 | |
| bonk / hit the wall | 撞墙 | 跑步语境 |

---

## 五、伤病、营养与恢复

| English | 推荐中文 | 备注 |
| --- | --- | --- |
| DOMS (delayed onset muscle soreness) | 延迟性肌肉酸痛（DOMS） | |
| shin splints | 胫骨应力综合征 | 也译“胫骨内侧应力综合征” |
| plantar fasciitis | 足底筋膜炎 | |
| iliotibial band syndrome (ITBS) | 髂胫束综合征 | |
| runner's knee | 跑者膝 | |
| Achilles tendinopathy | 跟腱病 | |
| tendinitis / tendinopathy | 肌腱炎／肌腱病 | |
| stress fracture | 应力性骨折 | |
| muscle strain / ligament sprain | 肌肉拉伤／韧带扭伤 | |
| cramp | 抽筋；肌肉痉挛 | |
| carbohydrate | 碳水化合物 | |
| carb-loading | 碳水负荷 | |
| electrolyte | 电解质 | |
| sodium | 钠 | |
| hydration | 补水 | |
| sports drink / gel | 运动饮料／能量胶 | |
| protein / fat | 蛋白质／脂肪 | |
| calorie | 卡路里；千卡 | |
| foam roller / foam rolling | 泡沫轴／泡沫轴放松 | |
| massage | 按摩 | |
| sleep | 睡眠 | |

---

## 六、赛事与装备

| English | 推荐中文 | 备注 |
| --- | --- | --- |
| 5K / 10K / half marathon / marathon | 5 公里／10 公里／半程马拉松／全程马拉松 | 正文用中文，课表可保留 5K/10K |
| ultramarathon / trail running | 超级马拉松／越野跑 | |
| triathlon | 铁人三项 | |
| aid station | 补给站 | |
| finish line | 终点线 | |
| bib | 号码布 | |
| pace group / pacer | 配速组／配速员 | |
| heart rate monitor | 心率监测器；心率表 | |
| GPS watch | GPS 手表 | |
| running shoes / racing flats | 跑鞋／竞速鞋 | |
| treadmill | 跑步机 | |
| track / lap | 跑道／圈 | |

---

## 七、高频误译提醒

- `tempo run` ≠ 速度跑 → 节奏跑（Daniels 体系：乳酸门槛跑）。
- `stride`（步幅）与 `strides`（加速跑练习）不是同一个词；`stride rate` 是步频，不是“步幅率”。
- 跑步语境的 `repetition` 是 Daniels 体系的 R 强度“重复训练”，不是力量训练的“重复次数”。
- `set` 是“组”，`rep` 是“次”；`work set` 是“正式组”，不是“工作组”。
- `clean` 在杠铃语境是“翻铃／力量翻”，不是“干净”；`press` 是“推举”，不是“按压”。
- `hip drive` 是“髋部发力”，不是“臀部驱动”；`hinge` 是“铰链”。
- `glutes` 是“臀肌”，`hamstrings` 是“腘绳肌”，不要写成部位词“臀部”“腿后侧”。
- `volume` 是“训练量”，`load` 是“负荷”，`intensity` 是“强度”，三者不互换。
- `core` 是“核心（肌群）”，不是“核心力量”自动替换；原文有 strength 才写力量。
- `conditioning` 是“体能训练”；`strength and conditioning coach` 是“体能教练”。
- `form` 在动作语境是“动作姿势／技术动作”，不是“形式”。
- `failure` 是“力竭”；`fatigue` 是“疲劳”，两者不混。
- `taper` 是“赛前减量／减量期”，不是“锥形”；`peaking` 是“巅峰期／出峰”。
- `bonk / hitting the wall` 是“撞墙”，不是“撞墙期”以外生造词。
- `negative split` 是“后程加速（负分段）”，不是“负分裂”。
- `overuse injury` 是“过度使用性损伤”，不是“过度使用伤”。
- `overfat` 是“体脂超标”（含体重正常者），不要与 `overweight`（超重）、`obese`（肥胖）混用。
- `health and fitness` 是“健康与体能”，“fitness”在此作者体系里指身体活动的质量，不译“健身”“体适能”。
- `MAF180` 合写，不写“MAF 180”；`MAF测试`、`180公式`、`两周测试` 等术语内部不加中拉空格。
- `a game changer` 不译“游戏规则改变者”；按语境译“带来根本改变的做法”“转折点”。

---

许可证：本文档采用 [CC BY-SA 4.0](../../../LICENSES/CC-BY-SA-4.0.txt)；代码使用 GPL-3.0-or-later，详见仓库根目录 LICENSE.md。
