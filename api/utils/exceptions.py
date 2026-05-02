class DocumentNotFoundException(Exception):
    """文档未找到异常"""
    def __init__(self, document_id: str):
        self.document_id = document_id
        self.message = f"Document not found: {document_id}"
        super().__init__(self.message)

class FileTooLargeException(Exception):
    """文件过大异常"""
    def __init__(self, file_size: int, max_size: int):
        self.file_size = file_size
        self.max_size = max_size
        self.message = f"File too large: {file_size} bytes, maximum allowed: {max_size} bytes"
        super().__init__(self.message)

class UnsupportedFileTypeException(Exception):
    """不支持的文件类型异常"""
    def __init__(self, file_type: str, allowed_types: list):
        self.file_type = file_type
        self.allowed_types = allowed_types
        self.message = f"Unsupported file type: {file_type}. Allowed types: {', '.join(allowed_types)}"
        super().__init__(self.message)

class DocumentLimitException(Exception):
    """文档数量限制异常"""
    def __init__(self, current_count: int, max_count: int):
        self.current_count = current_count
        self.max_count = max_count
        self.message = f"Document limit reached: {current_count}/{max_count}"
        super().__init__(self.message)

class InvalidFilePathException(Exception):
    """无效的文件路径异常"""
    def __init__(self, filepath: str):
        self.filepath = filepath
        self.message = f"Invalid file path: {filepath}"
        super().__init__(self.message)