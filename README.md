# 小志（wechatbot-xiaozhi）

小志是一个跑在微信里的个人助手机器人：通过腾讯 iLink 协议接入微信，背后接智谱 GLM 大模型，再加一层自研工具，让它不只是聊天，还能干活。

## 功能

- **查天气**：消息带「天气」自动查实时天气（wttr.in），支持常见城市，没说城市默认北京
- **联网查资料**：问新闻/最新信息先搜索再回答，附来源
- **链接总结**：发链接自动抓正文总结要点
- **文档解读**：发 PDF / Word / Excel / txt，提取文本后总结、答疑
- **长期记忆**：说「记住…」存入要点，后续聊天自动带上
- **定时提醒**：「每天 8 点提醒我…」「明天 9 点提醒我…」到点主动推送
- **待办清单**：加待办 / 待办列表 / 完成待办
- **晨报**：每天 08:00 自动推送上海天气 + 今日待办 + 热点简报前 5 条
- **看图**：发图片用多模态模型理解
- **语音接收**：语音消息自动转文字后回复（微信渠道限制，不能回语音条）

边界：不能付款下单、不能操作手机、不能看其他聊天记录。

## 架构

- 底层：开源项目 [wechat-ilink-muse-bridge](https://github.com/gfydfhcf/wechat-ilink-muse-bridge)（MIT），提供 iLink 长轮询、扫码登录、主动推送
- 模型：`daemon.py --llm` 模式接 OpenAI 兼容接口（智谱 GLM）
- 工具层（本仓自研）：`weather_ctx.py` / `search_ctx.py` / `assistant_ctx.py` / `remind_tick.py`，在消息发给模型前按意图注入实时数据，定时任务由 cron 每分钟扫描
- 保活：`ensure.sh` + cron 每分钟巡检，进程崩溃约 1 分钟自动拉起

## 部署步骤

1. 克隆上游 wechat-ilink-muse-bridge 到服务器（如 `/opt/guest-bot`），锁定审计过的版本
2. 把本仓的工具层文件（`weather_ctx.py`、`search_ctx.py`、`assistant_ctx.py`、`remind_tick.py`、`run.sh`、`ensure.sh`）放入同一目录，按 `requirements.txt` 装依赖到 venv
3. 复制 `.env.example` 为 `.env` 并填入自己的模型 API key（不要把 key 发到聊天或提交到仓库）
4. 生成登录二维码，用要绑定的微信扫码，1–2 分钟内完成 login 并发一条消息绑定 owner
   - 注意：一个微信号只能绑一个 iLink 机器人，扫第二个会解绑第一个
5. crontab 加保活与提醒扫描：
   - `* * * * * /opt/guest-bot/ensure.sh`
   - `* * * * * cd /opt/guest-bot && .venv/bin/python remind_tick.py >> remind.log 2>&1`
6. 沙盒/容器重启后 cron 可能不自启，`ensure.sh` 里带了拉起 cron 的兜底

## .env 说明

见 `.env.example`：`LLM_API_KEY`（模型 key）、`LLM_BASE_URL`、`LLM_MODEL`、`ILINK_DATA_DIR`（登录态与数据目录）。

## 安全说明

- `data/session.json` 是登录凭证，等同密码，绝不入库、不外泄；`.gitignore` 已排除 `.env`、`data/`、日志与 venv
- 白名单外消息不回复；新增白名单只由管理员确认
- 自动更新默认禁用，更新先审 diff 再手动装
