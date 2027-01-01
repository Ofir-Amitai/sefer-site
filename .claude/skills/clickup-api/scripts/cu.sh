#!/usr/bin/env bash
# Compact ClickUp API client: prints only the fields an agent needs.
# Token: $CLICKUP_API_TOKEN, else macOS Keychain item "clickup-api-token", else Software Factory's "factory-clickup-token".
set -euo pipefail

API="https://api.clickup.com/api/v2"

usage() {
  cat <<'EOF'
Usage: cu.sh <command> [args]
  task <id>                                   task details, subtasks, custom fields
  tasks <list_id> [--status S]... [--tag T]... [--closed]   one line per task
  create <list_id> <name> [--status S] [--parent ID] [--tag T]... [--field ID=VALUE]... [--desc-file F]
  update <id> [--status S] [--name N] [--desc-file F]
  comment <id> (<text> | --file F)
  comments <id>                               newest last
  tag <add|remove> <id> <tag>
  raw <GET|POST|PUT|DELETE> <path> [json-body] [--jq FILTER]
EOF
  exit 2
}

token() {
  if [[ -n "${CLICKUP_API_TOKEN:-}" ]]; then printf '%s' "$CLICKUP_API_TOKEN"; return; fi
  local item
  if command -v security >/dev/null 2>&1; then
    for item in clickup-api-token factory-clickup-token; do
      security find-generic-password -s "$item" -w 2>/dev/null && return
    done
  fi
  echo "cu.sh: no token. Set CLICKUP_API_TOKEN, or on macOS run:" >&2
  echo "  security add-generic-password -U -a \"\$USER\" -s clickup-api-token -w" >&2
  exit 1
}

