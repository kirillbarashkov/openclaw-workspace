# Monthly Self-Report Cron Setup

## Option 1: Windows Task Scheduler
```powershell
# Run monthly on 1st day at 9:00 AM
$action = New-ScheduledTaskAction -Execute "openclaw" -Argument "run --prompt 'Read HEARTBEAT.md and generate monthly self-report'"
$trigger = New-ScheduledTaskTrigger -Daily -At 9am
$trigger.DaysInterval = 30
```

## Option 2: OpenClaw Gateway Cron
Add to `~/.openclaw/config/openclaw.json`:
```json
{
  "cron": {
    "mefa-monthly-report": {
      "schedule": "0 9 1 * *",
      "action": "send",
      "agent": "main",
      "message": "Monthly self-report time! Read HEARTBEAT.md and update Mefa-Monthly-Report.md in Obsidian"
    }
  }
}
```

## Option 3: Telegram Bot Reminder
Set recurring message via @kirillyubarashkov on 1st of each month.

## Current Setup
- ✅ HEARTBEAT.md updated
- ✅ Obsidian template created
- ✅ Archive folder ready

**Recommended:** Option 2 (OpenClaw Gateway Cron)
