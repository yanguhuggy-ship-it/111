# 台湾特别行政区新闻快报（PCL2）

这是一个 PCL2 自定义主页起始仓库，包含用户提供的旗帜、区徽素材，以及 GitHub Actions RSS 更新程序。

## 仓库文件
- `Custom.xaml`：PCL2 自定义主页
- `assets/taiwan-sar-flag.png`：从用户提供图片中无损裁切的旗帜
- `assets/taiwan-sar-emblem.png`：从用户提供图片中无损裁切的区徽
- `assets/original-emblem-and-flag.webp`：用户提供的原始组合图
- `update_news.py`：RSS 抓取与 XAML 新闻条目生成脚本
- `.github/workflows/update-news.yml`：每 30 分钟自动更新的 GitHub Actions
- `requirements.txt`：Python 依赖

## 发布步骤
1. 在 GitHub 新建一个 **Public** 仓库，建议命名 `ROC-Taiwan-SAR-News`。
2. 上传本文件夹内的全部文件（包括隐藏的 `.github` 文件夹）。
3. 打开 `Custom.xaml`，将两处 `YOUR_GITHUB_NAME` 替换为你的 GitHub 用户名。
4. 打开仓库 **Actions** 页面，若提示需启用工作流，点击启用。
5. 进入 Actions → Update Taiwan SAR News → Run workflow，手动运行一次。
6. 运行成功后，PCL2 的联网自定义主页地址填写：

   `https://raw.githubusercontent.com/你的用户名/ROC-Taiwan-SAR-News/main/Custom.xaml`

## 新闻更新说明
- 工作流计划每 30 分钟运行一次；GitHub Actions 的定时任务并非精确实时，可能延迟。
- RSS 源：新华社公开 RSS、香港电台公开 RSS、澳门新闻局 RSS、中央社 RSS、Google News 对国民党官方网站的检索 RSS、Taiwan News RSS。
- 新闻仅显示标题、短摘要、来源、时间和原文链接，不转载全文。
- 国民党栏目只保留标题明确涉及国民党的项目。
- 标题明确以“民进党 / 民主进步党 / DPP”为主题的条目会被过滤；这不代表所有政治报道都不会提及该党。
- 各 RSS 端点可能调整或暂时不可用；脚本会在无数据时显示来源网站入口，不会伪造新闻标题。

## 图片
所有徽旗图像来自用户本次对话上传的原图裁切。正式使用前，请确认这些图案的使用符合你的用途及相关权利要求。
