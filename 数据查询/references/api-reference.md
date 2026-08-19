# Berserker Adhoc V2 API Reference

## 目录

- [认证](#认证)
- [提交查询](#提交查询)
- [查询状态](#查询状态)
- [获取结果](#获取结果)
- [取消查询](#取消查询)
- [引擎类型](#引擎类型)
- [状态码](#状态码)

## 认证

所有请求需要两个 Header：

| Header | 说明 |
|--------|------|
| `Adhoc-Username` | 用户名 |
| `Adhoc-Token` | API Token |

配置文件 `adhoc-config.json` 格式：

```json
{
  "username": "your_username",
  "token": "adhoc_your_token",
  "baseUrl": "https://berserker.bilibili.co"
}
```

## 提交查询

```
POST /api/adhoc/outer/v2/sql/execute
Content-Type: application/json

{
  "sqlCommand": "SELECT * FROM table LIMIT 10",
  "engineType": 15
}
```

响应：

```json
{
  "code": 200,
  "data": {
    "queryId": 108990993
  }
}
```

## 查询状态

```
GET /api/adhoc/outer/v2/sql/status/{queryId}
```

响应（data 直接是状态值整数）：

```json
{
  "code": 200,
  "msg": "OK",
  "data": 1
}
```

## 获取结果

```
GET /api/adhoc/outer/v2/sql/result/{queryId}
```

返回查询结果的 JSON 数据。

## 取消查询

```
POST /api/adhoc/outer/v2/sql/cancel/{queryId}
```

## 引擎类型

| engineType | 名称 | 适用场景 |
|-----------|------|---------|
| 12 | Spark | 大数据量、复杂查询 |
| 15 | Presto | 快速查询（默认） |
| 19 | Auto | 自动选择 |

## 状态码

### HTTP 响应 code

| code | 含义 |
|------|------|
| 200 | 请求成功 |
| 其他 | 请求失败，msg 字段包含错误信息 |

### 查询状态 data.status

| status | 含义 |
|--------|------|
| 1 | SUCCESS - 查询完成 |
| 2 | FAILED - 查询失败 |
| 3 | RUNNING - 执行中 |
| 4 | QUEUED - 排队中 |
