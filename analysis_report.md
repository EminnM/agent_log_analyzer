# AI Agent Behavior Analysis Report

This report summarizes quantitative and qualitative analyses of the AI agent trajectories loaded from `sample_logs.json`.

## 📊 Summary Metrics

- **Total Trajectories Analyzed**: 10
- **Success Rate**: 0.0% (0 successful, 10 failed)
- **Total Turns Processed**: 692
- **Turns Per Trajectory**: Min=19, Max=311, Avg=69.2

## 🛠️ Tool Usage Frequencies

| Tool/Command | Usage Count | Success Trajectories | Failure Trajectories |
| :--- | :---: | :---: | :---: |
| `ls` | 130 | 0 | 130 |
| `edit` | 63 | 0 | 63 |
| `open` | 37 | 0 | 37 |
| `pwd` | 23 | 0 | 23 |
| `lexicon` | 18 | 0 | 18 |
| `python` | 18 | 0 | 18 |
| `search_dir` | 11 | 0 | 11 |
| `scroll_up` | 9 | 0 | 9 |
| `find_file` | 7 | 0 | 7 |
| `create` | 6 | 0 | 6 |

## ⚠️ Common Errors Encountered

| Error Type / Pattern | Occurrences |
| :--- | :---: |
| No such file or directory | 27 |
| SyntaxError: '(' was never closed | 12 |
| HTTPError: 403 Client Error: Forbidden for url: https://api.memset.com/v1/json/dns.zone_domain_info?domain=example.com | 10 |
| IndentationError: unexpected indent | 6 |
| Syntax error | 3 |
| AttributeError: 'ConfigResolver' object has no attribute 'get' | 3 |
| HTTPError: 403 Client Error: Forbidden for url: https://api.memset.com/v1/json/dns.zone_domain_info | 3 |
| SyntaxError: closing parenthesis '}' does not match opening parenthesis '(' | 3 |
| TypeError: can only concatenate str (not "NoneType") to str | 3 |
| HTTPError: 401 Client Error: Unauthorized for url: https://api.memset.com/v1/json/dns.zone_domain_info?domain=example.com | 3 |

## 🕵️ Anomalies & Unusual Behaviors

Detected **14** unusual behavior patterns:

1. **Runaway Trajectory** in `AnalogJ__lexicon-336` (Turn 93):
   *Description*: Trajectory exceeded limit with 93 turns.
2. **Stuck Error Loop** in `AnalogJ__lexicon-336` (Turn 74):
   *Description*: Agent repeatedly received the same error: 'SyntaxError: '(' was never closed'.
3. **Stuck Error Loop** in `AnalogJ__lexicon-336` (Turn 76):
   *Description*: Agent repeatedly received the same error: 'SyntaxError: '(' was never closed'.
4. **Stuck Error Loop** in `AnalogJ__lexicon-336` (Turn 78):
   *Description*: Agent repeatedly received the same error: 'SyntaxError: '(' was never closed'.
5. **Stuck Error Loop** in `AnalogJ__lexicon-336` (Turn 80):
   *Description*: Agent repeatedly received the same error: 'SyntaxError: '(' was never closed'.
6. **Stuck Error Loop** in `AnalogJ__lexicon-336` (Turn 88):
   *Description*: Agent repeatedly received the same error: 'SyntaxError: '(' was never closed'.
7. **Stuck Error Loop** in `AnalogJ__lexicon-336` (Turn 90):
   *Description*: Agent repeatedly received the same error: 'SyntaxError: '(' was never closed'.
8. **Stuck Error Loop** in `AnalogJ__lexicon-336` (Turn 10):
   *Description*: Agent repeatedly received the same error: 'IndentationError: unexpected indent'.
9. **Stuck Error Loop** in `AnalogJ__lexicon-336` (Turn 14):
   *Description*: Agent repeatedly received the same error: 'SyntaxError: '(' was never closed'.
10. **Stuck Error Loop** in `AnalogJ__lexicon-336` (Turn 16):
   *Description*: Agent repeatedly received the same error: 'SyntaxError: '(' was never closed'.
11. **Repetitive Command Loop** in `AnalogJ__lexicon-336` (Turn 23):
   *Description*: AI executed the same command 'scroll_up' 3 times in a row.
12. **Runaway Trajectory** in `AnalogJ__lexicon-336` (Turn 311):
   *Description*: Trajectory exceeded limit with 311 turns.
13. **Stuck Error Loop** in `AnalogJ__lexicon-336` (Turn 20):
   *Description*: Agent repeatedly received the same error: 'SyntaxError: closing parenthesis '}' does not match opening parenthesis '(''.
14. **Stuck Error Loop** in `AnalogJ__lexicon-336` (Turn 32):
   *Description*: Agent repeatedly received the same error: 'No such file or directory'.
