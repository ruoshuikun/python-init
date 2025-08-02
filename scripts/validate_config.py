#!/usr/bin/env python3
"""
配置验证脚本
用法: python validate_config.py [environment]
版本: 2.0.0
"""

import sys
import os
from pathlib import Path
import argparse
import json
from datetime import datetime
from typing import Dict, List, Any, Optional

# 添加项目根目录到 Python 路径
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

# 颜色定义
class Colors:
    RED = '\033[0;31m'
    GREEN = '\033[0;32m'
    YELLOW = '\033[1;33m'
    BLUE = '\033[0;34m'
    PURPLE = '\033[0;35m'
    CYAN = '\033[0;36m'
    NC = '\033[0m'  # No Color

def log_info(message: str) -> None:
    """信息日志"""
    print(f"{Colors.BLUE}[INFO]{Colors.NC} {message}")

def log_success(message: str) -> None:
    """成功日志"""
    print(f"{Colors.GREEN}[SUCCESS]{Colors.NC} {message}")

def log_warning(message: str) -> None:
    """警告日志"""
    print(f"{Colors.YELLOW}[WARNING]{Colors.NC} {message}")

def log_error(message: str) -> None:
    """错误日志"""
    print(f"{Colors.RED}[ERROR]{Colors.NC} {message}")

