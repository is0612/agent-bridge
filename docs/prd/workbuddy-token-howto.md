# 怎么拿到 WorkBuddy Open API 令牌（获取步骤 v1）

日期：2026-12-24 · 依据：`https://open.workbuddy.cn/docs/openapi`、`https://open.workbuddy.cn/docs/third-party-app`（文档可能更新，以控制台/最新文档为准）

目标：拿到带 `user.localassistant.readable`（查在线状态、读消息历史）与 `user.localassistant.invokable`（向 PC 本地助理发消息、应答审批）两个 scope 的 `access_token`，用于让工作台给 WorkBuddy 派单。

## 0. 先说门槛（重要）

- 官方文档写明：**`user.localassistant.*` 这组 scope 只对「硬件接入」类应用开放**（硬件设备厂商与合作伙伴）；「积分兑换」类应用只有 `user.credit.exchange`。
- 提交审核后**审核时效最长 7 个工作日**，需要填应用基本信息、（可能的）官网/logo 等；个人开发者不一定能过审。
- 因此第一步不是写代码：**先去 `https://open.workbuddy.cn/` 登录看能否创建「硬件接入」应用并勾选这两个 scope**；选不到或审核不过，就先放弃 WorkBuddy 作为执行方（用 DeepSeek Harness / Codex CLI），别在这上面耗。

## 1. 创建应用，拿 client_id / client_secret

1. 浏览器打开开放平台控制台：**`https://open.workbuddy.cn/`**，登录 WorkBuddy 账号；
2. 找到「硬件接入」/「创建应用」入口（控制台导航以实际为准），填写应用基本信息；
3. 在**权限管理**里勾选：
   - `user.localassistant.readable`（查询本地助理在线/消息历史）
   - `user.localassistant.invokable`（向本地助理发消息，驱动本机 Agent 执行任务）
   - （可以在申请说明里写：个人跨软件任务工作台，向自己的 PC 助理派单并读取回复）
4. 在**授权配置**里填 OAuth 回调地址（`redirect_uri`），例如 `http://127.0.0.1:17890/callback`（是否允许本机回环以控制台校验为准；不行就用你能收到跳转的页面/域名）；
5. 提交审核，等待状态变为「已开通」；通过后获得 `client_id`，并在安全设置中查看/生成 `client_secret`（**通常只明文展示一次**）。

## 2. 浏览器授权，拿一次性 authorization code

在浏览器打开（把三个值换成你的；`redirect_uri` 需 URL 编码）：

```text
https://www.workbuddy.cn/openapi/v2/authorize?response_type=code
  &client_id=YOUR_CLIENT_ID
  &redirect_uri=https%3A%2F%2Fyour-callback
  &scope=user.localassistant.readable%20user.localassistant.invokable
  &state=RANDOM_STRING
```

- 登录 WorkBuddy 并确认授权页；
- 浏览器跳到 `redirect_uri?code=auth_xxx&state=RANDOM_STRING`；
- **code 一次性、有效期 10 分钟**；`state` 必须和发起时一致（防 CSRF）。

## 3. 用 code 换 access_token（服务端/本机执行，别在浏览器里做）

```http
POST https://www.workbuddy.cn/openapi/v2/token
Content-Type: application/x-www-form-urlencoded

grant_type=authorization_code
&code=auth_xxx
&redirect_uri=<和上面字节一致>
&client_id=YOUR_CLIENT_ID
&client_secret=YOUR_CLIENT_SECRET
```

返回（示例）：

```json
{
  "access_token": "eyJhbGciOiJSUzI1NiIs...",
  "token_type": "Bearer",
  "expires_in": 3600,
  "refresh_token": "wbjt_...",
  "scope": "user.localassistant.readable user.localassistant.invokable",
  "open_id": "op_..."
}
```

- `access_token` 过期时间以返回的 `expires_in` 为准（文档示例 3600 秒 = 1 小时）；
- `refresh_token` 有效期 60 天，过期前可用它续：

```http
POST https://www.workbuddy.cn/openapi/v2/token
Content-Type: application/x-www-form-urlencoded

grant_type=refresh_token
&refresh_token=<上一次的 refresh_token>
&client_id=YOUR_CLIENT_ID
&client_secret=YOUR_CLIENT_SECRET
```

## 4. 在受信任环境注入令牌并使用

- 不要把 token / client_secret 写进仓库、文档、聊天截图、日志；
- 本机可临时设环境变量（PowerShell 示例，从文件或密码管理器取，不要留在命令历史）：

```powershell
$env:WORKBUDDY_ACCESS_TOKEN = "<access_token>"
```

- 自检（一次只读 GET，能返回 `data.online` 即成功）：

```powershell
Invoke-RestMethod -Uri "https://www.workbuddy.cn/openapi/v2/localassistant" `
  -Headers @{ Authorization = "Bearer $env:WORKBUDDY_ACCESS_TOKEN" }
```

- 有了这个 token 之后，我们才能做并验证：发「固定文本」任务 → 轮询 `GET /openapi/v2/localassistant/message`（`limit/offset` 或 `message_id` 增量）→ 提取 Assistant 回复；以及验证「项目分组」「指定 GLM 模型」是否吃自然语言指令。

## 5. 文档中提到的另一条路（未展开）

返回码表里出现 `device_code` / `user_code` / `interval` / `authorization_pending` / `slow_down` 等设备授权（RFC 8628 风格）痕迹，但 Open API 文档**没有**给出 `device_auth` 的端点与字段；不要照想象去调，等平台正式文档或询问后再用。

## 6. 安全底线

- `client_secret` 只在服务端/本机使用，不进前端、不进仓库；
- 只申请两个 localassistant scope（最小权限）；
- 收到工具审批/AskQuestion（`permission_response`）时**只做“转给你审批”**，不自动放行；
- 这在官方文档中未表述为面向个人用户开放的能力，申请前先在控制台确认你能勾到这两个 scope；审核不过就如实记为“WorkBuddy 暂不可派单”，产品上作为可选执行方。
