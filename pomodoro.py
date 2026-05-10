#!/usr/bin/env python3
import time
import sys
import os
import json
import subprocess
from datetime import datetime

WORK_MIN = 25
SHORT_BREAK_MIN = 5
LONG_BREAK_MIN = 15
SESSIONS_BEFORE_LONG = 4
HISTORY_FILE = os.path.join(os.path.dirname(__file__), "history.json")

COLORS = {
    "red":    "\033[91m",
    "green":  "\033[92m",
    "yellow": "\033[93m",
    "cyan":   "\033[96m",
    "bold":   "\033[1m",
    "reset":  "\033[0m",
}

TOMATO = r"""
    (    )
   (   )  )
    ) (  (
  _________
 /         \
|  🍅 DONE! |
 \_________/
"""

COFFEE = r"""
    ) )
   ( (
  _____
 |     |]
 |  ☕  |
 \_____/
"""

def c(color, text):
    return f"{COLORS[color]}{text}{COLORS['reset']}"

def beep(n=3):
    for _ in range(n):
        try:
            subprocess.run(["afplay", "/System/Library/Sounds/Glass.aiff"],
                           capture_output=True, timeout=3)
        except Exception:
            print("\a", end="", flush=True)
        time.sleep(0.4)

def clear():
    os.system("clear")

def progress_bar(elapsed, total, width=40):
    filled = int(width * elapsed / total)
    bar = "█" * filled + "░" * (width - filled)
    pct = int(100 * elapsed / total)
    return f"[{bar}] {pct}%"

def fmt_time(seconds):
    m, s = divmod(int(seconds), 60)
    return f"{m:02d}:{s:02d}"

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE) as f:
                return json.load(f)
        except (json.JSONDecodeError, KeyError):
            pass
    return {"sessions": 0, "total_work_min": 0, "log": []}

def save_history(data):
    with open(HISTORY_FILE, "w") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def run_timer(label, total_min, color):
    total_sec = total_min * 60
    start = time.time()
    while True:
        elapsed = time.time() - start
        remaining = total_sec - elapsed
        if remaining <= 0:
            break
        clear()
        print(c("bold", f"\n  🍅 Pomodoro Timer\n"))
        print(c(color, f"  {label}"))
        print(f"\n  {c('bold', fmt_time(remaining))} 残り\n")
        print(f"  {progress_bar(elapsed, total_sec)}\n")
        print(c("cyan", "  [Ctrl+C で中断]\n"))
        time.sleep(1)

def show_stats(history):
    clear()
    print(c("bold", "\n  📊 統計\n"))
    print(f"  完了セッション数 : {c('green', str(history['sessions']))}")
    print(f"  累計作業時間     : {c('green', str(history['total_work_min']))} 分")
    if history["log"]:
        print(f"\n  直近5セッション:")
        for entry in history["log"][-5:]:
            print(f"    {entry['date']}  {entry['type']}")
    print()
    input("  Enterで戻る...")

def main():
    history = load_history()
    session_count = 0

    clear()
    print(c("bold", "\n  🍅 Pomodoro Timer へようこそ！\n"))
    print(f"  作業 {WORK_MIN}分 → 休憩 {SHORT_BREAK_MIN}分 のサイクルで集中しよう。")
    print(f"  {SESSIONS_BEFORE_LONG}セッション後は長休憩 {LONG_BREAK_MIN}分。\n")
    input("  Enterでスタート！")

    while True:
        try:
            # --- 作業セッション ---
            session_count += 1
            total_sessions = history["sessions"] + session_count
            label = f"作業中... (通算 {total_sessions} セッション目)"
            run_timer(label, WORK_MIN, "red")

            # 完了通知
            history["sessions"] += 1
            history["total_work_min"] += WORK_MIN
            history["log"].append({
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "type": "作業"
            })
            save_history(history)

            beep(3)
            clear()
            print(c("green", TOMATO))
            print(c("bold", f"  セッション完了！おつかれさまでした 🎉\n"))
            print(f"  今日の累計: {c('yellow', str(history['total_work_min']))} 分\n")

            # 長休憩か短休憩か
            if session_count % SESSIONS_BEFORE_LONG == 0:
                break_min = LONG_BREAK_MIN
                break_label = f"長めの休憩 ({LONG_BREAK_MIN}分) ☕"
                print(c("cyan", f"  {SESSIONS_BEFORE_LONG}セッション達成！長めの休憩をどうぞ。\n"))
            else:
                break_min = SHORT_BREAK_MIN
                break_label = f"短い休憩 ({SHORT_BREAK_MIN}分) ☕"

            input(f"  Enterで{break_label}スタート...")

            # --- 休憩セッション ---
            run_timer(break_label, break_min, "cyan")

            history["log"].append({
                "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "type": "休憩"
            })
            save_history(history)

            beep(2)
            clear()
            print(c("yellow", COFFEE))
            print(c("bold", "  休憩終了！次のセッションを始めましょう。\n"))

            choice = input("  [Enter] 続ける  [s] 統計  [q] 終了 > ").strip().lower()
            if choice == "q":
                break
            elif choice == "s":
                show_stats(history)

        except KeyboardInterrupt:
            print(c("yellow", "\n\n  中断しました。お疲れ様！\n"))
            save_history(history)
            show = input("  統計を見ますか？ [y/N] ").strip().lower()
            if show == "y":
                show_stats(history)
            break

    clear()
    print(c("bold", "\n  お疲れ様でした！🍅\n"))
    print(f"  本日の作業時間: {c('green', str(history['total_work_min']))} 分")
    print(f"  完了セッション: {c('green', str(history['sessions']))} 回\n")

if __name__ == "__main__":
    main()
