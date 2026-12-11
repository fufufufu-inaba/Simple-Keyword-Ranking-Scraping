# SEO 排名查询工具

基于 Selenium 和 webdriver-manager 的 Google 搜索排名查询脚本，用于检查目标域名在指定关键词搜索结果中的排名位置。

## input.txt 输入格式

第一条非空行必须是以 `http://` 或 `https://` 开头的网址。接下来每行填写一个关键词。需要查询多个网站时，另起一行写下一个网址，再写它的关键词。空行会被忽略。

```text
https://www.example.com/
film faced plywood wholesale
waterproof film faced plywood

https://example.org/
custom film faced plywood
```

**每次运行前，请手动清空 `output.txt`。** 程序会把新结果追加到文件末尾，旧结果留在里面会和本次结果混在一起。

**如果出现人机验证，通过后，在命令行窗口中输入回车即可继续查询**

## 环境要求

| 依赖项 | 版本要求 | 说明 |
|--------|----------|------|
| Python | >= 3.8 | 推荐 3.10+ |
| Chrome 浏览器 | 任意版本 | 脚本会自动匹配对应版本的 ChromeDriver |
| Windows / macOS / Linux | - | 跨平台支持 |

## 快速开始

### 1. 克隆或下载项目

将以下文件放置在同一目录下：
```
关键词排名爬取/
├── seo_rank_checker.py    # 主脚本
├── start.bat              # Windows 双击启动
├── input.txt              # 网址和关键词输入文件
├── requirements.txt       # Python 依赖
└── README.md              # 说明文档
```

### 2. 创建虚拟环境（推荐）

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. 安装依赖

```bash
pip install -r requirements.txt
```

### 4. 运行脚本

Windows 可双击 `start.bat`。也可以在项目目录中运行：

```bash
python seo_rank_checker.py
```

程序会从 `input.txt` 读取网址和关键词。启动时输入每个关键词最多搜索的页数，例如：
```
请输入最多搜索到第几页（如 5）: 3
```

## 输出结果

程序按每页 10 个名额计算排名。即使第一页只有 8 条结果，第二页第一条仍排第 11 名。每个关键词记录目标域名首次出现的名次，未找到时记为 `Null`。

结果在 `output.txt` 中按网址分组。程序启动后先打开 Google 的 `/ncr` 入口。每组保留输入中的完整网址，匹配排名时读取搜索结果里显示的网址并比较根域名。程序也会检查整页源码来辅助排查漏识别，只有定位到具体搜索结果才会写入名次。例如：

```
https://www.example.com/
film faced plywood wholesale 第11名
waterproof film faced plywood Null

https://example.org/
custom film faced plywood 第3名
```

## 功能特性

- **自动驱动管理**：使用 webdriver-manager 自动下载并匹配 Chrome 浏览器版本
- **无痕模式**：启用 Chrome Incognito 模式
- **反爬虫优化**：设置真实 User-Agent，隐藏 webdriver 特征
- **人工验证支持**：检测到验证码时暂停，等待人工处理
- **随机延迟**：3-5 秒随机延迟，模拟真人行为
- **异常处理**：单个关键词失败不影响整体运行
- **实时保存**：每次结果立即写入文件

## 更换环境注意事项

### ✅ 脚本已具备良好的跨环境兼容性

1. **ChromeDriver 自动匹配**
   - 使用 `webdriver-manager` 自动检测 Chrome 版本并下载对应驱动
   - 无需手动配置驱动路径

2. **跨平台支持**
   - Windows、macOS、Linux 均可运行
   - 只需确保系统已安装 Chrome 浏览器

3. **依赖隔离**
   - 使用 `requirements.txt` 确保依赖版本一致

### ⚠️ 新环境部署检查清单

- [ ] Python 3.8+ 已安装
- [ ] Chrome 浏览器已安装（任意版本）
- [ ] 已执行 `pip install -r requirements.txt`
- [ ] `input.txt` 文件存在且包含关键词
- [ ] 网络可访问 Google 搜索（可能需要代理）

### 🔧 代理设置（如需要）

如果需要使用代理，可在 `create_driver()` 函数中添加：

```python
chrome_options.add_argument('--proxy-server=http://127.0.0.1:7890')
```

## 常见问题

### Q: 提示找不到 Chrome 浏览器？

确保 Chrome 已正确安装。如果安装在非标准路径，需要指定浏览器路径：

```python
from selenium.webdriver.chrome.options import Options
chrome_options.binary_location = "C:/path/to/chrome.exe"
```

### Q: 频繁触发验证码？

- 增加延迟时间（修改 `random.uniform(3, 5)` 为更大的值）
- 减少连续搜索的关键词数量
- 手动完成验证后继续

### Q: 如何修改搜索页数？

启动时输入大于 0 的阿拉伯数字整数。输入 `3` 时，每个关键词最多查到第 3 页，找到目标域名后会提前结束该关键词的搜索。

## 更新记录

### 2026 年 12 月

- 输出从页码改为具体名次，每页预留 10 个名额，未找到名次时输出 `Null`。
- 启动时可输入每个关键词的最大搜索页数，新增 Windows 双击启动脚本 `start.bat`。
- `input.txt` 支持单个或多个网址分组，`output.txt` 按输入网址分组写入结果。
- Chrome 启动后先打开 Google 的 `/ncr` 入口。搜索结果优先使用可见网址，按根域名匹配。

### 2026 年 6 月

- 发布正式版，统一终端和结果文件的页码显示，调整未找到和搜索失败时的提示，更新输入输出示例。

### 2026 年 4 月

- 初版提交，支持输入目标域名、批量读取关键词、逐页查询 Google，并实时保存找到的页码。

## 许可证

MIT License

## 排名说明与交叉验证

程序记录的是运行当时、当前搜索环境下的名次。之后手动搜索同一个关键词，结果也可能不同。搜索时间、地区、语言、设备和个性化设置都可能影响 Google 的结果排序。[Google 搜索帮助](https://support.google.com/websearch/answer/12412910?hl=zh-Hans)

建议对重点关键词做交叉验证。先用相同的关键词、地区和语言设置，在 Chrome 无痕窗口手动复查，再换一个时间复测。如果可以访问该网站的 Google Search Console，也可按关键词、国家或地区、设备筛选数据，参考一段时间内的平均排名。[Search Console 成效报告](https://support.google.com/webmasters/answer/7576553?hl=zh-Hans)
