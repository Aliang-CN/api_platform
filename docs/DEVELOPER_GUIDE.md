# 开发者接入指南

## 快速开始

### 1. 注册账号

访问开发者平台，使用邮箱和密码完成注册。

注册成功后，系统会自动生成唯一用户UUID（格式：`usr_xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx`），可在"设置"页面查看。

### 2. 创建API密钥

1. 登录开发者平台
2. 进入"API密钥"页面
3. 点击"创建密钥"
4. **重要**：API Key仅展示一次，请立即复制并妥善保管

### 3. 了解价格

通过商务渠道了解模型价格和积分换算规则：
- 1 USD = 100 积分
- 不同模型和规格价格不同
- 可在开发者平台查看模型列表和价格

### 4. 测试对接（可选）

联系管理员申请测试积分，用于接口调试和验证。

测试积分特点：
- 有使用期限（默认30天）
- 优先消耗
- 不可提现和开票
- 过期自动失效

### 5. 充值积分

商务完成企业资料审核后，联系管理员进行线下充值：
- 充值金额：USD
- 汇率：1 USD = 100 积分
- 实时到账
- 支持转账凭证号记录

### 6. 创建生成任务

使用API Key调用创建作业接口：

```bash
curl -X POST "https://api.example.com/api/v1/jobs" \
  -H "Authorization: Bearer YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model_name": "VEO 3.1",
    "model_type": "video",
    "model_spec": "normal",
    "resolution": "1080p",
    "duration": 10,
    "prompt": "A beautiful sunset"
  }'
```

**重要说明**：
- 创建时直接扣费（按预计时长预扣）
- 余额不足将拒绝创建
- 提交后不可取消
- 支持传入 `task_uuid` 用于客户端追踪

### 7. 查询作业状态

使用轮询方式查询作业状态：

```python
import time
import requests

def poll_job_status(job_id, api_key):
    interval = 2  # 初始间隔2秒
    max_duration = 300  # 最大5分钟
    start_time = time.time()
    
    while time.time() - start_time < max_duration:
        response = requests.get(
            f"https://api.example.com/api/v1/jobs/{job_id}",
            headers={"Authorization": f"Bearer {api_key}"}
        )
        job = response.json()
        
        if job['status'] in ['succeeded', 'failed']:
            return job
        
        # 指数退避
        time.sleep(interval)
        interval = min(interval * 1.5, 10)
    
    raise TimeoutError("轮询超时")

# 使用示例
job = create_job(...)
result = poll_job_status(job['job_id'], API_KEY)
```

### 8. 获取结果

任务完成后，从查询接口获取结果URL：

```json
{
  "status": "succeeded",
  "result_url": "https://cdn.example.com/results/video.mp4",
  "usage": {
    "seconds": 10
  },
  "charge_credits": 400
}
```

### 9. 结算与对账

- 成功生成：按实际产出计费，差额自动退回
- 失败：不扣费，已扣费用全额退回
- 在开发者平台可查看余额和流水明细
- 支持导出CSV/Excel格式

## 计费规则

### 基本规则

1. **预扣费**：创建作业时按预计时长预扣费用
2. **实际计费**：完成后按实际产出时长计费（向上取整，最小1秒）
3. **退款**：实际费用低于预扣费用时，差额自动退回
4. **失败不扣费**：作业失败时全额退款

### 示例

**场景1：正常完成**
- 预计时长：12秒
- 价格：40积分/秒
- 预扣：480积分
- 实际产出：10.3秒 → 向上取整为11秒
- 实际扣费：440积分
- 退回：40积分

**场景2：作业失败**
- 预扣：480积分
- 实际：失败
- 退回：480积分（全额）

## 常见问题

### Q: 如何查看我的用户UUID？

A: 登录开发者平台，进入"设置"页面即可查看和复制用户UUID。

### Q: 余额不足怎么办？

A: 创建作业前系统会检查余额，余额不足将拒绝创建。请先联系管理员充值。

### Q: 可以取消已提交的作业吗？

A: 不可以。提交后不可取消，请合理评估预计时长。

### Q: 如何追踪我的任务？

A: 创建作业时可传入 `task_uuid` 字段，后续可通过 `task_uuid` 或 `job_id` 查询状态。

### Q: 测试积分和正式积分有什么区别？

A: 
- 测试积分：有有效期，优先消耗，不可提现和开票
- 正式积分：永久有效，可提现和开票

### Q: 如何导出用量数据？

A: 在开发者平台的"用量查询"页面，支持按条件筛选并导出CSV/Excel格式。

## 技术支持

- API文档：访问 `/api/docs` 查看完整API文档
- 问题反馈：通过客服渠道反馈
- 紧急问题：联系技术支持团队

