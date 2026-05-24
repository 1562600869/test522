#!/usr/bin/env python3
import argparse
import json
import os
from datetime import date, timedelta

CONFIG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "water_config.json")
DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "water_data.json")


def load_config():
    try:
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    except FileNotFoundError:
        print("提示：未找到配置文件，使用默认目标 2000ml")
        return {"goal": 2000}


def save_config(config):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=2)


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    return {}


def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=2)


def cmd_add(amount):
    data = load_data()
    today = date.today().isoformat()
    if today not in data:
        data[today] = 0
    data[today] += amount
    save_data(data)
    config = load_config()
    goal = config["goal"]
    current = data[today]
    remaining = max(0, goal - current)
    if remaining > 0:
        print(f"已记录 {amount}ml，今日总计 {current}ml，距离目标还差 {remaining}ml")
    else:
        print(f"已记录 {amount}ml，今日总计 {current}ml，恭喜达成今日目标！")


def cmd_today():
    data = load_data()
    config = load_config()
    goal = config["goal"]
    today = date.today().isoformat()
    current = data.get(today, 0)
    print(f"今日已喝 {current}ml，目标 {goal}ml")
    if current >= goal:
        excess = current - goal
        print(f"已完成！今天喝了{current}ml，超出{excess}ml")
    else:
        remaining = goal - current
        print(f"还差 {remaining}ml 达成目标")
    progress = min(100, int(current / goal * 100))
    bar_length = 20
    filled = int(progress / 100 * bar_length)
    bar = "█" * filled + "░" * (bar_length - filled)
    print(f"进度: {bar} {progress}%")


def cmd_log():
    data = load_data()
    config = load_config()
    goal = config["goal"]
    today = date.today()
    print("最近7天喝水记录：")
    print("-" * 40)
    print(f"{'日期':<12}{'喝水量':<10}{'目标':<8}{'状态'}")
    print("-" * 40)
    for i in range(6, -1, -1):
        day = today - timedelta(days=i)
        day_str = day.isoformat()
        amount = data.get(day_str, 0)
        status = "✅ 达标" if amount >= goal else "❌ 未达标"
        weekday = ["一", "二", "三", "四", "五", "六", "日"]
        day_label = f"{day_str} (周{weekday[day.weekday()]})"
        print(f"{day_label:<12}{amount:<10}{goal:<8}{status}")


def cmd_set_goal(goal):
    config = load_config()
    config["goal"] = goal
    save_config(config)
    print(f"每日目标已设置为 {goal}ml")


def main():
    parser = argparse.ArgumentParser(description="每日喝水记录工具")
    subparsers = parser.add_subparsers(dest="command", help="可用命令")

    add_parser = subparsers.add_parser("add", help="添加喝水量")
    add_parser.add_argument("amount", type=int, help="喝水量（ml）")
    add_parser.add_argument("--goal", type=int, help="设置每日目标（ml）")

    today_parser = subparsers.add_parser("today", help="查看今日记录")
    today_parser.add_argument("--goal", type=int, help="设置每日目标（ml）")

    log_parser = subparsers.add_parser("log", help="查看最近7天记录")
    log_parser.add_argument("--goal", type=int, help="设置每日目标（ml）")

    args = parser.parse_args()

    if args.goal:
        cmd_set_goal(args.goal)

    if args.command == "add":
        cmd_add(args.amount)
    elif args.command == "today":
        cmd_today()
    elif args.command == "log":
        cmd_log()
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
