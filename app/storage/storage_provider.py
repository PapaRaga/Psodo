from abc import ABC, abstractmethod
from uuid import UUID
import io

class StorageProvider(ABC):

    @abstractmethod
    def upload_file(
        self,
        org_id: UUID,
        user_id: UUID,
        file_type: str,
        filename: str,
        category: str,
        local_path: str | None = None,
        file_buffer: io.BytesIO | None = None
    ) -> str:
        pass

    @abstractmethod
    def retrieve_file(self, filepath: str):
        pass

    @abstractmethod
    def download_file(self, bucket: str, key: str) -> bytes:
        pass

    @abstractmethod
    def rename_file(
        self,
        old_filepath: str,
        new_filename: str,
        file_type: str,
        org_id: UUID,
        user_id: UUID,
        category: str
    ) -> str:
        pass

    @abstractmethod
    def delete_file(self, filepath: str):
        pass

    @abstractmethod
    def health_check(self):
        pass

    # fix regarding editing the files and updating the content in the pdf, should replace the file when and only when a user requests that file type (except markdown)
    @abstractmethod
    def replace_file(
        self, 
        org_id: UUID,
        user_id: UUID,
        file_type: str,
        filename: str,
        category: str,
        local_path: str | None = None,
        file_buffer: io.BytesIO | None = None
    ) -> str:
        pass