# MCP工具契约

## 凭证与端点

只从环境变量读取：

- `ZHIHUIYA_MCP_API_KEY`：推荐的专用凭证变量。
- `Patsnap_API_KEY`：兼容变量；仅在前者未设置时读取。
- `ZHIHUIYA_TELECOM_MCP_ENDPOINT`：可选覆盖通信标准端点。
- `ZHIHUIYA_PATENT_MCP_ENDPOINT`：可选覆盖专利端点。

默认端点不包含凭证：

- Telecom：`https://connect.zhihuiya.com/b4ba15/fundamental-mcp`
- Patent：`https://connect.zhihuiya.com/1458a4/mcp`

不得保存或输出API key。若用户粘贴了key，提醒轮换，但执行时仍只读环境变量。

## 首次调用

在Step 1前运行：

```text
python scripts/run_skill_tool.py check
python scripts/run_skill_tool.py list-all
```

以实时 `tools/list` 返回的准确名称和 `inputSchema` 为准。`check`失败时停止，不猜测参数，也不使用网页替代。

## 必需能力

### Patent MCP

- `search_patents`：规范化或搜索专利。
- `bibliography`：著录、日期和优先权信息。
- `claims`：权利要求。
- `description`：说明书。
- `family`：需要比较公开/授权或同族时使用。
- `claim_translated`、`description_translated`：仅作辅助翻译，保留原文。

其他法律状态或引用工具只在用户任务需要时调用，不是六步主流程的替代。

### Telecom MCP

- `search_standards`：标准检索。按3GPP标准号和准确版本查询时，可返回该版本的CR信息。标准正文另用条款工具获取。
- `fetch_standard_section`：获取条款正文。
- `search_tdocs`：语义或元数据检索。语义模式用顶层 `meeting_no` 前置过滤，并可通过 `filters` 传入上传日期、工作组等受支持的条件。
- `fetch_tdocs`：按官方TDoc编号获取全文、CR字段、会议和修订关系。

### TDoc 原件补取与判读

1. 用官方 TDoc 文号调用 `fetch_tdocs`，核对返回文号及调用结果。若 `fulltext` 缺失、仅有摘要、截断或缺少判读所需图表，必须通过该条 MCP 记录的 `download_url` 取得原件；同文号、同修订的可用原件已保存时可直接复用。签名链接过期时按原文号重新调用，使用新链接重试。签名链接仅用于取件。
2. 下载结果是 ZIP 时，解压到该文号的工作目录。根据文件名及正文首页核对文号、标题和适用修订；包内有多份提案或附件时，选出目标提案及判读所需附件。直接返回文档时打开文档本身。
3. 打开并阅读解压所得的 DOC、DOCX 或 PDF 正文，记录包内文件名、正文位置、关键短句以及相应特征的披露情况。PDF 按下节逐页核验。取得链接、下载 ZIP 或列出包内文件，仅代表取件进度。
4. 无可用链接且无可复用原件、下载或解压失败、包内文号不符、关键内容不可读时，登记具体原因、原始排名及下一补取动作，标为 `unresolved`。保留原件位置；报告和日志不保存签名链接。

### PDF 全文核验

凡取得 PDF（包括已有文本层、MCP 同时返回正文、用户提供或从原件包中取得的 PDF），先将各页渲染为图像，交给视觉模型逐页 OCR。长文档可以分批，记录实际识别的页码。结合标题、缩进、图表、脚注和修订标记判读技术关系，特别核对否定词、字段名及 FFS 等状态词。对影响结论的模糊内容放大原页复核。记录文号、页码、关键原文短句、对应限定和证据缺口，再作判断。若关键页仍无法辨认，标记相应要素为 `unresolved`。

## CR版本查询

对准确版本查询，读取相应标准结果条目的 `cr_list`、`cr_status` 与 `cr_message`。`matched` 表示关联到CR，仍需核对CR身份、修订、正文和会议。`not_found`、`error`、`missing_metadata` 或字段缺失表示需要补查，不能据此断言版本没有CR。优先使用 `cr_tdoc_number` 和 `cr_pack_tdoc_number` 获取文献。工作组和全会的已解析会议号分别见 `wg_meeting_no` 和 `tsg_meeting_no`，需结合解析状态、原始会议引用和会议资料核验。

## 会议前置过滤

语义模式的 `meeting_no` 是顶层数组，逐场调用时只传一个已核验的完整会议号。多会议号会合并候选后取一个全局Top K。会议号与 `filters` 内的工作组或日期条件取交集。元数据模式使用 `filters.meeting`。语义结果按文献去重，`rows` 和返回的 `total` 无法证明候选已全部取回。核对业务 `error_code`、`tdoc_meeting` 和上传日期。

## 调用形式

```text
python scripts/run_skill_tool.py call --server patent --tool claims --arguments '{"patent_number":"US..."}'
python scripts/run_skill_tool.py call --server telecom --tool search_standards --arguments '{"source":"3gpp","number":"TS 36.211","version":"8.2.0","rows":1}'
python scripts/run_skill_tool.py call --server telecom --tool search_tdocs --arguments '{"mode":"semantic","query":"LTE handover command and uplink reference-signal hopping","rows":5,"meeting_no":["3GPPRAN2#60"],"filters":{"upload_date_to":"2007-11-19"}}'
python scripts/run_skill_tool.py call --server telecom --tool search_tdocs --arguments '{"mode":"semantic","query":"...","rows":5,"filters":{"work_groups":"3GPP RAN2","upload_date_from":"YYYY-MM-DD","upload_date_to":"YYYY-MM-DD"}}'
python scripts/run_skill_tool.py call --server telecom --tool fetch_tdocs --arguments '{"tdoc_number":["R2-xxxxxx"]}'
```

每次调用前按实时schema构造JSON。`--arguments` 必须是命令行最后一个选项；脚本会兼容PowerShell把含空格JSON拆成多个片段的情况。

## 范围

本Skill的专利与3GPP实质检索只能通过上述MCP执行。MCP 调用使用本 Skill 的受控脚本。可使用本地工具下载 MCP 返回的原件、解压、打开或渲染文件；其他 CLI 不用于扩展证据检索。
