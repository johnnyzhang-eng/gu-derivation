# 青茅山首批场景与规则卡

> 以下为首批规则卡的历史标注。最新运行情况见[当前复验说明](REVIEW_CURRENT.md)。

2026-12-07，版本1。34卡：24 A原文范围事实、1 B推导、1 U用户自定义框架、6 C模拟/产品规则、2未知。**尚未实现游戏执行handler。** A等级只针对所述范围的事实；人物说法、时代和特殊条件必须保留，不代表原文已提供完整数值公式或独立人工认证。

两项比例分母的解释口径（自然恢复、月刃消耗）单独标B，不能随A事实一并宣称原文明确。完整结构在本地data/knowledge/acceptance-2026-12-07/rule-cards.json。

## QM-01 · 开窍与希望蛊 [A]

希望蛊光流汇入体内，光团积累后开窍；这是所述开窍场景，不等于所有开窍法都相同。

适用：青茅山所述开窍场景；符合场景参与资格。

例外/边界：其他开窍手段另登记，不能由此排除。

参数：null；参数来源：none。

未来执行：创建空窍，不自动推进成其他境界。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c5 第37行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第5章.txt)、[gu-zhen-ren-main/v1/c5 第56行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第5章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-02 · 常规资质四等 [A]

通常分甲、乙、丙、丁；不是所有人都有修行资质。

适用：普通资质口径。

例外/边界：特殊体质/改变资质机制独立处理。

参数：null；参数来源：none。

未来执行：验证资质标签，未知阈值不编造。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c4 第48行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第4章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-03 · 方源早期资质样本 [A]

当时四成四、丙等；不能写成重生角色一律此值。

适用：原著该时点方源。

例外/边界：不作为所有随机/自定义主角默认值。

参数：{"sampleFraction":"0.44","sampleGrade":"丙"}；参数来源：scoped_canon_sample。

未来执行：提供可选原著样本。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c6 第9行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第6章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-04 · 表现不等于资质 [A]

聪颖等表现不能反推资质必高，需测试。

适用：资质未被合法鉴定。

例外/边界：测试和伪装也须检查来源。

参数：null；参数来源：none。

未来执行：显示未知/传闻，不由文采给甲等。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c6 第32行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第6章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-05 · 空窍光膜与元海 [A]

希望蛊炸裂凝成光膜支撑空窍，内部为元海。

适用：所述早期凡人空窍。

例外/边界：不同阶段窍壁形态须扩展规则。

参数：null；参数来源：none。

未来执行：记录空窍与真元域。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c6 第5行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第6章.txt)、[gu-zhen-ren-main/v1/c6 第6行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第6章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-06 · 初期境界真元类型 [A]

一转青铜、二转赤铁、三转白银。

适用：一至三转通常真元。

例外/边界：小境界品质和特殊手段另判。

参数：{"1":"青铜","2":"赤铁","3":"白银"}；参数来源：scoped_canon_sample。

未来执行：校验真元品质，不混用仙元。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c22 第18行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第22章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-07 · 自然恢复的有限样本 [A]

该段丙等方源约每小时四分，六小时二成四；不能外推所有资质、境界。

适用：第十节该丙等方源状态。

例外/边界：其他资质/境界速率未由此确定；一成/四分按空窍容量计量是本版解释口径，字段不得冒充原文明确的统一计算公式。

参数：{"samplePerGameHour":"0.04","rounding":"未定"}；参数来源：B: fractional denominator interpreted as aperture capacity; calibrate separately。

未来执行：恢复不超过角色容量。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c10 第47行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第10章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-08 · 元石补充 [A]

可汲取元石中的自然元力；不是凭空补满。

适用：拥有元石及可吸收条件。

例外/边界：精确换算率不能由本卡统一设定。

参数：null；参数来源：none。

未来执行：消耗持有资源后恢复。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c10 第48行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第10章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-09 · 元石双重用途 [A]

元石兼具货币与修行资源属性。

适用：所述凡人经济环境。

例外/边界：特殊时代/货币机制另设。

参数：null；参数来源：none。

未来执行：库存与交易使用同一资产。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c8 第34行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第8章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-10 · 本命蛊损毁后果 [A]

第一只为本命蛊，性命交修；灭亡会令蛊师重创，不能推成任何蛊毁就必死。

适用：该蛊为本命蛊。

例外/边界：不等同所有蛊损毁都必死。

参数：null；参数来源：none。

未来执行：登记本命绑定与重创后果。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c8 第16行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第8章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-11 · 炼化意志抵抗 [A]

蛊是生灵，有自身意志；炼化抹去意志，因而反抗。

适用：需要炼化的蛊；当前能力允许尝试。

例外/边界：有主/特殊气息等额外条件须另查。

参数：null；参数来源：none。

未来执行：投入资源并允许失败/反噬。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c10 第27行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第10章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-12 · 炼化成本不是常数 [A]

第11节估计意志不顽强五块，顽固则至少八块；是该人物当时估计，不是普适成功率公式。

适用：方源当时估计。

例外/边界：五块/至少八块不是全局炼化价目表。

参数：{"sampleWeakWill":5,"sampleStrongWillMinimum":8,"unit":"元石"}；参数来源：scoped_canon_sample。

未来执行：先形成可见估计，真实结算记录版本。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c11 第63行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第11章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-13 · 月光蛊基础喂养 [A]

该场景每天早晚两顿，每顿两片月兰花瓣。

适用：第23节的月光蛊。

例外/边界：知心草配餐可变更花瓣量。

参数：{"mealsPerDay":2,"petalsPerMeal":2}；参数来源：scoped_canon_sample。

未来执行：生成早晚喂养计划，扣实际库存。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c23 第36行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第23章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-14 · 酒虫与青竹酒 [A]

该场景一坛供四天；坛容量未据此统一成体积单位。

适用：该场景酒虫、青竹酒坛。

例外/边界：坛体积未知，不能统一所有酒。

参数：{"daysPerJar":4}；参数来源：scoped_canon_sample。

未来执行：登记饮酒周期和欠喂后果待规则。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c23 第36行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第23章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-15 · 知心草辅助食料 [A]

掺一根知心草后，每顿一片花瓣即可；不能忽略辅助食料本身的消耗。

适用：每顿一根知心草配餐。

例外/边界：不可只减花瓣而不扣知心草。

参数：{"petalsPerMeal":1,"grassPerMeal":1}；参数来源：scoped_canon_sample。

未来执行：配方替换同时扣两类资产。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c39 第57行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第39章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-16 · 酒虫凝练真元 [A]

早期酒虫能把一转真元品质提升一个小境界；不是无成本提升角色大境界。

适用：第29节早期酒虫场景。

例外/边界：高阶适用范围/上限不可从这一句外推。

参数：null；参数来源：none。

未来执行：提供受约束凝练动作。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c29 第27行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第29章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-17 · 月刃有效距离 [A]

第24节解释有效距离十米；不得把三转家老示范中的飞行消散距离当新人有效射程。

适用：第24节初学场景。

例外/边界：三转示范飞行距离不等于该有效距离。

参数：{"effectiveMetres":10}；参数来源：scoped_canon_sample。

未来执行：规则考虑距离，命中率另判。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c24 第39行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第24章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-18 · 月刃真元消耗样本 [A]

该课一转学员每记一成；百分比口径需显式说明为原文场景参数，不泛化高阶。

适用：第22节一转学员口径。

例外/边界：百分比需声明分母，不套到所有境界；一成/四分按空窍容量计量是本版解释口径，字段不得冒充原文明确的统一计算公式。

参数：{"fractionOfApertureCapacity":"0.10"}；参数来源：B: fractional denominator interpreted as aperture capacity; calibrate separately。

未来执行：不足资源时不可凭叙事发射。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c22 第78行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第22章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-19 · 学堂学习 [A]

学堂示范、实践及单独辅导；不意味着所有角色自动掌握。

适用：有入学/授课/观察资格。

例外/边界：示范不等于人人立刻熟练。

参数：null；参数来源：none。

未来执行：产生有来源的知识/练习事件。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c22 第53行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第22章.txt)、[gu-zhen-ren-main/v1/c22 第54行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第22章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-20 · 古月山寨灵泉 [A]

地下溶洞灵泉产大量元石，是山寨根基。

适用：青茅山所述时期。

例外/边界：资源归属不是玩家天然可支配。

参数：null；参数来源：none。

未来执行：地域资源点与势力归属。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c4 第10行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第4章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-21 · 三家竞争场景 [A]

青茅山早期场景涉及古月、白家、熊家三家；不从相邻叙述推精确坐标。

适用：早期青茅山模板。

例外/边界：历史可改变，不给原著NPC剧情保护。

参数：null；参数来源：none。

未来执行：场景势力模板。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c1 第52行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第1章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-22 · 赤城伪装样本 [A]

公开乙等是假象，真实丙等；有赤练作假和掩护，观察者未必知道。

适用：原著该人物/时点。

例外/边界：不会自动成为所有NPC认知。

参数：null；参数来源：none。

未来执行：分开真相、公开值与信念。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c4 第68行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第4章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-23 · 前世记忆有边界 [A]

不全记得；有模糊遗忘，记得的也受地点、开启时间、修为制约。

适用：具有重生记忆的人物。

例外/边界：自定义前世按已确认经历登记。

参数：null；参数来源：none。

未来执行：不能把全书检索直接注入前世。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c2 第25行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第2章.txt)、[gu-zhen-ren-main/v1/c2 第27行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第2章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-24 · 古月继承族规场景 [A]

该族规称十六岁的长子有继承家产资格；过继及十五岁独立牵涉资格变化，不是全世界通用法律。

适用：原著第9节古月家族/该时期。

例外/边界：不自动给任意角色遗产、年龄或支脉身份。

参数：{"ageYears":16}；参数来源：scoped_canon_sample。

未来执行：条件触发的财产/交涉情境。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c9 第31行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第9章.txt)、[gu-zhen-ren-main/v1/c9 第34行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第9章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-25 · 喂养资产结算 [B]

由食料消耗要求推导：喂养需消耗实际食料，库存不足不得凭空满足。

适用：已确认喂养方案。

例外/边界：具体过期/饥饿机制待证据。

参数：null；参数来源：none。

未来执行：形成受校验资产effect。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c23 第36行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第23章.txt)、[gu-zhen-ren-main/v1/c39 第57行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第39章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-26 · 随机/自定义初始角色 [U]

主角可随机或自定义；名称、种族、资质、前世、公开伪装须由玩家确认，不能擅自套古月横天。

适用：建档确认。

例外/边界：特殊开局须规则包支持或明确自定义。

参数：{"fixedDefaultProtagonist":false}；参数来源：U。

未来执行：只建立确认的身份/资产/知识。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：用户已确认需求/明确原创量化；无原著A归因。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-27 · 报价与买卖授权 [C]

询价不等于购买；报价是交易方认知/意图，确认前不扣款。

适用：有交互对象、地点、物品及报价。

例外/边界：欺骗/议价可柔性提案，硬校验库存和额度。

参数：{"defaultPrice":null}；参数来源：C。

未来执行：双方资产守恒、幂等提交。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c8 第34行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第8章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-28 · 探索耗时初始参数 [C]

探索按路线/风险推进；先用可替换的十分钟小段，遇已感知危险或关键选择暂停。

适用：玩家授权探索范围。

例外/边界：不是原著固定耗时；交通/环境可覆盖。

参数：{"suggestedSegmentGameSeconds":600}；参数来源：C。

未来执行：调度推进，不按现实墙钟推进。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：用户已确认需求/明确原创量化；无原著A归因。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-29 · 交涉耗时初始参数 [C]

交涉可先按一分钟小段计时，具体复杂度修正；不会替玩家做承诺。

适用：玩家发起角色交涉。

例外/边界：该数值为模拟量化，不是原著公式。

参数：{"suggestedSegmentGameSeconds":60}；参数来源：C。

未来执行：NPC独立利益提案，关键抉择中止。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：用户已确认需求/明确原创量化；无原著A归因。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-30 · 鉴定和知识权限 [C]

未知物品只显示可感知字段；学习/师承/调查/交易所得情报保留来源、时效与可信度。

适用：后端可信授权和观察者范围。

例外/边界：全书/上帝视角不转为角色认知。

参数：null；参数来源：none。

未来执行：受控字段投影，不将raw整块发给主角。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c22 第53行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第22章.txt)、[gu-zhen-ren-main/v1/c22 第54行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第22章.txt)、[gu-zhen-ren-main/v1/c4 第68行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第4章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-31 · 炼化统一概率仍未知 [unknown]

本轮核验不能给出适用于所有蛊的精确成功率；先按明确条件与提案裁决，不发明原著百分比。

适用：本轮证据覆盖范围。

例外/边界：不声称全书绝无相关例外或数值。

参数：null；参数来源：none。

未来执行：不得标A概率或假装已经实现。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c11 第63行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第11章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-32 · 地图精确坐标仍未知 [unknown]

这些青茅山场景证据未提供可用的完整精确坐标和统一旅行速度。

适用：本轮局部地图资料。

例外/边界：可用明确标原创/近似的位置与距离。

参数：null；参数来源：none。

未来执行：地图标近似，路线计量另设。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：[gu-zhen-ren-main/v1/c4 第10行](../data/raw/gu-zhen-ren-main/第1卷：魔性不改/第4章.txt)。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-33 · 开放动作柔性裁决 [C]

规则卡提供条件和约束，不构成永久固定动作列表；新颖行为可由AI提案映射到通用effect，再验授权、资源、因果和一致性。

适用：未来游戏引擎阶段；提案不直接写DB。

例外/边界：缺关键机制时澄清，不让未知绕过硬不变量。

参数：null；参数来源：none。

未来执行：硬约束＋柔性结果。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：用户已确认需求/明确原创量化；无原著A归因。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。

## QM-34 · 游戏外查询不推进 [C]

系统/原著/管理读取不推进角色时间，也不自动授予新知识。

适用：明确输入模式及principal。

例外/边界：管理写入需另确认及审计。

参数：{"gameSeconds":0}；参数来源：C。

未来执行：隔离研究用途与角色行动。

权限：system_canon_reference_only / actor_requires_acquisition。尚未接入游戏。

来源：用户已确认需求/明确原创量化；无原著A归因。

审核：Codex逐段核验/边界审核；独立人工未做；自动来源校验通过后才交付。
