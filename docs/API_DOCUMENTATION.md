# API 文档

## 基础信息

- **Base URL**: `https://api.example.com/api/v1`
- **协议**: HTTPS
- **数据格式**: JSON
- **字符编码**: UTF-8

## 认证方式

### JWT 认证（Web端）

用于开发者平台和管理后台的Web界面。

**请求头格式**:
```
Authorization: Bearer <JWT_TOKEN>
```

### API Key 认证（API调用）

用于API接口调用。

**请求头格式**:
```
Authorization: Bearer <API_KEY>
```

API Key格式：`sk-xxxxx`，在开发者控制台创建后仅展示一次，请妥善保管。

## 通用响应格式

### 成功响应

直接返回所需数据：

```json
{
  "id": 1,
  "name": "example"
}
```

列表类接口包含分页信息：

```json
{
  "total": 100,
  "page": 1,
  "page_size": 20,
  "items": [...]
}
```

### 错误响应

```json
{
  "detail": "错误描述信息"
}
```

**HTTP状态码**:
- `200`: 成功
- `201`: 创建成功
- `400`: 请求参数错误
- `401`: 未认证
- `403`: 无权限
- `404`: 资源不存在
- `429`: 请求频率超限
- `500`: 服务器错误

## 接口列表

### 认证相关

#### 用户注册
```
POST /api/v1/auth/register
```

**请求体**:
```json
{
  "email": "user@example.com",
  "password": "Password123"
}
```

**响应**:
```json
{
  "id": 1,
  "uuid": "usr_xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx",
  "email": "user@example.com",
  "status": "active",
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### 用户登录
```
POST /api/v1/auth/login
```

**请求体** (form-data):
```
username: user@example.com
password: Password123
```

**响应**:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "user": {
    "id": 1,
    "uuid": "usr_xxxxxxxx-xxxx-4xxx-yxxx-xxxxxxxxxxxx",
    "email": "user@example.com",
    "status": "active"
  }
}
```

#### 获取当前用户信息
```
GET /api/v1/auth/me
```

**认证**: JWT Token

### API密钥管理

#### 创建API密钥
```
POST /api/v1/api-keys
```

**认证**: JWT Token

**响应**:
```json
{
  "id": 1,
  "api_key": "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx",
  "key_prefix": "sk-xxxx",
  "created_at": "2024-01-01T00:00:00Z",
  "warning": "请妥善保管此API Key，创建后将无法再次查看"
}
```

#### 获取API密钥列表
```
GET /api/v1/api-keys
```

**认证**: JWT Token

**响应**:
```json
[
  {
    "id": 1,
    "key_prefix": "sk-xxxx...xxxx",
    "is_active": true,
    "created_at": "2024-01-01T00:00:00Z",
    "last_used_at": "2024-01-02T00:00:00Z"
  }
]
```

#### 禁用/启用API密钥
```
PATCH /api/v1/api-keys/{key_id}
```

**认证**: JWT Token

**请求体**:
```json
{
  "is_active": false
}
```

#### 重置API密钥
```
POST /api/v1/api-keys/{key_id}/reset
```

**认证**: JWT Token

**响应**: 同创建API密钥

#### 删除API密钥
```
DELETE /api/v1/api-keys/{key_id}
```

**认证**: JWT Token

### 作业管理

#### 创建作业
```
POST /api/v1/jobs
```

**认证**: API Key

**请求体**:
```json
{
  "model_name": "VEO 3.1",
  "model_type": "video",
  "model_spec": "normal",
  "resolution": "1080p",
  "prompt": "A beautiful sunset",
  "duration": 10,
  "task_uuid": "client-task-uuid-123"
}
```

**响应**:
```json
{
  "id": 1,
  "job_id": "veo31_normal_1080p_10s_a1b2c3",
  "task_uuid": "client-task-uuid-123",
  "model_name": "VEO 3.1",
  "model_type": "video",
  "model_spec": "normal",
  "resolution": "1080p",
  "status": "queued",
  "charge_credits": 0,
  "created_at": "2024-01-01T00:00:00Z"
}
```

#### 查询作业状态
```
GET /api/v1/jobs/{job_id}
```

**认证**: API Key

**响应**:
```json
{
  "id": 1,
  "job_id": "veo31_normal_1080p_10s_a1b2c3",
  "status": "succeeded",
  "result_url": "https://cdn.example.com/results/video.mp4",
  "usage": {
    "seconds": 10
  },
  "charge_credits": 400,
  "created_at": "2024-01-01T00:00:00Z",
  "completed_at": "2024-01-01T00:00:30Z"
}
```

**作业状态**:
- `queued`: 排队中
- `running`: 执行中
- `succeeded`: 成功
- `failed`: 失败

#### 作业列表
```
GET /api/v1/jobs?page=1&page_size=20&model_name=VEO 3.1&status=succeeded
```

**认证**: API Key

**查询参数**:
- `page`: 页码（默认1）
- `page_size`: 每页数量（默认20，最大100）
- `model_name`: 模型名称（可选）
- `status`: 状态（可选）
- `start_date`: 开始时间（可选）
- `end_date`: 结束时间（可选）

### 积分管理

#### 查询积分余额
```
GET /api/v1/credits/balance
```

**认证**: JWT Token

**响应**:
```json
{
  "total_credits": 5000,
  "test_credits": 500,
  "formal_credits": 4500,
  "test_credits_expires_at": "2024-02-01T00:00:00Z",
  "low_balance_warning": false
}
```

