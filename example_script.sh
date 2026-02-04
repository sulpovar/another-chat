#!/bin/bash
# Example script showing non-interactive usage of the chat application

# Example 1: Simple one-shot query
echo "=== Example 1: Simple query ==="
python chat.py --message "What is 2 + 2?" --one-shot --no-banner

echo ""
echo "=== Example 2: Load from file ==="
# Create a query file
echo "What are the best practices for Python error handling?" > query.txt
python chat.py --message-file query.txt --one-shot --no-banner

echo ""
echo "=== Example 3: Save to output file ==="
python chat.py -m "List 5 Python tips" --one-shot --no-banner > tips.txt
echo "Output saved to tips.txt"
cat tips.txt

echo ""
echo "=== Example 4: Use with tools ==="
python chat.py -m "What time is it in New York?" --one-shot --no-banner

echo ""
echo "=== Example 5: With system prompt ==="
python chat.py -m "Hello" --system "You are a pirate assistant" --one-shot --no-banner

# Cleanup
rm -f query.txt tips.txt
