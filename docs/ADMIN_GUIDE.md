# MediClaw 管理员操作手册

## 常用操作

### 1. 上传新资料
将PDF/PPT放入对应学科的 `医学书/` 文件夹：
```
<PROJECT_ROOT>/医学书\[学科名称]\
```

### 2. 触发编译（生成Summary）
在OpenClaw中执行：
```
请编译内科学第3章（呼吸系统）
```
OpenClaw会：
1. 读取PDF对应页码范围
2. 读取相关PPT
3. 调用KimiCode生成Summary
4. 保存到 `学科复习/内科学/summaries/03_呼吸系统.md`

### 3. 审核Summary
打开生成的Markdown文件，检查：
- [ ] 医学内容准确
- [ ] 来源标注完整
- [ ] 格式符合模板

审核通过后，在 `config.json` 中标记：
```json
"chapters": [
  {
    "name": "呼吸系统",
    "file": "03_呼吸系统.md",
    "reviewed": true,
    "reviewed_by": "管理员",
    "reviewed_at": "2026-04-16"
  }
]
```

### 4. 查看跨科关联
生成的关联表保存在：
```
<PROJECT_ROOT>/学科复习\links\
```

例如 `慢阻肺.json`：
```json
{
  "disease": "慢阻肺",
  "related": [
    { "subject": "内科学", "chapter": "呼吸系统", "concept": "慢性阻塞性肺疾病" },
    { "subject": "外科学", "chapter": "胸部损伤", "concept": "肺不张" }
  ]
}
```

### 5. 监控查询日志
（待实现）查询记录将保存在：
```
<PROJECT_ROOT>/学科复习\logs\queries.log
```

## 故障排查

### Qwen3无响应
1. 检查Ollama运行：`ollama list`
2. 检查模型是否存在：`ollama list | findstr qwen3`
3. 手动测试：`ollama run qwen3:8b`

### KimiCode用量超限
1. 查看OpenClaw设置中的用量
2. 等待5小时重置
3. 或切换为手动模式（不自动编译）

### PDF解析错误
1. 检查PDF是否加密
2. 尝试用 `paddleocr-doc-parsing` 重新解析
3. 关键章节可人工校对

## 联系
有问题随时在OpenClaw中提问。
