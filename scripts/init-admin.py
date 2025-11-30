#!/usr/bin/env python3
"""
Initialize admin user and default roles
Run this script after the database is set up
"""
import asyncio
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent / "backend"))

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.orm import sessionmaker
from passlib.context import CryptContext

from app.models.admin import AdminUser, Role
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def init_roles(session: AsyncSession):
    """Initialize default roles"""
    print("Initializing roles...")
    
    # Super Admin Role
    super_admin_role = Role(
        name="超级管理员",
        description="拥有所有权限",
        permissions=["*"]
    )
    
    # Operator Role
    operator_role = Role(
        name="运营人员",
        description="查看数据和用户管理",
        permissions=[
            "dashboard:view",
            "dashboard:export",
            "user:view",
            "user:manage",
            "user:disable"
        ]
    )
    
    # Viewer Role
    viewer_role = Role(
        name="数据查看员",
        description="只能查看数据",
        permissions=[
            "dashboard:view",
            "user:view"
        ]
    )
    
    session.add_all([super_admin_role, operator_role, viewer_role])
    await session.commit()
    
    print("✓ Roles created successfully")
    return super_admin_role.id


async def init_admin_user(session: AsyncSession, role_id: int):
    """Initialize default admin user"""
    print("Initializing admin user...")
    
    # Check if admin already exists
    from sqlalchemy import select
    result = await session.execute(
        select(AdminUser).where(AdminUser.username == "admin")
    )
    existing_admin = result.scalar_one_or_none()
    
    if existing_admin:
        print("⚠ Admin user already exists, skipping...")
        return
    
    # Create admin user
    admin_user = AdminUser(
        username="admin",
        password_hash=pwd_context.hash("admin123"),  # Change this password!
        nickname="系统管理员",
        role_id=role_id,
        status=1
    )
    
    session.add(admin_user)
    await session.commit()
    
    print("✓ Admin user created successfully")
    print("  Username: admin")
    print("  Password: admin123")
    print("  ⚠ IMPORTANT: Change the default password immediately!")


async def init_system_configs(session: AsyncSession):
    """Initialize system configurations"""
    print("Initializing system configurations...")
    
    from app.models.config import SystemConfig
    
    configs = [
        SystemConfig(
            config_key="system_name",
            config_value="礼金记 AI版",
            description="系统名称"
        ),
        SystemConfig(
            config_key="max_file_size",
            config_value="10",
            description="文件上传限制(MB)"
        ),
        SystemConfig(
            config_key="page_size",
            config_value="20",
            description="默认分页大小"
        ),
        SystemConfig(
            config_key="token_expiry",
            config_value="24",
            description="Token过期时间(小时)"
        ),
        SystemConfig(
            config_key="enable_register",
            config_value="true",
            description="是否启用注册"
        ),
        SystemConfig(
            config_key="maintenance_mode",
            config_value="false",
            description="维护模式"
        ),
        SystemConfig(
            config_key="kimi_api_key",
            config_value="",
            description="KIMI API Key"
        ),
        SystemConfig(
            config_key="kimi_base_url",
            config_value="https://api.moonshot.cn/v1",
            description="KIMI API Base URL"
        ),
        SystemConfig(
            config_key="kimi_model",
            config_value="moonshot-v1-8k",
            description="KIMI 模型名称"
        ),
        SystemConfig(
            config_key="ai_timeout",
            config_value="30",
            description="AI请求超时时间(秒)"
        )
    ]
    
    session.add_all(configs)
    await session.commit()
    
    print("✓ System configurations initialized successfully")


async def main():
    """Main initialization function"""
    print("=" * 60)
    print("Cash Gift AI - Database Initialization")
    print("=" * 60)
    
    # Create async engine
    engine = create_async_engine(
        settings.DATABASE_URL,
        echo=False
    )
    
    # Create session
    async_session = sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )
    
    try:
        async with async_session() as session:
            # Initialize roles
            role_id = await init_roles(session)
            
            # Initialize admin user
            await init_admin_user(session, role_id)
            
            # Initialize system configs
            await init_system_configs(session)
        
        print("=" * 60)
        print("✓ Initialization completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"✗ Error during initialization: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
    
    finally:
        await engine.dispose()


if __name__ == "__main__":
    asyncio.run(main())
