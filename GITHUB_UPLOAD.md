# GitHub 上传指南

本指南将帮助你将项目上传到 GitHub。

## 步骤 1：安装 Git

### Windows 系统
1. 访问 [Git 官网](https://git-scm.com/download/win)
2. 下载并安装 Git for Windows
3. 安装过程中保持默认选项即可
4. 安装完成后，打开命令提示符或 PowerShell 验证：
   ```bash
   git --version
   ```

### macOS 系统
1. 打开终端
2. 运行命令：
   ```bash
   xcode-select --install
   ```
   或访问 [Git 官网](https://git-scm.com/download/mac) 下载安装包

### Linux 系统
```bash
# Ubuntu/Debian
sudo apt install git

# CentOS/RHEL
sudo yum install git
```

## 步骤 2：创建 GitHub 仓库

1. 登录 [GitHub](https://github.com)
2. 点击右上角的「+」号，选择「New repository」
3. 填写仓库信息：
   - Repository name: 例如 `seo-rank-checker`
   - Description: 简要描述项目
   - 选择「Public」或「Private」
   - 不要勾选「Initialize this repository with a README」
4. 点击「Create repository」

## 步骤 3：初始化本地仓库

在项目目录下打开命令行：

```bash
# 初始化 Git 仓库
git init

# 查看当前状态
git status

# 创建 .gitignore 文件（可选但推荐）
echo "# Python
__pycache__/
*.pyc

# Virtual Environment
venv/
env/

# Output files
output.txt

# IDE
.vscode/
.idea/" > .gitignore

# 添加所有文件
git add .

# 查看状态确认
git status

# 第一次提交
git commit -m "Initial commit: SEO rank checker project"
```

## 步骤 4：连接远程仓库

复制 GitHub 仓库的 HTTPS 或 SSH 地址，然后：

```bash
# 替换为你的 GitHub 仓库地址
git remote add origin https://github.com/your-username/seo-rank-checker.git

# 查看远程仓库信息
git remote -v
```

## 步骤 5：推送代码到 GitHub

```bash
# 推送到远程仓库的 main 分支
git push -u origin main
```

如果是第一次推送，会提示输入 GitHub 用户名和密码。

## 步骤 6：验证上传

访问你的 GitHub 仓库页面，确认代码已成功上传。

## 后续更新

当你修改代码后：

```bash
# 查看修改
git status

# 添加修改
git add .

# 提交
git commit -m "Update: 描述你的修改"

# 推送
git push
```

## 常见问题

### Q: 推送时提示权限错误
- 确保你有权限访问该仓库
- 检查 GitHub 用户名和密码是否正确
- 考虑使用 SSH 密钥认证

### Q: 推送失败，提示远程仓库有新内容
- 先拉取远程更改：
  ```bash
  git pull --rebase origin main
  ```
- 然后再推送：
  ```bash
  git push
  ```

### Q: 如何使用 SSH 连接（推荐）
1. 生成 SSH 密钥：
   ```bash
   ssh-keygen -t rsa -b 4096 -C "your-email@example.com"
   ```
2. 复制公钥到剪贴板：
   - Windows: `clip < ~/.ssh/id_rsa.pub`
   - macOS: `pbcopy < ~/.ssh/id_rsa.pub`
   - Linux: `cat ~/.ssh/id_rsa.pub`
3. 在 GitHub 上添加 SSH 密钥：
   - 点击头像 → Settings → SSH and GPG keys → New SSH key
   - 粘贴公钥，保存
4. 使用 SSH 地址：
   ```bash
   git remote set-url origin git@github.com:your-username/seo-rank-checker.git
   ```
