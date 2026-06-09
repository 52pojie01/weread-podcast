# 🎙️ WeRead Podcast - 微信读书划线转播客

将你的微信读书（WeRead）划线笔记自动转换为播客音频，支持生成 RSS 订阅源，可在任何播客 App 中收听。

## ✨ 功能

- 📖 自动拉取微信读书所有划线和笔记
- 🎙️ 使用 Edge TTS 将笔记转换为高质量中文语音
- 📻 生成标准 RSS 播客订阅源
- 🗂️ 支持按书名、日期、随机组织内容
- 🌐 内置 HTTP 服务器，方便本地订阅
- ⏰ 支持 cron 定时运行，实现自动化

## 📦 安装

```bash
git clone <repo-url>
cd weread-podcast
pip install -e .
```

## 🔑 获取微信读书 Cookie

微信读书的划线 API 需要身份验证。你需要从浏览器中获取 Cookie：

### 方法一：Chrome 浏览器

1. 打开 [微信读书网页版](https://weread.qq.com) 并登录
2. 按 `F12` 打开开发者工具
3. 切换到 **Network（网络）** 标签
4. 在微信读书中点击任意一本书
5. 在网络请求中找到任意一个 `weread.qq.com` 的请求
6. 点击该请求，找到 **Request Headers** 中的 `Cookie` 字段
7. 复制完整的 Cookie 字符串

### 方法二：获取关键 Cookie 值

从上面的 Cookie 字符串中找到以下三个值：

| Cookie 名 | 说明 |
|-----------|------|
| `wr_vid` | 微信读书用户 ID |
| `wr_skey` | 会话密钥 |
| `wr_rt` | 刷新令牌 |

## ⚙️ 配置

```bash
cp config.yaml.example config.yaml
```

编辑 `config.yaml`，填写你的 Cookie 信息：

```yaml
# 方式1: 直接粘贴 Cookie 字符串
cookie_string: "wr_vid=xxx; wr_skey=xxx; wr_rt=xxx"

# 方式2: 分别填写
wr_vid: "你的用户ID"
wr_skey: "你的会话密钥"
wr_rt: "你的刷新令牌"

# 语音选择
voice: "zh-CN-XiaoxiaoNeural"  # 女声，男声用 zh-CN-YunxiNeural

# 组织方式
organize_by: "book"  # book / date / random
```

## 🚀 使用

### 一键运行（推荐）

```bash
weread-podcast run
```

这会自动完成：拉取划线 → 生成脚本 → 转换语音 → 生成 RSS

### 分步运行

```bash
# 1. 仅拉取划线
weread-podcast fetch

# 2. 仅生成音频
weread-podcast generate

# 3. 启动 HTTP 服务器
weread-podcast serve
```

### 订阅播客

启动服务器后，在播客 App 中添加 RSS 地址：

```
http://localhost:8080/feed.xml
```

### 定时任务

添加 cron 任务，每天自动生成：

```bash
crontab -e
# 每天早上 8 点生成
0 8 * * * cd /path/to/weread-podcast && weread-podcast run
```

## 📁 输出结构

```
output/
├── highlights.json    # 划线数据
├── feed.xml           # RSS 订阅源
├── scripts/           # 生成的播客脚本
│   └── 书名.txt
└── audio/             # 音频文件
    └── 书名.mp3
```

## 📝 License

MIT
