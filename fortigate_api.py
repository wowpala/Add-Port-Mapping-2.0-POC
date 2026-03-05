"""
FortiGate API客户端模块
"""

import requests
import urllib3
from typing import Dict, Any

# 禁用SSL警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)


class FortiGateAPI:
    """FortiGate API客户端"""

    def __init__(self, admin_url: str, api_key: str, vdom: str = "root"):
        """
        初始化FortiGate API客户端

        Args:
            admin_url: FortiGate管理URL (例如: https://x.x.x.x:10333)
            api_key: API密钥
            vdom: Virtual Domain名称,默认为root
        """
        self.admin_url = admin_url.rstrip("/")
        self.api_key = api_key
        self.vdom = vdom
        self.session = requests.Session()
        self.session.headers.update(
            {"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}
        )
        self.session.verify = False  # 跳过SSL证书验证

    def create_vip(self, vip_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建VIP配置

        Args:
            vip_data: VIP配置数据

        Returns:
            API响应结果
        """
        url = f"{self.admin_url}/api/v2/cmdb/firewall/vip"
        params = {"datasource": 1, "with_meta": 1, "vdom": self.vdom}

        try:
            response = self.session.post(url, json=vip_data, params=params, timeout=30)
            response.raise_for_status()
            return {
                "success": True,
                "status_code": response.status_code,
                "data": response.json(),
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e),
                "status_code": (
                    getattr(e.response, "status_code", None)
                    if hasattr(e, "response")
                    else None
                ),
            }

    def create_vip_group(self, vipgrp_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        创建VIP组配置

        Args:
            vipgrp_data: VIP组配置数据

        Returns:
            API响应结果
        """
        url = f"{self.admin_url}/api/v2/cmdb/firewall/vipgrp"
        params = {"datasource": 1, "vdom": self.vdom}

        try:
            response = self.session.post(
                url, json=vipgrp_data, params=params, timeout=30
            )
            response.raise_for_status()
            return {
                "success": True,
                "status_code": response.status_code,
                "data": response.json(),
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e),
                "status_code": (
                    getattr(e.response, "status_code", None)
                    if hasattr(e, "response")
                    else None
                ),
            }

    def get_vip(self, vip_name: str) -> Dict[str, Any]:
        """
        查询VIP配置

        Args:
            vip_name: VIP名称

        Returns:
            API响应结果
        """
        url = f"{self.admin_url}/api/v2/cmdb/firewall/vip/{vip_name}"
        params = {"vdom": self.vdom}

        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return {
                "success": True,
                "status_code": response.status_code,
                "data": response.json(),
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e),
                "status_code": (
                    getattr(e.response, "status_code", None)
                    if hasattr(e, "response")
                    else None
                ),
            }

    def update_vip(self, vip_name: str, vip_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        更新VIP配置

        Args:
            vip_name: VIP名称
            vip_data: VIP配置数据

        Returns:
            API响应结果
        """
        url = f"{self.admin_url}/api/v2/cmdb/firewall/vip/{vip_name}"
        params = {"datasource": 1, "with_meta": 1, "vdom": self.vdom}

        try:
            response = self.session.put(url, json=vip_data, params=params, timeout=30)
            response.raise_for_status()
            return {
                "success": True,
                "status_code": response.status_code,
                "data": response.json(),
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e),
                "status_code": (
                    getattr(e.response, "status_code", None)
                    if hasattr(e, "response")
                    else None
                ),
            }

    def get_vip_group(self, group_name: str) -> Dict[str, Any]:
        """
        查询VIP组配置

        Args:
            group_name: VIP组名称

        Returns:
            API响应结果
        """
        url = f"{self.admin_url}/api/v2/cmdb/firewall/vipgrp/{group_name}"
        params = {"vdom": self.vdom}

        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return {
                "success": True,
                "status_code": response.status_code,
                "data": response.json(),
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e),
                "status_code": (
                    getattr(e.response, "status_code", None)
                    if hasattr(e, "response")
                    else None
                ),
            }

    def update_vip_group(
        self, group_name: str, vipgrp_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        更新VIP组配置

        Args:
            group_name: VIP组名称
            vipgrp_data: VIP组配置数据

        Returns:
            API响应结果
        """
        url = f"{self.admin_url}/api/v2/cmdb/firewall/vipgrp/{group_name}"
        params = {"datasource": 1, "vdom": self.vdom}

        try:
            response = self.session.put(
                url, json=vipgrp_data, params=params, timeout=30
            )
            response.raise_for_status()
            return {
                "success": True,
                "status_code": response.status_code,
                "data": response.json(),
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e),
                "status_code": (
                    getattr(e.response, "status_code", None)
                    if hasattr(e, "response")
                    else None
                ),
            }

    def get_firewall_policy(self, policy_id: str) -> Dict[str, Any]:
        """
        查询防火墙策略

        Args:
            policy_id: 防火墙策略ID

        Returns:
            API响应结果
        """
        url = f"{self.admin_url}/api/v2/cmdb/firewall/policy/{policy_id}"
        params = {"vdom": self.vdom}

        try:
            response = self.session.get(url, params=params, timeout=30)
            response.raise_for_status()
            return {
                "success": True,
                "status_code": response.status_code,
                "data": response.json(),
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e),
                "status_code": (
                    getattr(e.response, "status_code", None)
                    if hasattr(e, "response")
                    else None
                ),
            }

    def update_firewall_policy(
        self, policy_id: str, policy_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        更新防火墙策略

        Args:
            policy_id: 防火墙策略ID
            policy_data: 要更新的策略数据

        Returns:
            API响应结果
        """
        url = f"{self.admin_url}/api/v2/cmdb/firewall/policy/{policy_id}"
        params = {"datasource": 1, "with_meta": 1, "vdom": self.vdom}

        try:
            response = self.session.put(
                url, json=policy_data, params=params, timeout=30
            )
            response.raise_for_status()
            return {
                "success": True,
                "status_code": response.status_code,
                "data": response.json(),
            }
        except requests.exceptions.RequestException as e:
            return {
                "success": False,
                "error": str(e),
                "status_code": (
                    getattr(e.response, "status_code", None)
                    if hasattr(e, "response")
                    else None
                ),
            }

    def add_vipgrp_to_policy(self, policy_id: str, vipgrp_name: str) -> Dict[str, Any]:
        """
        将VIP Group添加到防火墙策略的dstaddr中

        Args:
            policy_id: 防火墙策略ID
            vipgrp_name: VIP Group名称

        Returns:
            API响应结果
        """
        # 先获取当前策略
        current_policy = self.get_firewall_policy(policy_id)

        if not current_policy["success"]:
            return current_policy

        # 提取策略数据
        policy_results = current_policy["data"].get("results", [])
        if not policy_results:
            return {"success": False, "error": f"Policy {policy_id} not found"}

        policy = policy_results[0]

        # 获取当前的dstaddr列表
        dstaddr = policy.get("dstaddr", [])

        # 检查VIP Group是否已存在
        for addr in dstaddr:
            if addr.get("name") == vipgrp_name:
                return {
                    "success": True,
                    "status_code": 200,
                    "message": f"VIP Group {vipgrp_name} already exists in policy {policy_id}",
                    "already_exists": True,
                }

        # 添加新的VIP Group
        dstaddr.append({"name": vipgrp_name})

        # 更新策略
        update_data = {"dstaddr": dstaddr}

        return self.update_firewall_policy(policy_id, update_data)
