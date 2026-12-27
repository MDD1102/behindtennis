# Behind Tennis

网球数据信息图网站：<https://behindtennis.com>。静态单页，GitHub Pages 从 `main` 分支的 `/docs` 发布。

## 文档
- [网站上线方案](notes/上线.md)
- [方案与路线图](notes/方案.md)
- [制作规范](notes/规范.md)
- [数据来源与授权](notes/数据来源与授权.md)
- [选题库](notes/选题库.csv) · [发布台账](notes/发布台账.csv)

## 结构
```
bt/             数据读取、指标口径、图表
topics/<编号>/  每个选题：topic.py 与生成的 result.csv
data/curated/   自建表（译名）
data/raw/       数据快照，不入库
docs/           网站（GitHub Pages 发布目录，生成物）
checks/         发布前自动检查
build.py        一条命令生成结果表与网站；export.js 导出图片到 out/
```

## 更新
```bash
git clone https://github.com/Aneeshers/tennis-sackmann-archive.git data/raw/tennis-sackmann-archive && git -C data/raw/tennis-sackmann-archive checkout -q 8373358
```

```bash
python3 build.py --export   # Python 3.10+；导出图片需要 Node 与 Playwright
```

```bash
python3 checks/check.py
```

新增选题：建 `topics/009-名称/topic.py`，提供 `META` 和 `build()`。网页样式改 `template.html`。当前快照：存档提交 `8373358`。

## 授权

数据来自 Jeff Sackmann / Tennis Abstract，CC BY-NC-SA 4.0：署名、非商业、相同方式共享。原始 CSV 不入库。挂广告、赞助或产品导流之前，须先解决数据授权。

## 域名解析（Porkbun → DNS）

先按[上线方案](notes/上线.md)开启 Pages 并保存自定义域名，再改 DNS。删掉默认的停放记录（`ALIAS`、通配 `CNAME`），添加：

| 类型 | Host | 值 |
| --- | --- | --- |
| A | 留空 | 185.199.108.153 |
| A | 留空 | 185.199.109.153 |
| A | 留空 | 185.199.110.153 |
| A | 留空 | 185.199.111.153 |
| CNAME | www | `mdd1102.github.io` |
