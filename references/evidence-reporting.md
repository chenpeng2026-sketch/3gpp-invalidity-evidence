# 证据、完成门禁与报告

执行Step 1前初始化 Evidence Completion Table；每一步后更新。状态只能是 `complete`、`incomplete` 或有具体理由的 `not applicable`。

## Evidence Completion Table

1. User claim selection precedence applied
2. Patent identity and bibliography retrieved
3. Claims retrieved and target claim fixed
4. Description retrieved
5. Earliest priority date verified
6. Publication/grant claim comparison completed or unavailable with reason
7. User core-feature precedence applied
8. Claim limitations decomposed
9. Candidate core feature and search paraphrase recorded
10. Latest relevant standard section full-text verified
11. Earliest containing standard version full-text verified
12. Immediately preceding version full-text verified
13. Version-specific CR lookup and candidate reconciliation completed, with supplemental evidence documented when needed
14. Candidate CRs and CR-pack members full-text verified
15. Anchor CR, meeting, work group and dates verified
16. Required meeting list and exact dates established for each required work group, independently of semantic hits
17. Post-priority primary search and independent recall audit completed or not applicable for each required work group
18. Pre-priority meeting-by-meeting primary and recall searches completed for each required work group
19. Exact query, meeting pre-filter or date fallback, filters, rows, totals and ordered results logged for every search
20. Meeting fields verified and target-meeting Top 5 refilled where necessary
21. Two-search Top 5 union full-text reviewed and claim gaps assessed; zero supplemental topics if no gaps, otherwise one or two covering all identified gaps for the entire patent analysis; each supplemental topic filtered against the first two searches’ successful full-text acquisitions and deduplicated within topic, with its first 10 remaining items in original response order reviewed
22. User-supplied and chain-derived known candidates exact-fetched and rank-audited
23. Search-result discrepancies resolved or workflow marked incomplete
24. Stop condition satisfied separately for each required work group
25. Pre-priority seed selected
26. Post-priority seed selected or not applicable
27. Citation/revision/related-document branches resolved
28. Final candidates mapped to the complete target claim, with every missing limitation or relationship reported against its precursor, TDoc and remaining technical step
29. Pre-priority evidence separated from post-priority standardization evidence
30. Claim-feature-to-work-group coverage decisions evidenced; no unresolved scope decisions
31. Required meetings reconciled against execution records; no unexplained gaps
32. Cross-work-group triggers processed; required expansions completed rather than only known-document lookups

第21项分别记录应核验篇数、取件已登记篇数、正文已核验篇数。两路 Top 5 并集和适用专题 Top 10 各自逐篇对账；任一应核验文献经原件补取仍缺可判读正文，或尚未实际阅读和定位正文，第21项为 `incomplete`，整体保持 `Status: workflow incomplete`。

第30—32项为范围覆盖硬门禁。报告须附特征—工作组覆盖表与工作组—会议执行表，并链接支持各项完成状态的记录。任何必查组未完成、应查会议漏查或动态扩组未执行时，整体保持`workflow incomplete`；主工作组完成、引用分支终止或补入单篇文件均不能替代这些门禁。用户明确限定的范围须单独注明。

## 证据状态

- `full-text verified`：已取得并阅读正文，可用于实质判断。
- `metadata/semantic screening only`：只可用于筛选。
- `not available / full text could not be fetched`：记录原因，不支持肯定或否定判断。

## 技术相关性标签

- `direct match`：正文直接披露所检索的核心组合。
- `partial disclosure`：披露部分核心要素但至少缺少一项。
- `precursor technology`：属于核心特征形成前的前置机制，可作为创造性或演进线索。
- `unrelated after full-text review`：全文核验后实质无关。
- `unresolved`：全文或关键关系缺失。

不得因语义分数高而标记 `direct match`。不得把前置技术简单归为无关。

## 候选强度

排序时同时考虑：

1. 完整权利要求必要特征覆盖；
2. 候选核心技术特征的直接披露程度；
3. 相同主体、方向、消息/参数、时序和后续用途；
4. 公开时间及优先权日前后属性；
5. 全文、公开日期和来源证据完整性。

新颖性候选应检查单篇文件是否披露全部必要特征。创造性线索可记录组合，但必须说明各文件分工、区别特征及组合理由，不能只因语义相似而组合。

## 缺失特征与前置技术（必填）

