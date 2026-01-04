#!/bin/bash
# Helper script for Claude Code to quickly create decisions

ACTION="$1"
REASONING="$2"

if [ -z "$ACTION" ]; then
    echo "Usage: ./make_decision.sh <action> <reasoning>"
    echo "Example: ./make_decision.sh 'e' 'Open door to search for supplies'"
    exit 1
fi

if [ -z "$REASONING" ]; then
    REASONING="Strategic decision"
fi

cat > /tmp/cdda_decision.json <<EOF
{
  "action": "$ACTION",
  "reasoning": "$REASONING"
}
EOF

echo "✅ Decision created: action='$ACTION', reasoning='$REASONING'"
cat /tmp/cdda_decision.json
