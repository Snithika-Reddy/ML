import io
import cv2
import numpy as np
from PIL import Image, ImageDraw
import pypdf
import pypdfium2 as pdfium
from typing import List, Dict, Any, Tuple
from fastapi import HTTPException
from backend.app.core.logging import logger


class PDFService:
    @staticmethod
    def extract_pdf_pages(pdf_bytes: bytes, max_pages: int = 50) -> List[Dict[str, Any]]:
        """
        Safely processes multi-page PDF documents.
        Uses pypdf for native textual layer extraction and pypdfium2 for high-resolution
        raster image rendering (supporting scanned documents, hybrid documents, and complex layouts).
        Per-page error handling ensures failing pages do not crash document execution.
        """
        try:
            # 1. Native text extraction via pypdf
            stream = io.BytesIO(pdf_bytes)
            reader = pypdf.PdfReader(stream)
            if reader.is_encrypted:
                try:
                    reader.decrypt("")
                except Exception:
                    raise HTTPException(status_code=400, detail="PDF is password protected and cannot be read.")

            total_pages = len(reader.pages)
            if total_pages == 0:
                raise HTTPException(status_code=400, detail="PDF document contains 0 pages.")

            # 2. Render document via pypdfium2
            try:
                pdf_doc = pdfium.PdfDocument(pdf_bytes)
            except Exception as e:
                logger.warning(f"Could not open PDF with pypdfium2: {e}")
                pdf_doc = None

            pages_data = []
            process_limit = min(total_pages, max_pages)

            for idx in range(process_limit):
                page_num = idx + 1
                native_text = ""
                error = None

                # Extract native text if present
                try:
                    pypdf_page = reader.pages[idx]
                    native_text = pypdf_page.extract_text() or ""
                except Exception as e:
                    logger.warning(f"Failed native text extraction on page {page_num}: {e}")
                    error = f"Native text extraction warning: {e}"

                # Render page image
                bgr_img = None
                if pdf_doc is not None and idx < len(pdf_doc):
                    try:
                        rendered = pdf_doc[idx].render(scale=1.5).to_pil()
                        np_rgb = np.array(rendered)
                        bgr_img = cv2.cvtColor(np_rgb, cv2.COLOR_RGB2BGR)
                    except Exception as e:
                        logger.warning(f"Failed pypdfium2 render on page {page_num}: {e}")
                        error = f"Raster render warning: {e}"

                # Fallback canvas if rendering failed
                if bgr_img is None:
                    fallback = Image.new("RGB", (650, 450), color=(255, 255, 255))
                    draw = ImageDraw.Draw(fallback)
                    lines = [l.strip() for l in native_text.split("\n") if l.strip()]
                    y_offset = 30
                    for line in lines[:12]:
                        draw.text((30, y_offset), line[:50], fill=(30, 30, 30))
                        y_offset += 30
                    np_rgb = np.array(fallback)
                    bgr_img = cv2.cvtColor(np_rgb, cv2.COLOR_RGB2BGR)

                is_scanned = len(native_text.strip()) == 0

                pages_data.append({
                    "page_number": page_num,
                    "native_text": native_text,
                    "image": bgr_img,
                    "is_scanned": is_scanned,
                    "status": "ready" if error is None else "warning",
                    "error": error,
                })

            return pages_data

        except HTTPException:
            raise
        except Exception as e:
            logger.error(f"Malformed PDF processing error: {e}")
            raise HTTPException(status_code=400, detail=f"Failed to process PDF: {str(e)}")


pdf_service = PDFService()
