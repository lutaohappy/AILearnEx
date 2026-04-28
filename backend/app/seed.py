from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.user import User
from app.models.tag import Tag
from app.models.prompt import Prompt
from app.utils.security import hash_password


async def seed_database(session: AsyncSession):
    # Create default admin if not exists
    result = await session.execute(select(User).where(User.username == "admin"))
    if not result.scalar_one_or_none():
        admin = User(
            username="admin",
            email="admin@ailearnex.com",
            password_hash=hash_password("admin123"),
            role="admin",
            display_name="Admin",
        )
        session.add(admin)

    # Create sample tags
    tags_exist = await session.execute(select(Tag))
    if not tags_exist.scalars().first():
        sample_tags = [
            Tag(name="Machine Learning", description="机器学习相关", parent_id=None, created_by=1),
            Tag(name="Deep Learning", description="深度学习相关", parent_id=None, created_by=1),
            Tag(name="Natural Language Processing", description="自然语言处理", parent_id=None, created_by=1),
            Tag(name="Computer Vision", description="计算机视觉", parent_id=None, created_by=1),
            Tag(name="Python", description="Python编程", parent_id=None, created_by=1),
        ]
        for tag in sample_tags:
            session.add(tag)
        await session.flush()

        # Add child tag
        parent = (await session.execute(select(Tag).where(Tag.name == "Deep Learning"))).scalar_one_or_none()
        if parent:
            child = Tag(name="CNN", description="卷积神经网络", parent_id=parent.id, created_by=1)
            session.add(child)

    # Create sample prompts
    prompts_exist = await session.execute(select(Prompt))
    if not prompts_exist.scalars().first():
        import json
        sample_prompts = [
            Prompt(
                title="AI学习助手",
                content="你是一位AI学习助手，请用简单易懂的方式解释AI相关的概念和原理。适合初学者理解。",
                category="学习辅助",
                tags_json=json.dumps(["学习", "AI"]),
                created_by=1,
                is_public=True,
            ),
            Prompt(
                title="代码审查助手",
                content="你是一位代码审查专家，请审查以下代码，指出潜在问题、性能瓶颈和改进建议。",
                category="编程辅助",
                tags_json=json.dumps(["编程", "代码审查"]),
                created_by=1,
                is_public=True,
            ),
            Prompt(
                title="文档总结助手",
                content="请总结以下文档的核心要点，用简洁的语言概括主要内容，列出关键结论。",
                category="文档处理",
                tags_json=json.dumps(["文档", "总结"]),
                created_by=1,
                is_public=True,
            ),
        ]
        for prompt in sample_prompts:
            session.add(prompt)

    await session.commit()