#### 查询积分交易记录
```
GET /api/v1/credits/transactions?page=1&page_size=30&days=30
```

**认证**: JWT Token

**查询参数**:
- `page`: 页码
- `page_size`: 每页数量
- `days`: 查询最近N天（默认30）

### 模型列表

#### 获取可用模型
```
GET /api/v1/models?model_type=video
```

**查询参数**:
- `model_type`: 模型类型（video/image，可选）

**响应**:
```json
[
  {
    "id": 1,
    "model_name": "VEO 3.1",
    "model_version": "normal",
    "model_type": "video",
    "description_zh": "高质量视频生成",
    "description_en": "High-quality video generation",
    "pricing_config": {
      "720p": 0.30,
      "1080p": 0.40,
      "4K": 0.60
    },
    "sale_price_usd": 0.40,
    "billing_unit": "秒",
    "status": "online"
  }
]
```

## 代码示例

### cURL

```bash
# 创建作业
curl -X POST "https://api.example.com/api/v1/jobs" \
  -H "Authorization: Bearer sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx" \
  -H "Content-Type: application/json" \
  -d '{
    "model_name": "VEO 3.1",
    "model_type": "video",
    "model_spec": "normal",
    "resolution": "1080p",
    "duration": 10
  }'

# 查询作业状态
curl -X GET "https://api.example.com/api/v1/jobs/veo31_normal_1080p_10s_a1b2c3" \
  -H "Authorization: Bearer sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

### Python (requests)

```python
import requests

API_BASE_URL = "https://api.example.com/api/v1"
API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

headers = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json"
}

# 创建作业
response = requests.post(
    f"{API_BASE_URL}/jobs",
    headers=headers,
    json={
        "model_name": "VEO 3.1",
        "model_type": "video",
        "model_spec": "normal",
        "resolution": "1080p",
        "duration": 10
    }
)
job = response.json()
print(f"作业ID: {job['job_id']}")

# 查询作业状态
job_id = job['job_id']
response = requests.get(
    f"{API_BASE_URL}/jobs/{job_id}",
    headers=headers
)
status = response.json()
print(f"状态: {status['status']}")
```

### Python (httpx)

```python
import httpx

API_BASE_URL = "https://api.example.com/api/v1"
API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"

async with httpx.AsyncClient() as client:
    # 创建作业
    response = await client.post(
        f"{API_BASE_URL}/jobs",
        headers={"Authorization": f"Bearer {API_KEY}"},
        json={
            "model_name": "VEO 3.1",
            "model_type": "video",
            "model_spec": "normal",
            "resolution": "1080p",
            "duration": 10
        }
    )
    job = response.json()
    
    # 轮询查询状态
    job_id = job['job_id']
    while True:
        response = await client.get(
            f"{API_BASE_URL}/jobs/{job_id}",
            headers={"Authorization": f"Bearer {API_KEY}"}
        )
        status = response.json()
        if status['status'] in ['succeeded', 'failed']:
            break
        await asyncio.sleep(2)
```

### Java (OkHttp)

```java
import okhttp3.*;
import java.io.IOException;

public class ApiClient {
    private static final String API_BASE_URL = "https://api.example.com/api/v1";
    private static final String API_KEY = "sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx";
    
    private OkHttpClient client = new OkHttpClient();
    
    public void createJob() throws IOException {
        MediaType JSON = MediaType.get("application/json; charset=utf-8");
        String json = "{\"model_name\":\"VEO 3.1\",\"model_type\":\"video\",\"duration\":10}";
        
        RequestBody body = RequestBody.create(json, JSON);
        Request request = new Request.Builder()
            .url(API_BASE_URL + "/jobs")
            .addHeader("Authorization", "Bearer " + API_KEY)
            .post(body)
            .build();
        
        try (Response response = client.newCall(request).execute()) {
            System.out.println(response.body().string());
        }
    }
}
```

## 限流规则

- 默认限流：60 请求/分钟/API Key
- 超过限流时返回 `429 Too Many Requests`
- 响应头包含限流信息：
  - `X-RateLimit-Limit`: 限制数量
  - `X-RateLimit-Remaining`: 剩余数量
  - `X-RateLimit-Reset`: 重置时间（Unix时间戳）

## 前端轮询规范

### 轮询间隔

建议使用指数退避策略：
- 初始间隔：2秒
- 最大间隔：10秒
- 退避策略：2s → 3s → 5s → 8s → 10s

### 停止条件

- 状态为 `succeeded` 或 `failed` 时立即停止
- 超时上限：5分钟（可配置）
- 连续错误时延长间隔

### 示例代码

```javascript
async function pollJobStatus(jobId, apiKey) {
  const maxDuration = 5 * 60 * 1000; // 5分钟
  const startTime = Date.now();
  let interval = 2000; // 初始2秒
  
  while (Date.now() - startTime < maxDuration) {
    const response = await fetch(`/api/v1/jobs/${jobId}`, {
      headers: {
        'Authorization': `Bearer ${apiKey}`
      }
    });
    
    const job = await response.json();
    
    if (job.status === 'succeeded' || job.status === 'failed') {
      return job;
    }
    
    // 指数退避
    await sleep(interval);
    interval = Math.min(interval * 1.5, 10000);
  }
  
  throw new Error('轮询超时');
}
```

