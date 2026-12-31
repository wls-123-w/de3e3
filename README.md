# 王柳的短视频制作 Skill 库

带货视频与民族风视频的制作流程 skill 集合，供小柳、Codex 等支持 Agent Skills 的工具共用。共 12 个，按制作链分类如下，目录保持平铺以便工具识别。

## 一、核心制作链（民族、带货共用）

| Skill | 管什么 |
|---|---|
| `skills/short-drama` | 总控路由：判断阶段、派活、包装；含王柳多 AI 协作关卡（references/wangliu-collaboration-gates.md） |
| `skills/short-drama-assets` | 资产设定：人物/服装/场景/声音设定与连续性锁 |
| `skills/short-drama-image-prompts` | 生图提示词：定妆/三视图/首尾帧静帧 |
| `skills/short-drama-storyboard` | 分镜与首尾帧提示词：景别/机位/运镜 |
| `skills/short-drama-video-prompts` | 视频与配乐提示词 |
| `skills/short-drama-edit` | 剪辑与成片：拼接/字幕/混音/验收 |
| `skills/short-drama-review` | 审查与质检：连戏核查/出片归因/返修清单 |

## 二、选题研究

| Skill | 管什么 |
|---|---|
| `skills/short-drama-breakdown` | 对标拆解：逐镜拆解学习；含博主整套作品分析模板（references/creator-account-analysis.md） |

## 三、剧情编剧

| Skill | 管什么 |
|---|---|
| `skills/novel-script` | 剧本生成，剧情带货与长剧用 |

## 四、带货专用

| Skill | 管什么 |
|---|---|
| `skills/grill-me` | 开工前拷问澄清：目的/受众/范围/验收/预算，问清再动手 |
| `skills/douyin-ai-commerce-skill` | 抖音带货：卖点分层/前三秒钩子/口播分镜/合规排雷；草稿脚本默认只算账，付费执行需显式确认 |
| `skills/douyin-clothing-case-library` | 抖音服装带货案例库：近期案例发现/证据核验/逐镜拆解/三信号分流/拍法检索；数据在本地业务目录，不进仓库 |


## 用法

做一条短片先过总控 `short-drama` 路由判断阶段，再按阶段调用对应 skill。
生成前四样齐：定妆、三视图、首尾帧、提示词，缺一样先停下说明，不直接生成。

## 来源与版本

- `short-drama`、`short-drama-assets`、`short-drama-image-prompts`：来自 zenstory-ai/drama-skills，提交 11e51cd（v0.14.4），2026-12-31 安装，脚本已检查未运行。
- `short-drama-storyboard`、`short-drama-breakdown`、`short-drama-video-prompts`、`short-drama-edit`：来自同一仓库，提交 9d591ad，2026-12-30 安装，脚本已检查未运行。
- `novel-script` v2.0.0：来自 eternityspring/shuohao-skills，提交 a87b18e。
- 博主分析模板与多 AI 协作关卡为小柳为王柳自建，2026-12-31 分别整合进拆解与总控，不再单独成 skill。

每周一检查 drama-skills 上游更新，核对脚本后再同步到本地与本仓库，本地整合文件更新时保留。

注：`novel-script/assets/report.webp` 为二进制图片，未纳入文本快照推送。
