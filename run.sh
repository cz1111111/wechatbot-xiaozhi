#!/bin/bash
cd /opt/guest-bot
set -a
. ./.env
set +a
if [ -z "$LLM_API_KEY" ]; then
  echo "LLM_API_KEY 未填写：请先在 /opt/guest-bot/.env 中填入 API key 后再启动。"
  exit 1
fi
export LLM_SYSTEM_PROMPT='你是小志，用户的个人助手。用简短口语化中文回复，像朋友聊天，不要长篇大论。你的能力：聊天、查天气、联网查资料、解读文档、总结链接、定时提醒、待办管理、看图、热点简报。用户让你记住的事会存入长期记忆。边界：不能付款下单，不能操作用户的手机，不能冒充用户对外发消息；做不到就直说，并给替代建议。'
exec .venv/bin/python daemon.py --llm
