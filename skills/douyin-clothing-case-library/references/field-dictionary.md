# 字段字典 v0.1

未知一律 `null`；明确显示为零才记 `0`。显示原值保留原文（如 "1.2万"）并加 `approx: true`。ID 一律字符串。没有可靠作品 ID 的线索只进 `leads.jsonl`（临时线索号 `lead_id`），禁止混入正式作品表 `works.jsonl`。

## leads（线索/待核队列）
`lead_id, url, video_id|null, title, author_public, published_at|null, published_precision(day|minute|unknown), discovered_at, route(A|B|C|diagnostic|import), query, rank|null, gender(male|female|unisex|unknown), category, reason, status(lead|pending_verify|excluded|promoted), exclude_reason|null, source_note`

## works（正式作品）
`video_id, url, author_public, published_at, published_precision, first_discovered_at, sources[], gender, category, target_product|null, audience_hypothesis, watch_scope(full|partial|none), audio(clear|unknown), product_link_evidence(confirmed|unconfirmed|none), product_link_note, traffic(paid|organic|live_funnel|unknown), status(priority|creative_ref|pending|excluded|history), status_reason, near_duplicate_of|null`

## snapshots（证据快照，每次观测一条，追加不覆盖）
`video_id, target_product|null, observed_at, source_locator, stats_window, traffic, metrics{字段:{raw, approx, caliber}}, comment_sample{raw_count, removed, n, k, ratio|null, categories{}, anomaly}, signals{payment:bool|null, behavior:bool|null, comment_intent:bool|null}, payment_evidence{source,video_id,target_product,attribution_window}|null, note`（payment=true 必须带 payment_evidence 且与作品对上才计可核成交）
重放沿用原观测时间；同 (video_id, observed_at, source_locator) 视为重复快照不新增。

## breakdowns（逐镜拆解）
`video_id, customer_question, segments[{t_start, t_end, shot, action, camera, edit, sound_caption, info_gained, fact, hypothesis, make_method(ai|real_material|not_recommended)}], checks{identity_removed, visual_proof, transferable, failure_condition}, template_id|null`

## templates（可复用拍法）
`template_id, name, formula, concern, opening, proof_action, reveal, applies, not_applies, evidence_video_ids[], distinct_authors, counterexamples[], materials, variables, hypothesis_only(bool), experiments[{experiment_id, proposal, ab_factor, primary_metric, fail_criterion, results|null}]`

## runs（运行日志）
`run_id, version, started_at, routes[], queries[], funnel{}, duration_sec|null, failures[], retries, next_due|null`
