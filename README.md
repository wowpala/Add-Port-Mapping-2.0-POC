# FortiGate VIP自动化配置工具

## 功能

批量配置多个FortiGate POP节点的VIP、VIP组和防火墙策略。

## 使用流程

### 1. 安装依赖

```powershell
uv sync
```

### 2. 初始化环境配置

创建 `.env` 文件保存可能需要的全局环境变量（如需）：
```powershell
Copy-Item .env.example .env
```

### 3. FortiGate POP 配置

复制 `config.json.template` 为 `config.json`，填入 POP 基础设施信息:

```json
{
  "pops": [
    {
      "name": "Beijing",
      "extip": "x.x.x.x",
      "admin_url": "https://y.y.y.y:10443/",
      "api_key": "your-api-key-here",
      "vdom": "root",
      "firewall_policy_id": "12"
    }
  ]
}
```

### 4. 端口映射定义

复制 `portmapping.csv.sample` 为 `portmapping.csv`，填入租户参数:

- **Tenant Prefix**: 租户前缀（如 T1-EMS），在第二行的对应列填写。
- **各 POP Mapped IP 列**: 对应 POP 的映射内网 IP（如 `10.0.x.x`），在第二行的对应列填写。

```csv
Service Port,Protocol,External Port,Mapped Port,Tenant Prefix,Beijing Mapped IP,Shanghai Mapped IP,Guangzhou Mapped IP
IPsec VPN user IKE SAML authentication port,TCP,1076,1001,T1-EMS,10.0.x.x,10.0.x.x,10.0.x.x
Wireless controller control channel port,UDP,1091,5246,,,,
...
```

说明：VIP Group 名称将会由 `{Tenant Prefix}-SASE-services` 自动生成。

### 5. 运行程序

```powershell
uv run python main.py
```

### 6. 选择需要下发的 POP

```text
============================================================
可用的POP节点:
============================================================
1. Beijing         - x.x.x.x
...
4. 全部POP
============================================================

请输入要配置的POP编号(多个用逗号分隔,例如: 1,2):
```

- 单个: `1`
- 多个: `1,2`
- 全部: `4`

### 7. 查看结果

```text
POP: Beijing
  - VIP创建成功: 6
  - VIP创建失败: 0
  - VIP Group创建: ✅ 成功
  - 防火墙策略更新: ✅ 成功
```

## 配置内容

每个POP将配置:

- **VIP (覆盖更新)**: 根据 `portmapping.csv` 映射行生成。
- **VIP Group (覆盖更新)**: 包含所有生成的 VIP。
- **防火墙策略**: 将 VIP Group 追加到指定 `firewall_policy_id` 的策略 `dstaddr` （访问目标）中。

## 核心结构

- `main.py` - 主程序交互与任务流控制
- `vip_manager.py` - VIP 自动格式化、组名生成等数据处理的核心
- `fortigate_api.py` - 处理对 FortiGate 的真实请求逻辑 (CRUD / 幂等判断)

## 日志

日志保存在 `logs/fortigate_config_YYYYMMDD_HHMMSS.log`

## 注意事项

- `config.json`、`portmapping.csv` 和 `.env` 包含敏感配置与密钥，**已被 .gitignore 排除，切勿强制提交**。
- 如果 VIP 已经存在，系统会进行自动覆盖更新（PUT）。如果策略中已经有该 VIP Group，会直接跳过。
- 首次使用建议在非线上环境验证工作流。
