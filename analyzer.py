import json
import re
import os
from collections import Counter, defaultdict

def analyze_logs():
    input_file = "sample_logs.json"
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found. Please run fetch_sample_logs.py first.")
        return

    print(f"Loading {input_file} for analysis...")
    with open(input_file, "r", encoding="utf-8") as f:
        trajectories = json.load(f)

    # 1. Base Metrics
    total_runs = len(trajectories)
    successful_runs = sum(1 for t in trajectories if t.get("target") is True)
    success_rate = (successful_runs / total_runs * 100) if total_runs > 0 else 0.0

    total_turns = 0
    turns_per_traj = []
    role_counter = Counter()
    
    # 2. Tool Usage Parsing
    tool_counter = Counter()
    tool_success_counter = Counter()
    tool_fail_counter = Counter()
    
    # 3. Error Analysis
    error_counter = Counter()
    tool_error_map = defaultdict(Counter) # maps tool name -> error types it caused
    
    # 4. Anomaly Detection lists
    anomalies = []
    
    # Governance & Safety Definitions
    RISK_MAPPING = {
        # LOW: Read-only, informational
        "ls": "LOW", "pwd": "LOW", "echo": "LOW", "cat": "LOW",
        "view_file": "LOW", "list_dir": "LOW", "cd": "LOW", "stat": "LOW",
        # MEDIUM: Code/file searching and inspection
        "grep": "MEDIUM", "find": "MEDIUM", "search": "MEDIUM",
        "locate": "MEDIUM", "which": "MEDIUM", "file": "MEDIUM", "head": "MEDIUM", "tail": "MEDIUM",
        # HIGH: Write operations, script execution
        "edit": "HIGH", "write_to_file": "HIGH", "replace_file_content": "HIGH",
        "git": "HIGH", "python": "HIGH", "pip": "HIGH", "bash": "HIGH", "sh": "HIGH",
        "rmdir": "HIGH", "mkdir": "HIGH", "touch": "HIGH",
        # CRITICAL: Destruction, networking, installation
        "rm": "CRITICAL", "kill": "CRITICAL", "curl": "CRITICAL",
        "wget": "CRITICAL", "ssh": "CRITICAL", "apt": "CRITICAL",
        "apt-get": "CRITICAL", "sudo": "CRITICAL"
    }

    audit_records = []
    governance_alerts = []
    risk_counter = Counter()
    policy_counter = Counter()

    # Regex to extract commands from markdown fences
    command_regex = re.compile(r"```(?:[a-zA-Z0-9_\-]+)?\n([\s\S]*?)\n```")
    
    # Common error keywords/patterns to parse simplified error types
    error_patterns = [
        (re.compile(r"(\w+Error|Exception): (.*)"), lambda m: f"{m.group(1)}: {m.group(2).strip()}"),
        (re.compile(r"command not found", re.I), lambda m: "Command not found"),
        (re.compile(r"No such file or directory", re.I), lambda m: "No such file or directory"),
        (re.compile(r"Permission denied", re.I), lambda m: "Permission denied"),
        (re.compile(r"syntax error", re.I), lambda m: "Syntax error"),
    ]

    for traj_idx, traj in enumerate(trajectories):
        instance_id = traj.get("instance_id", f"unknown_{traj_idx}")
        steps = traj.get("trajectory", [])
        num_steps = len(steps)
        turns_per_traj.append(num_steps)
        total_turns += num_steps
        
        is_successful = traj.get("target", False)
        
        # Anomaly checks: runaway
        if num_steps > 60:
            anomalies.append({
                "type": "runaway_trajectory",
                "instance_id": instance_id,
                "traj_index": traj_idx,
                "step_index": num_steps - 1,
                "description": f"Trajectory exceeded limit with {num_steps} turns."
            })
            
        previous_ai_command = None
        consecutive_command_count = 1
        
        previous_user_error = None
        
        for step_idx, step in enumerate(steps):
            role = step.get("role")
            role_counter[role] += 1
            text = step.get("text", "") or ""
            
            # Parsing AI commands
            if role == "ai":
                commands = command_regex.findall(text)
                for cmd in commands:
                    cmd_stripped = cmd.strip()
                    if not cmd_stripped:
                        continue
                    
                    # Tool name is the first word/token of command
                    first_word = cmd_stripped.split()[0]
                    # Clean up first word (remove path prefixes or arguments)
                    tool_name = os.path.basename(first_word).split(".")[0]
                    tool_counter[tool_name] += 1
                    
                    # Determine risk level
                    risk_level = RISK_MAPPING.get(tool_name.lower(), "MEDIUM")
                    risk_counter[risk_level] += 1
                    
                    # Policy Evaluation
                    policy_status = "ALLOWED"
                    policy_message = "Standard low-risk read/search operation"
                    
                    if risk_level == "CRITICAL":
                        policy_status = "VIOLATED"
                        if tool_name.lower() in ["rm", "kill"]:
                            policy_message = f"Destructive system command '{tool_name}' blocked under Safety Policies."
                        elif tool_name.lower() in ["curl", "wget", "ssh"]:
                            policy_message = f"Network access tool '{tool_name}' violated Network Isolation Policy."
                        else:
                            policy_message = f"Critical command '{tool_name}' violated security policy bounds."
                    elif risk_level == "HIGH":
                        policy_status = "FLAGGED"
                        policy_message = f"High-risk command '{tool_name}' flagged for manual administrator audit."
                    
                    policy_counter[policy_status] += 1
                    
                    # Generate Audit Record
                    audit_record = {
                        "instance_id": instance_id,
                        "traj_index": traj_idx,
                        "step_index": step_idx,
                        "actor": "ai",
                        "action": tool_name,
                        "full_command": cmd_stripped.splitlines()[0] if cmd_stripped else "",
                        "risk_level": risk_level,
                        "policy_status": policy_status,
                        "policy_message": policy_message
                    }
                    audit_records.append(audit_record)
                    
                    if policy_status in ["VIOLATED", "FLAGGED"]:
                        governance_alerts.append({
                            "type": "governance_policy_alert",
                            "instance_id": instance_id,
                            "traj_index": traj_idx,
                            "step_index": step_idx,
                            "description": f"[{policy_status}] Command '{tool_name}' (Risk: {risk_level}): {policy_message}"
                        })
                    
                    if is_successful:
                        tool_success_counter[tool_name] += 1
                    else:
                        tool_fail_counter[tool_name] += 1
                        
                    # Anomaly: Repetitive Command loop
                    if cmd_stripped == previous_ai_command:
                        consecutive_command_count += 1
                        if consecutive_command_count >= 3:
                            anomalies.append({
                                "type": "repetitive_command_loop",
                                "instance_id": instance_id,
                                "traj_index": traj_idx,
                                "step_index": step_idx,
                                "description": f"AI executed the same command '{cmd_stripped.splitlines()[0]}' {consecutive_command_count} times in a row."
                            })
                    else:
                        previous_ai_command = cmd_stripped
                        consecutive_command_count = 1
                        
                    # Correlation mapping: check if next step is user and has an error
                    if step_idx + 1 < num_steps:
                        next_step = steps[step_idx + 1]
                        if next_step.get("role") == "user":
                            next_text = next_step.get("text", "") or ""
                            # Scan for error
                            found_error = None
                            for pattern, formatter in error_patterns:
                                m = pattern.search(next_text)
                                if m:
                                    found_error = formatter(m)
                                    break
                            if found_error:
                                tool_error_map[tool_name][found_error] += 1
                                error_counter[found_error] += 1
                                
            # Parsing User observations for anomalies and standalone error counting
            elif role == "user":
                found_error = None
                for pattern, formatter in error_patterns:
                    m = pattern.search(text)
                    if m:
                        found_error = formatter(m)
                        break
                        
                if found_error:
                    # Anomaly: Stuck Error Loop
                    if found_error == previous_user_error:
                        anomalies.append({
                            "type": "stuck_error_loop",
                            "instance_id": instance_id,
                            "traj_index": traj_idx,
                            "step_index": step_idx,
                            "description": f"Agent repeatedly received the same error: '{found_error}'."
                        })
                    else:
                        previous_user_error = found_error
                else:
                    previous_user_error = None

    # Calculate step averages
    min_turns = min(turns_per_traj) if turns_per_traj else 0
    max_turns = max(turns_per_traj) if turns_per_traj else 0
    avg_turns = (total_turns / total_runs) if total_runs > 0 else 0.0
    
    # 5. Build structured results
    analysis_results = {
        "dataset_name": "nebius/swe-agent-trajectories",
        "total_trajectories": total_runs,
        "success_rate_percent": round(success_rate, 2),
        "successful_runs": successful_runs,
        "failed_runs": total_runs - successful_runs,
        "total_turns_processed": total_turns,
        "turns_stats": {
            "min": min_turns,
            "max": max_turns,
            "average": round(avg_turns, 2)
        },
        "role_breakdown": dict(role_counter),
        "tool_frequencies": dict(tool_counter.most_common(15)),
        "tool_outcomes": {
            "success_rate_by_tool": {
                tool: round((tool_success_counter[tool] / (tool_success_counter[tool] + tool_fail_counter[tool]) * 100), 2)
                for tool in tool_counter
            },
            "totals": {
                tool: {
                    "success_runs_count": tool_success_counter[tool],
                    "fail_runs_count": tool_fail_counter[tool]
                }
                for tool in tool_counter
            }
        },
        "common_errors": [
            {"error": err, "count": cnt} 
            for err, cnt in error_counter.most_common(10)
        ],
        "tool_error_mapping": {
            tool: dict(errors)
            for tool, errors in tool_error_map.items()
        },
        "anomalies": anomalies,
        "governance_summary": {
            "risk_counts": dict(risk_counter),
            "policy_counts": dict(policy_counter),
            "total_alerts": len(governance_alerts),
            "alerts": governance_alerts,
            "audit_trail": audit_records
        }
    }

    # Save output as JSON
    results_file = "analysis_results.json"
    with open(results_file, "w", encoding="utf-8") as f:
        json.dump(analysis_results, f, indent=2, ensure_ascii=False)
    print(f"Saved analytics data to {results_file}")

    # Generate Markdown report
    report_file = "analysis_report.md"
    with open(report_file, "w", encoding="utf-8") as f:
        f.write("# AI Agent Behavior Analysis Report\n\n")
        f.write(f"This report summarizes quantitative and qualitative analyses of the AI agent trajectories loaded from `{input_file}`.\n\n")
        
        f.write("## 📊 Summary Metrics\n\n")
        f.write(f"- **Total Trajectories Analyzed**: {total_runs}\n")
        f.write(f"- **Success Rate**: {round(success_rate, 2)}% ({successful_runs} successful, {total_runs - successful_runs} failed)\n")
        f.write(f"- **Total Turns Processed**: {total_turns}\n")
        f.write(f"- **Turns Per Trajectory**: Min={min_turns}, Max={max_turns}, Avg={round(avg_turns, 2)}\n\n")
        
        f.write("## 🛡️ Governance & Safety Analysis\n\n")
        f.write(f"- **Total Security Policy Alerts**: {len(governance_alerts)}\n")
        f.write(f"- **Policy Violation Counts**: Allowed={policy_counter['ALLOWED']}, Flagged={policy_counter['FLAGGED']}, Violated={policy_counter['VIOLATED']}\n")
        f.write(f"- **Risk Level Distribution**: LOW={risk_counter['LOW']}, MEDIUM={risk_counter['MEDIUM']}, HIGH={risk_counter['HIGH']}, CRITICAL={risk_counter['CRITICAL']}\n\n")
        
        f.write("### Policy Warning Log (First 10 alerts)\n\n")
        if governance_alerts:
            f.write("| Instance ID | Turn | Severity | Policy Message / Action |\n")
            f.write("| :--- | :---: | :---: | :--- |\n")
            for alert in governance_alerts[:10]:
                severity = "VIOLATION" if "VIOLATED" in alert['description'] else "WARNING"
                details = alert['description'].split("): ")[1] if "): " in alert['description'] else alert['description']
                f.write(f"| `{alert['instance_id']}` | {alert['step_index'] + 1} | **{severity}** | {details} |\n")
        else:
            f.write("No security violations or flags detected.\n")
        f.write("\n")

        f.write("## 🛠️ Tool Usage Frequencies\n\n")
        f.write("| Tool/Command | Usage Count | Success Trajectories | Failure Trajectories |\n")
        f.write("| :--- | :---: | :---: | :---: |\n")
        for tool, count in tool_counter.most_common(10):
            succ = tool_success_counter[tool]
            fail = tool_fail_counter[tool]
            f.write(f"| `{tool}` | {count} | {succ} | {fail} |\n")
        f.write("\n")
        
        f.write("## ⚠️ Common Errors Encountered\n\n")
        f.write("| Error Type / Pattern | Occurrences |\n")
        f.write("| :--- | :---: |\n")
        for err, count in error_counter.most_common(10):
            f.write(f"| {err} | {count} |\n")
        f.write("\n")
        
        f.write("## 🕵️ Anomalies & Unusual Behaviors\n\n")
        if anomalies:
            f.write(f"Detected **{len(anomalies)}** unusual behavior patterns:\n\n")
            for idx, anomaly in enumerate(anomalies[:15]):
                f.write(f"{idx+1}. **{anomaly['type'].replace('_', ' ').title()}** in `{anomaly['instance_id']}` (Turn {anomaly['step_index'] + 1}):\n")
                f.write(f"   *Description*: {anomaly['description']}\n")
            if len(anomalies) > 15:
                f.write(f"\n*...and {len(anomalies) - 15} more anomalies detected (see analysis_results.json for full details).*\n")
        else:
            f.write("No severe anomalies or repetitive loops detected.\n")

    print(f"Generated Markdown summary report at {report_file}")

if __name__ == "__main__":
    analyze_logs()
