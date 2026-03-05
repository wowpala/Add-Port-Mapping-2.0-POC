"""
FortiGate VIP自动化配置工具
支持批量配置多个POP的VIP和VIP组
"""

import json
import logging
from datetime import datetime
from pathlib import Path
from typing import List, Dict, Any
from fortigate_api import FortiGateAPI
from vip_manager import VIPManager


# 配置日志
def setup_logging():
    """设置日志记录"""
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_file = log_dir / f"fortigate_config_{timestamp}.log"

    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(log_file, encoding="utf-8"),
            logging.StreamHandler(),
        ],
    )
    return logging.getLogger(__name__)


def load_config(config_file: str = "config.json") -> Dict[str, Any]:
    """
    加载配置文件

    Args:
        config_file: 配置文件路径

    Returns:
        配置字典
    """
    with open(config_file, "r", encoding="utf-8") as f:
        return json.load(f)


def select_pops(available_pops: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """
    交互式选择需要配置的POP

    Args:
        available_pops: 可用的POP列表

    Returns:
        用户选择的POP列表
    """
    print("\n" + "=" * 60)
    print("可用的POP节点:")
    print("=" * 60)

    for idx, pop in enumerate(available_pops, 1):
        print(f"{idx}. {pop['name']:15} - {pop['extip']}")

    print(f"{len(available_pops) + 1}. 全部POP")
    print("=" * 60)

    while True:
        try:
            choices = input(
                "\n请输入要配置的POP编号(多个用逗号分隔,例如: 1,2): "
            ).strip()

            # 解析用户输入
            if not choices:
                print("❌ 输入不能为空,请重新输入")
                continue

            selected_indices = [int(x.strip()) for x in choices.split(",")]

            # 检查是否选择了"全部"
            if (len(available_pops) + 1) in selected_indices:
                print(f"\n✅ 已选择: 全部POP ({len(available_pops)}个)")
                return available_pops

            # 验证输入范围
            if any(idx < 1 or idx > len(available_pops) for idx in selected_indices):
                print(f"❌ 编号超出范围,请输入1-{len(available_pops) + 1}之间的数字")
                continue

            # 返回选中的POP
            selected_pops = [available_pops[idx - 1] for idx in selected_indices]
            pop_names = ", ".join([pop["name"] for pop in selected_pops])
            print(f"\n✅ 已选择: {pop_names}")

            # 确认
            confirm = input("\n确认配置以上POP? (y/n): ").strip().lower()
            if confirm == "y":
                return selected_pops
            else:
                print("\n重新选择...")

        except ValueError:
            print("❌ 输入格式错误,请输入数字,多个用逗号分隔")
        except KeyboardInterrupt:
            print("\n\n⚠️  操作已取消")
            exit(0)


def configure_pop(pop: Dict[str, Any], logger: logging.Logger) -> Dict[str, Any]:
    """
    配置单个POP

    Args:
        pop: POP配置信息
        logger: 日志记录器

    Returns:
        配置结果统计
    """
    pop_name = pop["name"]
    logger.info(f"\n{'=' * 60}")
    logger.info(f"开始配置 POP: {pop_name}")
    logger.info(f"{'=' * 60}")

    result = {
        "pop": pop_name,
        "vips_created": 0,
        "vips_failed": 0,
        "vipgrp_created": False,
        "policy_updated": False,
        "errors": [],
    }

    try:
        # 初始化API客户端
        api = FortiGateAPI(
            admin_url=pop["admin_url"], api_key=pop["api_key"], vdom=pop["vdom"]
        )

        # 初始化VIP管理器
        vip_manager = VIPManager(extip=pop["extip"])
        vip_manager.load_from_csv("portmapping.csv", pop["name"])

        # 生成所有VIP配置
        vip_configs = vip_manager.generate_all_vip_configs()
        logger.info(f"生成了 {len(vip_configs)} 个VIP配置")

        # 创建VIP
        vip_names = []
        for vip_config in vip_configs:
            vip_name = vip_config["name"]
            logger.info(f"正在创建 VIP: {vip_name}")

            response = api.create_vip(vip_config)
            if response["success"]:
                logger.info(f"✅ VIP创建成功: {vip_name}")
                result["vips_created"] += 1
                vip_names.append(vip_name)
            else:
                # 检查是否存在
                check_res = api.get_vip(vip_name)
                if check_res["success"]:
                    logger.info(f"ℹ️  VIP {vip_name} 已存在, 正在尝试覆盖...")
                    update_response = api.update_vip(vip_name, vip_config)
                    if update_response["success"]:
                        logger.info(f"✅ VIP覆盖成功: {vip_name}")
                        result["vips_created"] += 1
                        vip_names.append(vip_name)
                    else:
                        logger.error(
                            f"❌ VIP覆盖失败: {vip_name} - {update_response.get('error', 'Unknown error')}"
                        )
                        result["vips_failed"] += 1
                        result["errors"].append(
                            f"VIP {vip_name} update: {update_response.get('error', 'Unknown error')}"
                        )
                else:
                    logger.error(
                        f"❌ VIP创建失败: {vip_name} - {response.get('error', 'Unknown error')}"
                    )
                    result["vips_failed"] += 1
                    result["errors"].append(
                        f"VIP {vip_name}: {response.get('error', 'Unknown error')}"
                    )

        # 创建VIP组
        if vip_names:
            group_name = vip_manager.vip_group_name
            logger.info(f"\n正在创建 VIP Group: {group_name}")

            vipgrp_config = vip_manager.create_vip_group_config(vip_names)
            response = api.create_vip_group(vipgrp_config)

            vipgrp_success = False
            if response["success"]:
                logger.info(f"✅ VIP Group创建成功: {group_name}")
                result["vipgrp_created"] = True
                vipgrp_success = True
            else:
                # 检查是否存在
                check_res = api.get_vip_group(group_name)
                if check_res["success"]:
                    logger.info(f"ℹ️  VIP Group {group_name} 已存在, 正在尝试覆盖...")
                    update_response = api.update_vip_group(group_name, vipgrp_config)
                    if update_response["success"]:
                        logger.info(f"✅ VIP Group覆盖成功: {group_name}")
                        result["vipgrp_created"] = True
                        vipgrp_success = True
                    else:
                        logger.error(
                            f"❌ VIP Group覆盖失败: {group_name} - {update_response.get('error', 'Unknown error')}"
                        )
                        result["errors"].append(
                            f"VIP Group {group_name} update: {update_response.get('error', 'Unknown error')}"
                        )
                else:
                    logger.error(
                        f"❌ VIP Group创建失败: {group_name} - {response.get('error', 'Unknown error')}"
                    )
                    result["errors"].append(
                        f"VIP Group {group_name}: {response.get('error', 'Unknown error')}"
                    )

            if vipgrp_success:
                # 将VIP Group添加到防火墙策略
                if "firewall_policy_id" in pop:
                    policy_id = pop["firewall_policy_id"]
                    logger.info(f"\n正在将VIP Group添加到防火墙策略: {policy_id}")

                    policy_response = api.add_vipgrp_to_policy(policy_id, group_name)

                    if policy_response["success"]:
                        if policy_response.get("already_exists"):
                            logger.info(f"ℹ️  VIP Group已存在于策略{policy_id}中")
                            result["policy_updated"] = "already_exists"
                        else:
                            logger.info(f"✅ 防火墙策略{policy_id}更新成功")
                            result["policy_updated"] = True
                    else:
                        logger.error(
                            f"❌ 防火墙策略{policy_id}更新失败: {policy_response.get('error', 'Unknown error')}"
                        )
                        result["policy_updated"] = False
                        result["errors"].append(
                            f"Policy {policy_id}: {policy_response.get('error', 'Unknown error')}"
                        )
                else:
                    logger.warning("⚠️  未配置firewall_policy_id,跳过防火墙策略更新")
                    result["policy_updated"] = "skipped"

    except Exception as e:
        logger.error(f"❌ 配置 {pop_name} 时发生异常: {str(e)}")
        result["errors"].append(f"Exception: {str(e)}")

    return result


def print_summary(results: List[Dict[str, Any]], logger: logging.Logger):
    """
    打印配置结果汇总

    Args:
        results: 配置结果列表
        logger: 日志记录器
    """
    logger.info(f"\n\n{'=' * 60}")
    logger.info("配置结果汇总")
    logger.info(f"{'=' * 60}\n")

    total_vips = 0
    total_failed = 0
    total_groups = 0

    for result in results:
        logger.info(f"POP: {result['pop']}")
        logger.info(f"  - VIP创建成功: {result['vips_created']}")
        logger.info(f"  - VIP创建失败: {result['vips_failed']}")
        logger.info(
            f"  - VIP Group创建: {'✅ 成功' if result['vipgrp_created'] else '❌ 失败'}"
        )

        # 防火墙策略更新状态
        policy_status = result.get("policy_updated", False)
        if policy_status == True:
            logger.info(f"  - 防火墙策略更新: ✅ 成功")
        elif policy_status == "already_exists":
            logger.info(f"  - 防火墙策略更新: ℹ️  已存在")
        elif policy_status == "skipped":
            logger.info(f"  - 防火墙策略更新: ⚠️  跳过")
        elif policy_status == False:
            logger.info(f"  - 防火墙策略更新: ❌ 失败")

        if result["errors"]:
            logger.info(f"  - 错误信息:")
            for error in result["errors"]:
                logger.info(f"    • {error}")

        logger.info("")

        total_vips += result["vips_created"]
        total_failed += result["vips_failed"]
        if result["vipgrp_created"]:
            total_groups += 1

    logger.info(f"{'=' * 60}")
    logger.info(
        f"总计: VIP成功 {total_vips}, VIP失败 {total_failed}, VIP Group成功 {total_groups}/{len(results)}"
    )
    logger.info(f"{'=' * 60}\n")


def main():
    """主函数"""
    logger = setup_logging()

    print("\n" + "=" * 60)
    print("FortiGate VIP自动化配置工具")
    print("=" * 60)

    try:
        # 加载配置
        config = load_config()
        logger.info("配置文件加载成功")

        # 交互式选择POP
        selected_pops = select_pops(config["pops"])

        # 确认开始配置
        print(f"\n📋 即将配置 {len(selected_pops)} 个POP节点")
        print(f"📋 每个POP将创建 6 个VIP和 1 个VIP Group")
        print(f"📋 日志文件保存在 logs/ 目录\n")

        input("按Enter键开始配置...")

        # 批量配置
        results = []
        for pop in selected_pops:
            result = configure_pop(pop, logger)
            results.append(result)

        # 打印汇总
        print_summary(results, logger)

        print("\n✅ 配置完成!")

    except FileNotFoundError as e:
        logger.error(f"❌ 文件未找到: {e}")
        print(f"\n❌ 错误: 文件未找到 - {e}")
    except json.JSONDecodeError as e:
        logger.error(f"❌ 配置文件格式错误: {e}")
        print(f"\n❌ 错误: 配置文件格式错误 - {e}")
    except KeyboardInterrupt:
        logger.warning("\n⚠️  用户中断操作")
        print("\n\n⚠️  操作已取消")
    except Exception as e:
        logger.error(f"❌ 发生未知错误: {e}", exc_info=True)
        print(f"\n❌ 错误: {e}")


if __name__ == "__main__":
    main()
