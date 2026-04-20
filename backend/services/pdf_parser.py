"""
PDF Parser Service

This service extracts text and images from PDF documents, particularly
optimized for government documents. It converts extracted content to
Markdown format with linked images for agent processing.

Key Features:
- Text extraction using PyMuPDF
- Image extraction and storage
- Markdown generation with image linking
- Support for multi-page documents
- Error handling and logging
"""

import os
import fitz  # PyMuPDF
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Tuple, Optional
import logging
from dataclasses import dataclass


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@dataclass
class PDFParserConfig:
    """Configuration for PDF parsing"""
    temp_dir: str = None
    image_dpi: int = 150
    max_image_size: int = 5000  # Max pixels for image dimension
    
    def __post_init__(self):
        if self.temp_dir is None:
            # Default to project backend/temp directory
            self.temp_dir = os.path.join(
                os.path.dirname(os.path.dirname(__file__)), "temp"
            )


class PDFParser:
    """
    PDF Parser for extracting and converting documents to Markdown.
    
    Handles extraction of:
    - Text content (preserving structure)
    - Images from pages
    - Metadata
    
    Outputs:
    - Markdown files with linked images
    - Extracted images in organized structure
    """
    
    def __init__(self, config: PDFParserConfig = None):
        """
        Initialize PDF Parser
        
        Args:
            config: PDFParserConfig object with parsing settings
        """
        self.config = config or PDFParserConfig()
        self._ensure_directories()
    
    def _ensure_directories(self) -> None:
        """Ensure required directories exist"""
        try:
            Path(self.config.temp_dir).mkdir(parents=True, exist_ok=True)
            logger.info(f"Temp directory ensured at: {self.config.temp_dir}")
        except Exception as e:
            logger.error(f"Error creating directories: {e}")
            raise
    
    def parse_pdf(self, pdf_path: str, doc_name: Optional[str] = None) -> Dict:
        """
        Parse PDF document and extract text and images
        
        Args:
            pdf_path: Path to PDF file
            doc_name: Optional name for the document (used for file naming)
                     Defaults to PDF filename without extension
        
        Returns:
            Dictionary containing:
            - status: 'success' or 'failed'
            - markdown_file: Path to generated markdown file
            - images: List of extracted image paths
            - page_count: Number of pages processed
            - metadata: Document metadata
            - error: Error message (if any)
        """
        try:
            # Validate PDF path
            if not os.path.exists(pdf_path):
                raise FileNotFoundError(f"PDF file not found: {pdf_path}")
            
            if not pdf_path.lower().endswith('.pdf'):
                raise ValueError(f"Invalid file format. Expected PDF: {pdf_path}")
            
            # Set document name
            if doc_name is None:
                doc_name = Path(pdf_path).stem
            
            logger.info(f"Starting PDF parsing: {doc_name}")
            
            # Open PDF
            pdf_document = fitz.open(pdf_path)
            
            # Extract metadata
            metadata = self._extract_metadata(pdf_document, pdf_path)
            
            # Extract content from all pages
            text_content = ""
            extracted_images = []
            
            # Store page count before closing document
            page_count = len(pdf_document)
            
            for page_num in range(page_count):
                page = pdf_document[page_num]
                
                # Extract text as markdown (preserves structure)
                page_text = self._extract_page_text(page, page_num)
                text_content += page_text
                
                # Extract images from page
                page_images = self._extract_page_images(
                    page, page_num, doc_name
                )
                extracted_images.extend(page_images)
            
            pdf_document.close()
            
            # Generate markdown file with linked images
            markdown_path = self._generate_markdown(
                text_content, extracted_images, doc_name
            )
            
            result = {
                'status': 'success',
                'markdown_file': markdown_path,
                'images': extracted_images,
                'page_count': page_count,
                'metadata': metadata,
                'error': None
            }
            
            logger.info(
                f"PDF parsing completed successfully. "
                f"Pages: {page_count}, Images: {len(extracted_images)}"
            )
            
            # Delete original PDF file after successful parsing
            # This prevents schema validation errors when file metadata is sent to Mistral
            try:
                os.remove(pdf_path)
                logger.info(f"Deleted original PDF file: {pdf_path}")
            except Exception as e:
                logger.warning(f"Could not delete PDF file {pdf_path}: {e}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error parsing PDF: {e}", exc_info=True)
            return {
                'status': 'failed',
                'markdown_file': None,
                'images': [],
                'page_count': 0,
                'metadata': {},
                'error': str(e)
            }
    
    def _extract_metadata(self, pdf_document: fitz.Document, pdf_path: str) -> Dict:
        """
        Extract PDF metadata
        
        Args:
            pdf_document: Opened PDF document
            pdf_path: Path to PDF file
            
        Returns:
            Dictionary with metadata
        """
        try:
            metadata = pdf_document.metadata or {}
            file_stat = os.stat(pdf_path)
            
            return {
                'title': metadata.get('title', 'Unknown'),
                'author': metadata.get('author', 'Unknown'),
                'subject': metadata.get('subject', ''),
                'pages': len(pdf_document),
                'file_size_bytes': file_stat.st_size,
                'created': metadata.get('creationDate', ''),
                'modified': metadata.get('modDate', ''),
            }
        except Exception as e:
            logger.warning(f"Could not extract full metadata: {e}")
            return {
                'title': 'Unknown',
                'author': 'Unknown',
                'subject': '',
                'pages': len(pdf_document),
                'file_size_bytes': 0,
                'created': '',
                'modified': '',
            }
    
    def _extract_page_text(self, page: fitz.Page, page_num: int) -> str:
        """
        Extract text from a page in markdown format
        
        Args:
            page: PDF page object
            page_num: Page number (0-indexed)
            
        Returns:
            Markdown formatted text with page separator
        """
        try:
            # Try markdown extraction first (newer PyMuPDF versions)
            try:
                text = page.get_text(output_type="markdown")
            except (TypeError, AttributeError):
                # Fallback for older PyMuPDF versions
                try:
                    text = page.get_text("markdown")
                except Exception:
                    # Final fallback - plain text extraction
                    text = page.get_text()
            
            # Add page separator
            page_separator = f"\n\n---\n## Page {page_num + 1}\n\n"
            
            return page_separator + text
            
        except Exception as e:
            logger.warning(f"Error extracting text from page {page_num}: {e}", exc_info=True)
            return f"\n---\n## Page {page_num + 1}\n\n[Text extraction failed]\n"
    
    def _extract_page_images(
        self, page: fitz.Page, page_num: int, doc_name: str
    ) -> List[str]:
        """
        Extract images from a PDF page
        
        Args:
            page: PDF page object
            page_num: Page number (0-indexed)
            doc_name: Document name for file naming
            
        Returns:
            List of image file paths
        """
        image_paths = []
        
        try:
            # Get list of images on page
            image_list = page.get_images()
            
            for image_index, img in enumerate(image_list):
                try:
                    xref = img[0]  # Image cross-reference number
                    
                    # Extract image as pixmap
                    pix = fitz.Pixmap(page.parent, xref)
                    
                    # Convert CMYK to RGB if needed
                    if pix.n - pix.alpha > 3:
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    
                    # Generate image filename
                    image_filename = (
                        f"{doc_name}_page{page_num + 1:03d}_img{image_index + 1:02d}.png"
                    )
                    image_path = os.path.join(
                        self.config.temp_dir,
                        image_filename
                    )
                    
                    # Save image
                    pix.save(image_path)
                    image_paths.append(image_path)
                    
                    logger.info(f"Extracted image: {image_filename}")
                    
                except Exception as e:
                    logger.warning(
                        f"Could not extract image {image_index} from page {page_num}: {e}"
                    )
                    continue
            
        except Exception as e:
            logger.warning(f"Error processing images on page {page_num}: {e}")
        
        return image_paths
    
    def _generate_markdown(
        self,
        text_content: str,
        image_paths: List[str],
        doc_name: str
    ) -> str:
        """
        Generate markdown file with linked images
        
        Args:
            text_content: Extracted text content
            image_paths: List of extracted image paths
            doc_name: Document name
            
        Returns:
            Path to generated markdown file
        """
        try:
            # Create markdown header with metadata
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            markdown_header = f"""# {doc_name}

**Extracted**: {timestamp}

**Format**: Government Document Processing
**Status**: Processed by PDF Parser Service

---

## Content

{text_content}

"""
            
            # Add images section if images were extracted
            if image_paths:
                markdown_header += "\n\n---\n## Extracted Images\n\n"
                
                for img_path in image_paths:
                    img_filename = os.path.basename(img_path)
                    # Images are in same directory, just use filename
                    markdown_header += f"![{img_filename}]({img_filename})\n\n"
            
            # Write markdown file directly to temp directory
            markdown_filename = f"{doc_name}.md"
            markdown_path = os.path.join(
                self.config.temp_dir,
                markdown_filename
            )
            
            with open(markdown_path, 'w', encoding='utf-8') as f:
                f.write(markdown_header)
            
            logger.info(f"Markdown file created: {markdown_path}")
            
            return markdown_path
            
        except Exception as e:
            logger.error(f"Error generating markdown: {e}", exc_info=True)
            raise
    
    def get_markdown_content(self, markdown_file: str) -> str:
        """
        Read and return markdown file content
        
        Args:
            markdown_file: Path to markdown file
            
        Returns:
            Content of markdown file
        """
        try:
            with open(markdown_file, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            logger.error(f"Error reading markdown file: {e}")
            return ""
    
    def list_parsed_documents(self) -> Dict:
        """
        List all parsed documents in temp directory
        
        Returns:
            Dictionary with markdown files and their images
        """
        try:
            documents = {}
            
            if os.path.exists(self.config.temp_dir):
                for filename in os.listdir(self.config.temp_dir):
                    if filename.endswith('.md'):
                        file_path = os.path.join(self.config.temp_dir, filename)
                        doc_name = filename[:-3]  # Remove .md extension
                        documents[filename] = {
                            'path': file_path,
                            'images': []
                        }
                        
                        # Find associated images
                        for img_file in os.listdir(self.config.temp_dir):
                            if img_file.startswith(doc_name) and img_file.endswith('.png'):
                                img_path = os.path.join(self.config.temp_dir, img_file)
                                documents[filename]['images'].append(img_path)
            
            return documents
            
        except Exception as e:
            logger.error(f"Error listing documents: {e}")
            return {}


# Convenience function for simple PDF parsing
def parse_pdf(pdf_path: str, doc_name: Optional[str] = None) -> Dict:
    """
    Convenience function to parse a PDF with default configuration
    
    Args:
        pdf_path: Path to PDF file
        doc_name: Optional document name
        
    Returns:
        Parsing result dictionary
    """
    parser = PDFParser()
    return parser.parse_pdf(pdf_path, doc_name)
