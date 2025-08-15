# 文件管理 MCP 服务器

强大的文件和文件夹操作工具，提供完整的文件系统管理功能。

## 功能特性

### 基础操作
- 创建/删除文件夹
- 复制/移动文件
- 文件搜索和过滤
- 获取详细文件信息

### 高级功能
- 文件压缩和解压
- 目录同步
- 文件哈希计算
- 目录大小统计

### 安全特性
- 路径验证
- 权限检查
- 错误处理

## 安装依赖

```bash
pip install mcp pydantic
```

## 配置方式

### 1. Claude Desktop 配置
在 `claude_desktop_config.json` 中添加：

```json
{
  "mcpServers": {
    "file-manager": {
      "command": "python",
      "args": ["E:\\mcp\\file-manager-mcp\\server.py"],
      "env": {}
    }
  }
}
```

### 2. 命令行使用
```bash
python server.py
```

## 可用工具

### create_directory
创建新目录
```json
{
  "path": "新目录路径",
  "parents": true
}
```

### delete_file
删除文件或目录
```json
{
  "path": "文件路径",
  "recursive": false
}
```

### copy_file
复制文件或目录
```json
{
  "source": "源路径", 
  "destination": "目标路径",
  "preserve_metadata": true
}
```

### move_file
移动或重命名文件
```json
{
  "source": "源路径",
  "destination": "目标路径"
}
```

### search_files
搜索文件和目录
```json
{
  "pattern": "*.py",
  "directory": ".",
  "include_hidden": false,
  "file_type": "all"
}
```

### get_file_info
获取文件详细信息
```json
{
  "path": "文件路径",
  "include_hash": false
}
```

### compress_files
压缩文件和目录
```json
{
  "files": ["file1.txt", "dir1"],
  "output": "archive.zip",
  "format": "zip"
}
```

### extract_archive
解压缩文件
```json
{
  "archive": "archive.zip",
  "destination": "."
}
```

### calculate_directory_size
计算目录大小
```json
{
  "path": "目录路径",
  "include_subdirs": true
}
```

### sync_directories
同步两个目录
```json
{
  "source": "源目录",
  "destination": "目标目录", 
  "delete_extra": false
}
```

## 对话案例

### 案例1：文件搜索
**用户**: "帮我找到所有的Python文件"
**Claude**: 我来帮你搜索Python文件。
*调用search_files工具*
```json
{
  "pattern": "*.py",
  "directory": ".",
  "file_type": "files"
}
```
**结果**: 找到25个Python文件，包括详细的文件信息和路径。

### 案例2：目录备份
**用户**: "请把项目文件夹备份到backup目录"
**Claude**: 我来为你创建项目备份。
*先调用copy_file工具*
```json
{
  "source": "./project",
  "destination": "./backup/project_backup",
  "preserve_metadata": true
}
```
**结果**: 成功备份了整个项目文件夹，保留了所有元数据。

### 案例3：清理临时文件
**用户**: "删除所有临时文件"
**Claude**: 我来搜索并删除临时文件。
*先搜索临时文件*
```json
{
  "pattern": "*.tmp",
  "directory": ".",
  "include_hidden": true
}
```
*然后逐个删除找到的文件*

### 案例4：压缩项目
**用户**: "把src目录压缩成一个zip文件"
**Claude**: 我来压缩src目录。
```json
{
  "files": ["src"],
  "output": "src_backup.zip",
  "format": "zip"
}
```
**结果**: 成功创建了src_backup.zip压缩文件。

### 案例5：目录统计
**用户**: "分析一下这个项目的文件大小分布"
**Claude**: 我来分析项目的文件大小分布。
```json
{
  "path": ".",
  "include_subdirs": true
}
```
**结果**: 显示总大小、文件数量和各子目录的详细统计信息。

## API 接口

### Resources
- `file://current-directory` - 当前目录信息
- `file://system-info` - 文件系统信息

### Tools 参数说明

所有工具都返回标准的JSON格式响应，包含操作状态和详细信息。

### 错误处理

服务器提供完善的错误处理机制：
- 路径不存在
- 权限不足
- 磁盘空间不足
- 文件被占用

## 扩展功能

可以通过修改server.py添加更多功能：
- 文件监控
- 批量重命名
- 重复文件检测
- 文件加密/解密