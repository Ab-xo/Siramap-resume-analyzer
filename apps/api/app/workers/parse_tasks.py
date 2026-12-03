from celery import shared_task
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy import select
import asyncio
import pdfplumber
import docx
import logging

from app.config import get_settings
from app.core.database import Base
from app.models.resume import ResumeVersion
from app.models.candidate import CandidateProfile

settings = get_settings()
logger = logging.getLogger(__name__)

engine = create_async_engine(settings.database_url, pool_pre_ping=True)
AsyncSessionLocal = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)


def extract_text_from_pdf(file_bytes: bytes) -> str:
    text_parts = []
    with pdfplumber.open(file_bytes) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text)
    return "\n\n".join(text_parts)


def extract_text_from_docx(file_bytes: bytes) -> str:
    doc = docx.Document(file_bytes)
    return "\n".join([para.text for para in doc.paragraphs])


@shared_task(bind=True, max_retries=3, default_retry_delay=60)
def parse_resume_task(self, version_id: str):
    """Parse resume file and extract text content."""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(_parse_resume_async(version_id))
    except Exception as e:
        logger.error(f"Parse task failed for version {version_id}: {e}")
        raise self.retry(exc=e)
    finally:
        loop.close()


async def _parse_resume_async(version_id: str):
    async with AsyncSessionLocal() as session:
        # Get version
        result = await session.execute(
            select(ResumeVersion).where(ResumeVersion.id == version_id)
        )
        version = result.scalar_one_or_none()
        if not version:
            raise ValueError(f"ResumeVersion {version_id} not found")

        # Update status to processing
        version.parse_status = "processing"
        await session.flush()

        try:
            # Download file from MinIO
            from app.services.storage_service import storage_service
            file_bytes = storage_service.download_file(version.file_key)

            # Extract text based on file type
            if version.file_type == "pdf":
                raw_text = extract_text_from_pdf(file_bytes)
            elif version.file_type == "docx":
                raw_text = extract_text_from_docx(file_bytes)
            elif version.file_type == "txt":
                raw_text = file_bytes.decode("utf-8")
            else:
                raise ValueError(f"Unsupported file type: {version.file_type}")

            # Store extracted text
            version.raw_text = raw_text
            version.parse_status = "complete"
            await session.flush()

            # Create candidate profile placeholder (Phase 2: LLM extraction)
            candidate_profile = CandidateProfile(
                resume_version_id=version.id,
                skills=[],
                experiences=[],
                education=[],
                certifications=[],
                projects=[],
                languages=[],
            )
            session.add(candidate_profile)
            await session.commit()

            logger.info(f"Successfully parsed resume version {version_id}")

        except Exception as e:
            version.parse_status = "failed"
            version.parse_error = str(e)
            await session.commit()
            logger.error(f"Failed to parse resume version {version_id}: {e}")
            raise