# QQ群年度总结
## 一、简介
一个数据分析由Claude编写，前端呈现由哈基米编写的QQ群聊记录年度总结项目
## 二、步骤
### 1、准备数据
使用项目`https://github.com/CoTecho/QQNT-Database-Export-Tool`导出json数据

### 2、数据清洗
`data.base_wash.filter_messages_2025`用于将本年度的信息整理出来，并将@从信息中剔除

除了上面的数据之外，还要准备一个被@字典
```json
[
    {
        "name": "被At昵称",
        "qqNum": 1111111//QQ号
    }
]
```

### 3、数据分析