class ConfigValidator:
    """配置验证器"""
    
    def __init__(self, environment: Optional[str] = None):
        self.environment = environment
        self.config = None
        self.validation_results = {
            'errors': [],
            'warnings': [],
            'info': [],
            'timestamp': datetime.now().isoformat()
        }
    
    def load_environment(self) -> bool:
        """加载指定环境"""
        if not self.environment:
            return True
        
        env_file = f".env.{self.environment}" if self.environment != "local" else ".env.example"
        
        if not os.path.exists(env_file):
            log_error(f"环境配置文件 {env_file} 不存在")
            return False
        
        log_info(f"加载环境配置: {env_file}")
        
        # 临时切换环境变量
        temp_env_file = ".env.temp"
        
        try:
            # 复制环境文件
            os.system(f"cp {env_file} {temp_env_file}")
            
            # 清除现有环境变量
            env_vars_to_clear = []
            with open(temp_env_file, "r") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key = line.split("=", 1)[0].strip()
                        env_vars_to_clear.append(key)
            
            # 清除相关环境变量
            for key in env_vars_to_clear:
                if key in os.environ:
                    del os.environ[key]
            
            # 重新加载环境变量
            with open(temp_env_file, "r") as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith("#") and "=" in line:
                        key, value = line.split("=", 1)
                        os.environ[key.strip()] = value.strip()
            
            return True
        
        except Exception as e:
            log_error(f"加载环境失败: {e}")
            return False
        
        finally:
            # 清理临时文件
            if os.path.exists(temp_env_file):
                os.remove(temp_env_file)
    
    def load_config(self) -> bool:
        """加载配置模块"""
        try:
            # 重新导入配置模块
            if 'config' in sys.modules:
                del sys.modules['config']
            
            from config import config, ConfigError
            self.config = config
            self.ConfigError = ConfigError
            
            log_info("配置模块加载成功")
            return True
        
        except ImportError as e:
            log_error(f"无法导入配置模块: {e}")
            log_info("请确保 config.py 文件存在并且 python-dotenv 已安装")
            return False
        
        except Exception as e:
            log_error(f"配置模块加载失败: {e}")
            return False
    
    def validate_config(self) -> bool:
        """验证配置"""
        if not self.config:
            return False
        
        try:
            # 执行配置验证
            errors = self.config.validate()
            
            if errors:
                self.validation_results['errors'].extend(errors)
                log_error("配置验证失败:")
                for error in errors:
                    print(f"  - {error}")
                return False
            else:
                log_success("基础配置验证通过")
                return True
        
        except Exception as e:
            error_msg = f"验证过程中发生错误: {e}"
            self.validation_results['errors'].append(error_msg)
            log_error(error_msg)
            return False
    
    def check_security(self) -> None:
        """安全检查"""
        log_info("执行安全检查...")
        
        security_issues = []
        
        # 检查默认密码
        if hasattr(self.config, 'DB_PASSWORD') and self.config.DB_PASSWORD in ['password', 'admin', '123456']:
            security_issues.append("数据库使用弱密码")
        
        # 检查默认密钥
        if hasattr(self.config, 'SECRET_KEY') and (
            self.config.SECRET_KEY.startswith('dev-') or
            self.config.SECRET_KEY in ['secret', 'your-secret-key']
        ):
            security_issues.append("SECRET_KEY 使用默认值")
        
        # 检查生产环境的调试模式
        if hasattr(self.config, 'is_production') and self.config.is_production():
            if hasattr(self.config, 'APP_DEBUG') and self.config.APP_DEBUG:
                security_issues.append("生产环境开启了调试模式")
        
        # 检查空密码
        password_fields = ['DB_PASSWORD', 'REDIS_PASSWORD', 'EMAIL_PASSWORD']
        for field in password_fields:
            if hasattr(self.config, field):
                value = getattr(self.config, field)
                if not value and field != 'REDIS_PASSWORD':  # Redis 密码可以为空
                    security_issues.append(f"{field} 为空")
        
        if security_issues:
            self.validation_results['warnings'].extend(security_issues)
            log_warning("安全检查发现问题:")
            for issue in security_issues:
                print(f"  - {issue}")
        else:
            log_success("安全检查通过")
    
    def check_connectivity(self) -> None:
        """连接性检查"""
        log_info("执行连接性检查...")
        
        connectivity_issues = []
        
        # 检查端口冲突
        import socket
        
        if hasattr(self.config, 'APP_PORT'):
            try:
                sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                result = sock.connect_ex(('localhost', self.config.APP_PORT))
                if result == 0:
                    connectivity_issues.append(f"端口 {self.config.APP_PORT} 已被占用")
                sock.close()
            except Exception:
                pass
        
        # 检查数据库连接（如果有相关库）
        try:
            import psycopg2
            if hasattr(self.config, 'get_database_url'):
                try:
                    # 这里只是检查配置格式，不实际连接
                    db_url = self.config.get_database_url()
                    if 'localhost' in db_url:
                        self.validation_results['info'].append("数据库配置为本地主机")
                except Exception as e:
                    connectivity_issues.append(f"数据库配置错误: {e}")
        except ImportError:
            self.validation_results['info'].append("psycopg2 未安装，跳过数据库连接检查")
        
        if connectivity_issues:
            self.validation_results['warnings'].extend(connectivity_issues)
            log_warning("连接性检查发现问题:")
            for issue in connectivity_issues:
                print(f"  - {issue}")
        else:
            log_success("连接性检查通过")
    
    def check_file_permissions(self) -> None:
        """文件权限检查"""
        log_info("检查文件权限...")
        
        permission_issues = []
        
        # 检查关键目录是否存在且可写
        important_dirs = []
        if hasattr(self.config, 'LOG_DIR'):
            important_dirs.append(self.config.LOG_DIR)
        if hasattr(self.config, 'UPLOAD_DIR'):
            important_dirs.append(self.config.UPLOAD_DIR)
        if hasattr(self.config, 'STATIC_DIR'):
            important_dirs.append(self.config.STATIC_DIR)
        
        for dir_path in important_dirs:
            if not os.path.exists(dir_path):
                try:
                    os.makedirs(dir_path, exist_ok=True)
                    self.validation_results['info'].append(f"创建目录: {dir_path}")
                except Exception as e:
                    permission_issues.append(f"无法创建目录 {dir_path}: {e}")
            elif not os.access(dir_path, os.W_OK):
                permission_issues.append(f"目录 {dir_path} 不可写")
        
        # 检查关键文件权限
        important_files = ['.env', 'config.py']
        for file_path in important_files:
            if os.path.exists(file_path):
                if not os.access(file_path, os.R_OK):
                    permission_issues.append(f"文件 {file_path} 不可读")
        
        if permission_issues:
            self.validation_results['warnings'].extend(permission_issues)
            log_warning("文件权限检查发现问题:")
            for issue in permission_issues:
                print(f"  - {issue}")
        else:
            log_success("文件权限检查通过")
    
    def generate_report(self, output_file: Optional[str] = None) -> None:
        """生成验证报告"""
        report = {
            'environment': self.environment or 'current',
            'validation_results': self.validation_results,
            'config_summary': {}
        }
        
        # 添加配置摘要
        if self.config:
            debug_info = self.config.debug_info()
            
            # 只包含重要的配置项
            important_configs = [
                'APP_NAME', 'APP_PORT', 'ENV', 'APP_DEBUG',
                'DB_HOST', 'DB_PORT', 'DB_NAME',
                'REDIS_HOST', 'REDIS_PORT'
            ]
            
            for key in important_configs:
                if key in debug_info:
                    report['config_summary'][key] = debug_info[key]
        
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(report, f, indent=2, ensure_ascii=False)
            log_info(f"验证报告已保存到: {output_file}")
        
        return report
    
    def run_full_validation(self) -> bool:
        """运行完整验证"""
        log_info(f"开始配置验证 - 环境: {self.environment or 'current'}")
        
        # 加载环境
        if not self.load_environment():
            return False
        
        # 加载配置
        if not self.load_config():
            return False
        
        # 基础验证
        basic_valid = self.validate_config()
        
        # 安全检查
        self.check_security()
        
        # 连接性检查
        self.check_connectivity()
        
        # 文件权限检查
        self.check_file_permissions()
        
        return basic_valid

