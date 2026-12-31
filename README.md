# 王柳的短视频制作 Skill 库

带货视频与民族风视频的制作流程 skill 集合，供小柳、Codex 等支持 Agent Skills 的工具共用。

## 结构

```
skills/
├── short-drama/                  # 总控路由：判断阶段、派活、包装
├── short-drama-breakdown/        # 拆解：对标视频逐镜拆解学习
├── short-drama-assets/           # 资产设定：人物/服装/场景/声音设定与连续性锁
├── short-drama-image-prompts/    # 生图提示词：定妆/三视图/首尾帧静帧
├── short-drama-storyboard/       # 分镜与首尾帧提示词：景别/机位/运镜
├── short-drama-video-prompts/    # 视频与配乐提示词
├── short-drama-edit/             # 剪辑与成片：拼接/字幕/混音/验收
├── novel-script/                 # 编剧：剧本生成
├── creator_video_analysis/       # 博主分析：逐条作品报告与复刻创新
└── multi_ai_video_production/    # 多 AI 协作生产：分工/关卡/项目清单
```

## 用法

做一条短片先过总控 `short-drama` 路由判断阶段，再按阶段调用对应 skill。
生成前四样齐：定妆、三视图、首尾帧、提示词，缺一样先停下说明，不直接生成。

## 来源与版本

- `short-drama`、`short-drama-assets`、`short-drama-image-prompts`：来自 zenstory-ai/drama-skills，提交 11e51cd（v0.14.4），2026-12-31 安装，脚本已检查未运行。
- `short-drama-storyboard`、`short-drama-breakdown`、`short-drama-video-prompts`、`short-drama-edit`：来自同一仓库，提交 9d591ad，2026-12-30 安装，脚本已检查未运行。
- `novel-script` v2.0.0：来自 eternityspring/shuohao-skills，提交 a87b18e。
- `creator_video_analysis`、`multi_ai_video_production`：小柳为王柳自建。

每周一检查 drama-skills 上游更新，核对脚本后再同步到本地与本仓库。

注：`novel-script/assets/report.webp` 为二进制图片，未纳入本次文本快照推送。