对每个目标权利要求，先注明用于单篇比对的优先权日前候选及其编号，再按权利要求原文逐项核对。候选仅部分披露或尚缺的每项必要特征各列一行。若组成要素分别已知，而同一消息、主体、时序或用途等关系尚缺，将该关系单列一行。若另一篇文献可能补足该行，在创造性评价中说明组合依据，并保留该单篇的缺口。

| 缺失特征或关系（权项编号及原文） | 对应前置技术已实现什么 | 前置提案编号（TDoc）及正文位置 | 从前置技术到该特征还差哪一步 |
|---|---|---|---|
| 〈一项限定或其中尚缺的关系〉 | 〈已核实的机制、参数或操作〉 | 〈官方编号及页码、章节或原文短句〉 | 〈还需哪个主体在何种条件下完成什么操作或建立何种关系〉 |

- 同一缺口对应多份前置提案时，写清每个编号支持的技术内容。最后一栏须具体到实现步骤或技术关系，仅写“未完整披露”不足以完成该行。
- 在已核验范围内未找到对应前置技术时，保留该行，前置技术栏写“本轮未检得”，编号栏写“无已核实提案”，最后一栏写明仍需证明的具体操作或关系。已知编号但正文不可得时，列编号并标记“待核验”，说明待查内容。仅有优先权日后材料时另列为演进线索。
- 完成逐项比对且无缺失时，注明“该候选单篇已覆盖全部必要特征及其关系”，并指向逐项全文依据。若因会议漏查、正文不可得等尚无法判断，写明待核验项及原因。
- 完成检查表第 28 项须核对本表与权利要求映射。遗漏一项缺口、缺少对应编号或其缺失说明、未写具体技术差距，均标记该项为 `incomplete`。已如实记录“本轮未检得”仅说明该行已报告，检索覆盖和全文核验门禁仍各自判断。

## 报告结构（完整报告和阶段性报告通用）

1. **结论摘要。** 写明目标权利要求、适用文本和判断基准日。分别用一句话回答现有材料能否支持缺乏新颖性、能否支持缺乏创造性，并指出左右各判断的具体限定。检索尚未闭合时使用“在已核验材料范围内”的阶段性判断。关键文献均缺少正文时，明确哪一判断暂无法作出及原因。
2. **新颖性。** 以一份基准日前对比文件中的同一技术方案为单位，比对完整权利要求及必要特征间的关系。引用段落、图或提案位置，说明直接且无歧义披露了什么、哪项仅属推断、哪项尚缺。主张隐含公开时说明其必然性。若有多份候选，各自单独判断。结论落到整项权利要求。
3. **创造性。** 说明选择哪份基准日前文件作为起点及理由。由区别特征在本专利中产生的技术效果，客观表述实际解决的技术问题，避免在问题中预置解法。对最有根据的组合逐一说明补充文件或有依据的公知常识提供了什么、在原场景中起什么作用、技术人员为何有动机这样改进，以及结合后是否获得完整方案。讨论最有力的反驳及其对结论的影响。缺乏组合启示时准确指出缺哪一环；关键权项解释影响判断时分别评价。
4. **证据与局限。** 汇总支撑上述判断的文献、公开时间依据、正文位置及证明力。将基准日后标准与提案另列为演进线索。说明最可能改变哪项判断的具体证据缺口；详细逐项比对、缺失特征与前置技术表可附后。正文中仍应就近引用决定结论的证据。
5. **检索审计附录。** 记录工作流状态、已完成步骤、Evidence Completion Table、特征—工作组覆盖表、会议执行表和逐组停止理由。附标准版本差异、版本CR查询及CR pack与锚点会议、日前逐会议和日后双路检索日志、Top 5并集全文核验、各缺口对应的组合专题及检索式、核验后仍缺的证据、各补充专题的原始顺序、前两轮成功取件排除记录、各专题Top 10及全文判读记录、双种子引用/修订链、待查分支和下一动作。保留既有审计明细，可链接附件。

硬门禁均满足时在附录标记 `Status: workflow complete`。任一硬门禁未完成时在附录标记 `Status: workflow incomplete`，列明缺项及其对判断的影响。两种状态均按上述次序交付。否定性发现须限定在实际核验的材料和范围内；未找到足够的无效依据，不足以肯定权利要求具备新颖性或创造性。
