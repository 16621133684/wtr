#!/usr/bin/env python3
"""
文件管理MCP服务器
提供强大的文件和文件夹操作功能，支持搜索、压缩、加密等高级功能
"""

import json
import os
import shutil
import zipfile
import tarfile
import hashlib
import mimetypes
import fnmatch
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Union
from datetime import datetime

from mcp.server.fastmcp import FastMCP

# Create MCP server
mcp = FastMCP("file-manager")

def get_file_hash(file_path: str) -> str:
    """计算文件MD5哈希"""
    hash_md5 = hashlib.md5()
    with open(file_path, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            hash_md5.update(chunk)
    return hash_md5.hexdigest()

def format_size(size: int) -> str:
    """格式化文件大小"""
    for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
        if size < 1024.0:
            return f"{size:.1f} {unit}"
        size /= 1024.0
    return f"{size:.1f} PB"

@mcp.tool()
def create_directory(path: str, parents: bool = True) -> str:
    """创建新目录"""
    try:
        Path(path).mkdir(parents=parents, exist_ok=True)
        return f"成功创建目录: {path}"
    except Exception as e:
        return f"创建目录时出错: {str(e)}"

@mcp.tool()
def delete_file(path: str, recursive: bool = False) -> str:
    """删除文件或目录"""
    try:
        if os.path.isfile(path):
            os.remove(path)
            return f"成功删除文件: {path}"
        elif os.path.isdir(path):
            if recursive:
                shutil.rmtree(path)
                return f"成功递归删除目录: {path}"
            else:
                os.rmdir(path)
                return f"成功删除空目录: {path}"
        else:
            return f"路径不存在: {path}"
    except Exception as e:
        return f"删除文件时出错: {str(e)}"

@mcp.tool()
def copy_file(source: str, destination: str, preserve_metadata: bool = True) -> str:
    """复制文件或目录"""
    try:
        if os.path.isfile(source):
            if preserve_metadata:
                shutil.copy2(source, destination)
            else:
                shutil.copy(source, destination)
        elif os.path.isdir(source):
            shutil.copytree(source, destination)
        
        return f"成功复制 {source} 到 {destination}"
    except Exception as e:
        return f"复制文件时出错: {str(e)}"

@mcp.tool()
def move_file(source: str, destination: str) -> str:
    """移动或重命名文件/目录"""
    try:
        shutil.move(source, destination)
        return f"成功移动 {source} 到 {destination}"
    except Exception as e:
        return f"移动文件时出错: {str(e)}"

@mcp.tool()
def search_files(pattern: str, directory: str = ".", include_hidden: bool = False, file_type: str = "all") -> str:
    """搜索文件和目录"""
    try:
        start_time = time.time()
        results = []
        
        for root, dirs, files in os.walk(directory):
            # 过滤隐藏目录
            if not include_hidden:
                dirs[:] = [d for d in dirs if not d.startswith('.')]
            
            # 搜索文件
            if file_type in ["all", "files"]:
                for file in files:
                    if include_hidden or not file.startswith('.'):
                        if fnmatch.fnmatch(file, pattern):
                            file_path = os.path.join(root, file)
                            stat = os.stat(file_path)
                            results.append({
                                "name": file,
                                "path": file_path,
                                "size": stat.st_size,
                                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                                "is_directory": False,
                                "mime_type": mimetypes.guess_type(file_path)[0],
                                "permissions": oct(stat.st_mode)[-3:],
                            })
            
            # 搜索目录
            if file_type in ["all", "directories"]:
                for dir_name in dirs:
                    if include_hidden or not dir_name.startswith('.'):
                        if fnmatch.fnmatch(dir_name, pattern):
                            dir_path = os.path.join(root, dir_name)
                            stat = os.stat(dir_path)
                            results.append({
                                "name": dir_name,
                                "path": dir_path,
                                "size": 0,
                                "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                                "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                                "is_directory": True,
                                "permissions": oct(stat.st_mode)[-3:],
                            })
        
        search_time = time.time() - start_time
        search_result = {
            "files": results,
            "total_count": len(results),
            "search_time": search_time
        }
        
        return f"搜索完成，找到 {len(results)} 个结果\n\n{json.dumps(search_result, indent=2, ensure_ascii=False)}"
    except Exception as e:
        return f"搜索文件时出错: {str(e)}"

@mcp.tool()
def get_file_info(path: str, include_hash: bool = False) -> str:
    """获取文件详细信息"""
    try:
        if not os.path.exists(path):
            return f"路径不存在: {path}"
        
        stat = os.stat(path)
        info = {
            "name": os.path.basename(path),
            "path": path,
            "size": stat.st_size,
            "created": datetime.fromtimestamp(stat.st_ctime).isoformat(),
            "modified": datetime.fromtimestamp(stat.st_mtime).isoformat(),
            "is_directory": os.path.isdir(path),
            "mime_type": mimetypes.guess_type(path)[0] if os.path.isfile(path) else None,
            "permissions": oct(stat.st_mode)[-3:],
        }
        
        if include_hash and os.path.isfile(path):
            info["hash_md5"] = get_file_hash(path)
        
        result = {
            "file_info": info,
            "formatted_size": format_size(stat.st_size),
        }
        
        return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        return f"获取文件信息时出错: {str(e)}"

@mcp.tool()
def compress_files(files: List[str], output: str, format: str = "zip") -> str:
    """压缩文件和目录"""
    try:
        if format == "zip":
            with zipfile.ZipFile(output, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file_path in files:
                    if os.path.isfile(file_path):
                        zipf.write(file_path, os.path.basename(file_path))
                    elif os.path.isdir(file_path):
                        for root, dirs, file_list in os.walk(file_path):
                            for file in file_list:
                                file_full_path = os.path.join(root, file)
                                arcname = os.path.relpath(file_full_path, os.path.dirname(file_path))
                                zipf.write(file_full_path, arcname)
        
        elif format in ["tar", "tar.gz"]:
            mode = "w:gz" if format == "tar.gz" else "w"
            with tarfile.open(output, mode) as tar:
                for file_path in files:
                    tar.add(file_path, arcname=os.path.basename(file_path))
        
        return f"成功创建压缩文件: {output}"
    except Exception as e:
        return f"压缩文件时出错: {str(e)}"

@mcp.tool()
def extract_archive(archive: str, destination: str = ".") -> str:
    """解压缩文件"""
    try:
        if archive.endswith('.zip'):
            with zipfile.ZipFile(archive, 'r') as zipf:
                zipf.extractall(destination)
        elif archive.endswith(('.tar', '.tar.gz', '.tgz')):
            with tarfile.open(archive, 'r:*') as tar:
                tar.extractall(destination)
        else:
            return f"不支持的压缩格式: {archive}"
        
        return f"成功解压 {archive} 到 {destination}"
    except Exception as e:
        return f"解压文件时出错: {str(e)}"

@mcp.tool()
def calculate_directory_size(path: str, include_subdirs: bool = True) -> str:
    """计算目录大小"""
    try:
        if not os.path.isdir(path):
            return f"路径不是目录: {path}"
        
        total_size = 0
        file_count = 0
        dir_count = 0
        subdir_info = {}
        
        for root, dirs, files in os.walk(path):
            dir_count += len(dirs)
            for file in files:
                file_path = os.path.join(root, file)
                if os.path.exists(file_path):
                    file_size = os.path.getsize(file_path)
                    total_size += file_size
                    file_count += 1
                    
                    if include_subdirs:
                        rel_dir = os.path.relpath(root, path)
                        if rel_dir not in subdir_info:
                            subdir_info[rel_dir] = {"size": 0, "files": 0}
                        subdir_info[rel_dir]["size"] += file_size
                        subdir_info[rel_dir]["files"] += 1
        
        result = {
            "path": path,
            "total_size": total_size,
            "formatted_size": format_size(total_size),
            "file_count": file_count,
            "directory_count": dir_count,
        }
        
        if include_subdirs and subdir_info:
            result["subdirectories"] = {
                k: {
                    "size": v["size"],
                    "formatted_size": format_size(v["size"]),
                    "files": v["files"]
                }
                for k, v in sorted(subdir_info.items(), key=lambda x: x[1]["size"], reverse=True)
            }
        
        return json.dumps(result, indent=2, ensure_ascii=False)
    except Exception as e:
        return f"计算目录大小时出错: {str(e)}"

@mcp.tool()
def sync_directories(source: str, destination: str, delete_extra: bool = False) -> str:
    """同步两个目录"""
    try:
        if not os.path.isdir(source):
            return f"源目录不存在: {source}"
        
        # 创建目标目录
        os.makedirs(destination, exist_ok=True)
        
        copied_files = []
        updated_files = []
        deleted_files = []
        
        # 复制或更新文件
        for root, dirs, files in os.walk(source):
            rel_dir = os.path.relpath(root, source)
            dest_dir = os.path.join(destination, rel_dir) if rel_dir != '.' else destination
            
            os.makedirs(dest_dir, exist_ok=True)
            
            for file in files:
                src_file = os.path.join(root, file)
                dest_file = os.path.join(dest_dir, file)
                
                if not os.path.exists(dest_file):
                    shutil.copy2(src_file, dest_file)
                    copied_files.append(dest_file)
                else:
                    src_stat = os.stat(src_file)
                    dest_stat = os.stat(dest_file)
                    if src_stat.st_mtime > dest_stat.st_mtime:
                        shutil.copy2(src_file, dest_file)
                        updated_files.append(dest_file)
        
        # 删除多余文件
        if delete_extra:
            for root, dirs, files in os.walk(destination):
                rel_dir = os.path.relpath(root, destination)
                src_dir = os.path.join(source, rel_dir) if rel_dir != '.' else source
                
                for file in files:
                    src_file = os.path.join(src_dir, file)
                    dest_file = os.path.join(root, file)
                    
                    if not os.path.exists(src_file):
                        os.remove(dest_file)
                        deleted_files.append(dest_file)
        
        result = {
            "copied_files": len(copied_files),
            "updated_files": len(updated_files),
            "deleted_files": len(deleted_files),
            "details": {
                "copied": copied_files[:10],  # 只显示前10个
                "updated": updated_files[:10],
                "deleted": deleted_files[:10],
            }
        }
        
        return f"同步完成\n\n{json.dumps(result, indent=2, ensure_ascii=False)}"
    except Exception as e:
        return f"同步目录时出错: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="sse")