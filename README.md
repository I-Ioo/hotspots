# 每日全部热点简报（GitHub Actions 免费定时脚本）

每天北京时间早上 7 点，自动抓取全部热点生成 Markdown 简报提交回仓库。
简报置顶「🔥 今日潮流热榜」（当下最热）与「🌍 全球潮流热搜」，
下面分栏目：社会、生活、健康、美食、天气、节日民俗、娱乐。紧跟潮流，选题先看热榜。不绑卡、不花钱，公开仓库 Actions 免费不限分钟数。

## 仓库里有什么

- `fetch_hotspots.py` —— 抓取脚本（只用 Python 标准库，数据源是 Google News + Google Trends 公开 RSS）
- `.github/workflows/daily.yml` —— 定时任务配置（每天北京时间 7 点自动跑，也可手动触发）
- `briefs/` —— 生成的简报放这里，`latest.md` 永远是最新一份，另有按日期存档

## 使用步骤（照着做，约 5 分钟）

### 1. 建仓库
1. 登录 GitHub（用户名 l-loo），点右上角 **+** → **New repository**
2. Repository name 填 `hotspot-daily`（名字随意）
3. 选 **Public**（公开仓库 Actions 免费不限时；选 Private 每月也有 2000 分钟免费，这个脚本每天只跑约 1 分钟，也够用）
4. 点 **Create repository**

### 2. 上传文件
1. 在新仓库页面点 **uploading an existing file**（或 Add file → Upload files）
2. 把本压缩包解压后，将里面的全部文件和文件夹拖进去上传
   - 注意：`.github` 文件夹也要一起上传，它是定时任务的关键，别漏
   - 如果网页拖拽漏了 `.github`，可以改用 GitHub Desktop 或 git 命令行推送整个文件夹
3. 点 **Commit changes**

### 3. 启用 Actions
1. 点仓库顶部的 **Actions** 标签
2. 如果提示需要启用，点 **I understand my workflows, go ahead and enable them**

### 4. 手动试跑一次
1. Actions 页面左侧点 **每日热点简报**
2. 右侧点 **Run workflow** → 绿色按钮 **Run workflow**
3. 等约 1 分钟，出现绿色对勾就是成功
4. 回到仓库首页，打开 `briefs/latest.md` 就能看到今天的简报

之后不用管它，每天北京时间 7 点左右自动生成新简报
（GitHub 定时任务偶尔会延迟几分钟到几十分钟，属正常现象）。

## 想改关键词？

打开 `fetch_hotspots.py`，改最上面的 `CATEGORIES` 字典即可，
比如加一行 `"科技": "科技新闻"`，保存提交后第二天就按新栏目抓。
潮流热榜条数改 `MAX_TRENDS`，每栏目条数改 `MAX_PER_CATEGORY`。

## 注意事项

- 公开仓库的定时任务如果仓库 60 天没有任何活动会被 GitHub 自动停用，
  但这个脚本每天都会提交简报，仓库一直有活动，不会触发。
- 简报只是选题线索，写稿前请核实日期和事实，不要直接照抄标题当结论。
- 数据源为公开 RSS，不爬违规站点、不需要任何账号密钥。
