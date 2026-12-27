# Behind Tennis

网球数据信息图网站：<https://behindtennis.com>。静态单页，GitHub Pages 从 `main` 分支的 `/docs` 发布。

## 更新

```bash
git clone --depth 1 https://github.com/Aneeshers/tennis-sackmann-archive.git ../tennis-sackmann-archive
python3 build.py ../tennis-sackmann-archive   # 需要 Python 3.10+
```

`docs/index.html` 是生成物，改 `build.py` 或 `template.html`。当前数据快照：存档提交 `8373358`。

## 授权

数据来自 Jeff Sackmann / Tennis Abstract，CC BY-NC-SA 4.0：署名、非商业、相同方式共享。原始 CSV 不入库。挂广告、赞助或产品导流之前，须先解决数据授权。

## 域名解析（Porkbun → DNS）

删掉默认的停放记录（`ALIAS`、通配 `CNAME`），添加：

| 类型 | Host | 值 |
| --- | --- | --- |
| A | 留空 | 185.199.108.153 |
| A | 留空 | 185.199.109.153 |
| A | 留空 | 185.199.110.153 |
| A | 留空 | 185.199.111.153 |
| CNAME | www | `<GitHub 用户名>.github.io` |