def create_parser() -> argparse.ArgumentParser:
    """创建命令行参数解析器"""
    parser = argparse.ArgumentParser(
        description='配置验证工具',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
示例:
  %(prog)s                     # 验证当前环境
  %(prog)s development         # 验证开发环境
  %(prog)s production          # 验证生产环境
  %(prog)s --report config.json # 生成验证报告
        """
    )
    
    parser.add_argument(
        'environment',
        nargs='?',
        choices=['development', 'production', 'testing', 'local'],
        help='要验证的环境'
    )
    
    parser.add_argument(
        '--report', '-r',
        help='生成 JSON 格式的验证报告文件'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='显示详细信息'
    )
    
    parser.add_argument(
        '--config-info', '-i',
        action='store_true',
        help='显示配置信息'
    )
    
    return parser

def main():
    """主函数"""
    parser = create_parser()
    args = parser.parse_args()
    
    # 创建验证器
    validator = ConfigValidator(args.environment)
    
    try:
        # 运行验证
        success = validator.run_full_validation()
        
        # 显示配置信息
        if args.config_info and validator.config:
            print("\n" + "="*60)
            validator.config.print_debug_info()
        
        # 生成报告
        if args.report:
            validator.generate_report(args.report)
        
        # 显示结果
        print("\n" + "="*60)
        
        if success:
            log_success("✅ 配置验证通过！")
            
            # 显示摘要
            results = validator.validation_results
            if results['warnings']:
                print(f"\n⚠️  发现 {len(results['warnings'])} 个警告")
            if results['info']:
                print(f"ℹ️  信息: {len(results['info'])} 条")
        else:
            log_error("❌ 配置验证失败！")
            results = validator.validation_results
            print(f"\n错误: {len(results['errors'])} 个")
            print(f"警告: {len(results['warnings'])} 个")
        
        # 退出码
        sys.exit(0 if success else 1)
    
    except KeyboardInterrupt:
        log_info("\n用户中断操作")
        sys.exit(130)
    
    except Exception as e:
        log_error(f"验证过程中发生意外错误: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()