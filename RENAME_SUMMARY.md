# Flag Rename Summary

## Changes Made

Renamed command-line flags to use more positive naming:

### Old Names → New Names

| Old Flag | New Flag | Description |
|----------|----------|-------------|
| `--no-load-history` | `--fresh-history` | Start with fresh chat history |
| `--no-load-state` | `--fresh-state` | Start with fresh workflow state |

## Rationale

**Positive naming is clearer and more intuitive:**
- ✅ `--fresh-history` clearly states what you get (fresh start)
- ❌ `--no-load-history` is a double negative (don't load)

## Updated Files

1. **chat.py**
   - Argument definitions (lines 1011-1020)
   - Function signature: `chat_loop(..., fresh_history, fresh_state, ...)`
   - Variable names throughout
   - Debug messages: "Starting with fresh history (--fresh-history)"

2. **test_fresh_flags.py** (renamed from test_no_load_flags.py)
   - All test cases updated
   - Title and descriptions updated

3. **FRESH_FLAGS.md** (renamed from NO_LOAD_FLAGS.md)
   - All documentation updated
   - Examples updated

## Usage Examples

### Before (Old Names)
```bash
python chat.py --no-load-history
python chat.py --workflow my.yaml --no-load-state
python chat.py --no-load-history --no-load-state
```

### After (New Names)
```bash
python chat.py --fresh-history
python chat.py --workflow my.yaml --fresh-state
python chat.py --fresh-history --fresh-state
```

## Backward Compatibility

⚠️ **Breaking Change**: Old flag names will not work. Users must update to new names.

If you have scripts using old flags, update them:
```bash
# Old scripts
python chat.py --no-load-history --message "test"

# Updated scripts
python chat.py --fresh-history --message "test"
```

## Testing

```bash
# Run updated tests
python test_fresh_flags.py

# Try new flags
python chat.py --fresh-history --message "test" --one-shot
python chat.py --workflow my.yaml --fresh-state --debug
```

## Documentation

- Read [FRESH_FLAGS.md](FRESH_FLAGS.md) for complete guide
- Run `python chat.py --help` to see updated flag descriptions

## Summary

✅ More intuitive naming
✅ Clearer intent
✅ All code and tests updated
✅ Documentation updated
⚠️ Breaking change - update your scripts!