# call METHOD PATH [BODY] -> response JSON on stdout; API errors go to stderr with exit 1.
call() {
  local method=$1 path=$2 body=${3:-} out code tok
  tok=$(token)
  local args=(-sS -X "$method" -H "Authorization: $tok" -H "Content-Type: application/json" -w '\n%{http_code}')
  [[ -n "$body" ]] && args+=(--data-binary "$body")
  out=$(curl "${args[@]}" "$API$path")
  code=${out##*$'\n'}; out=${out%$'\n'*}
  if [[ "$code" -ge 400 ]]; then
    echo "cu.sh: HTTP $code on $method $path: $(jq -r '.err // .' <<<"$out" 2>/dev/null || echo "$out")" >&2
    exit 1
  fi
  printf '%s' "$out"
}

urlencode() { jq -rn --arg v "$1" '$v|@uri'; }

TASK_LINE='"\(.id)\t\(.status.status)\t\(.name)\t\([.assignees[].username] | join(","))\t\(.url)"'

cmd=${1:-}; [[ -z "$cmd" ]] && usage; shift

case "$cmd" in
  task)
    [[ $# -eq 1 ]] || usage
    call GET "/task/$1?include_subtasks=true&include_markdown_description=true" | jq -r '
      "\(.name)\nid: \(.id)  status: \(.status.status)  list: \(.list.name) (\(.list.id))",
      "url: \(.url)",
      (if .parent then "parent: \(.parent)" else empty end),
      "assignees: \([.assignees[].username] | join(", "))",
      (if (.tags | length) > 0 then "tags: \([.tags[].name] | join(", "))" else empty end),
      (if .due_date then "due: \((.due_date | tonumber / 1000) | strftime("%Y-%m-%d"))" else empty end),
      ([.custom_fields[]? | select(.value != null and .value != "") |
        "  \(.name): \(if .type == "drop_down" then (.value as $v | (.type_config.options[] | select(.orderindex == $v) | .name) // $v)
                     else (.value | if type == "array" or type == "object" then tojson else tostring end) end)"]
        | if length > 0 then "fields:\n" + join("\n") else empty end),
      ([.subtasks[]? | "  \(.id)\t\(.status.status)\t\(.name)"] | if length > 0 then "subtasks:\n" + join("\n") else empty end),
      "---",
      (.markdown_description // .text_content // "")'
    ;;

  tasks)
    [[ $# -ge 1 ]] || usage
    list=$1; shift; q="subtasks=true"
    while [[ $# -gt 0 ]]; do
      case $1 in
        --status) q+="&statuses%5B%5D=$(urlencode "$2")"; shift 2 ;;
        --tag) q+="&tags%5B%5D=$(urlencode "$2")"; shift 2 ;;
        --closed) q+="&include_closed=true"; shift ;;
        *) usage ;;
      esac
    done
    page=0
    while :; do
      resp=$(call GET "/list/$list/task?$q&page=$page")
      jq -r ".tasks[] | $TASK_LINE" <<<"$resp"
      [[ $(jq -r '.last_page // true' <<<"$resp") == true ]] && break
      page=$((page + 1))
    done
    ;;

  create)
    [[ $# -ge 2 ]] || usage
    list=$1 name=$2; shift 2
    body=$(jq -n --arg n "$name" '{name: $n}')
    while [[ $# -gt 0 ]]; do
      case $1 in
        --status) body=$(jq --arg v "$2" '.status = $v' <<<"$body"); shift 2 ;;
        --parent) body=$(jq --arg v "$2" '.parent = $v' <<<"$body"); shift 2 ;;
        --tag) body=$(jq --arg v "$2" '.tags += [$v]' <<<"$body"); shift 2 ;;
        --field) body=$(jq --arg k "${2%%=*}" --arg v "${2#*=}" '.custom_fields += [{id: $k, value: $v}]' <<<"$body"); shift 2 ;;
        --desc-file) body=$(jq --rawfile v "$2" '.markdown_content = $v' <<<"$body"); shift 2 ;;
        *) usage ;;
      esac
    done
    call POST "/list/$list/task" "$body" | jq -r '"\(.id)\t\(.url)"'
    ;;

  update)
    [[ $# -ge 2 ]] || usage
    id=$1; shift; body='{}'
    while [[ $# -gt 0 ]]; do
      case $1 in
        --status) body=$(jq --arg v "$2" '.status = $v' <<<"$body"); shift 2 ;;
        --name) body=$(jq --arg v "$2" '.name = $v' <<<"$body"); shift 2 ;;
        --desc-file) body=$(jq --rawfile v "$2" '.markdown_content = $v' <<<"$body"); shift 2 ;;
        *) usage ;;
      esac
    done
    call PUT "/task/$id" "$body" | jq -r "$TASK_LINE"
    ;;

  comment)
    [[ $# -ge 2 ]] || usage
    id=$1
    if [[ $2 == --file ]]; then body=$(jq -n --rawfile t "$3" '{comment_text: $t}')
    else body=$(jq -n --arg t "$2" '{comment_text: $t}'); fi
    call POST "/task/$id/comment" "$body" | jq -r '"comment \(.id) added"'
    ;;

  comments)
    [[ $# -eq 1 ]] || usage
    call GET "/task/$1/comment" | jq -r '.comments | reverse[] |
      "[\((.date | tonumber / 1000) | strftime("%Y-%m-%d %H:%M")) \(.user.username)] \(.comment_text)"'
    ;;

  tag)
    [[ $# -eq 3 ]] || usage
    case $1 in add) m=POST ;; remove) m=DELETE ;; *) usage ;; esac
    call "$m" "/task/$2/tag/$(urlencode "$3")" >/dev/null
    echo "tag $1: $3 on $2"
    ;;

  raw)
    [[ $# -ge 2 ]] || usage
    m=$1 p=$2 b="" f="."; shift 2
    while [[ $# -gt 0 ]]; do
      case $1 in --jq) f=$2; shift 2 ;; *) b=$1; shift ;; esac
    done
    call "$m" "$p" "$b" | jq "$f"
    ;;

  *) usage ;;
esac
