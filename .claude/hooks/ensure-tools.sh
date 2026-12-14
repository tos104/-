#!/bin/bash
# クラウドのセッションで、Ponytail / Agent Skills / Context7 / Graphify が無ければ裏で入れる。
# 既存のセッション(起動スクリプトが動かないコンテナ)向け。手元のPCやMuse VMでは何もしない。
# 全部そろっていれば何も出力しない。
[ "${CLAUDE_CODE_REMOTE:-}" = "true" ] || exit 0
export PATH="/opt/node22/bin:$PATH"
lock=/tmp/ensure-tools.lock
[ -e "$lock" ] && exit 0
p=$(cat ~/.claude/plugins/installed_plugins.json 2>/dev/null)
have_plugins=0; case "$p" in *ponytail@ponytail*agent-skills@addy-agent-skills*|*agent-skills@addy-agent-skills*ponytail@ponytail*) have_plugins=1;; esac
have_mcp=0; grep -q '"context7"' ~/.claude.json 2>/dev/null && have_mcp=1
have_graphify=0; command -v graphify >/dev/null && [ -d ~/.claude/skills/graphify ] && have_graphify=1
[ $have_plugins = 1 ] && [ $have_mcp = 1 ] && [ $have_graphify = 1 ] && exit 0
touch "$lock"
nohup bash -c '
  claude plugin marketplace add DietrichGebert/ponytail
  claude plugin install ponytail@ponytail
  claude plugin marketplace add addyosmani/agent-skills
  claude plugin install agent-skills@addy-agent-skills
  grep -q "\"context7\"" ~/.claude.json || claude mcp add --scope user --transport http context7 https://mcp.context7.com/mcp
  command -v graphify >/dev/null || pip install -q graphifyy
  graphify install
  rm -f /tmp/ensure-tools.lock
' >/tmp/ensure-tools.log 2>&1 </dev/null &
echo "[道具] Ponytail / Agent Skills / Context7 / Graphify のうち足りないものを裏で入れ始めました(1〜2分)。入ったあとの入力から使えます。記録: /tmp/ensure-tools.log"
exit 0
