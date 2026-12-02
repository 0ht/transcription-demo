#modules/company_storage.py
import csv  
import io  
import json  
from typing import List, Dict, Any  
  
from azure.core.exceptions import ResourceNotFoundError, ResourceExistsError  
  
from modules.config import (
    get_blob_container_client, 
    get_blob_client, 
    MASTERDATA_CONTAINER_NAME, 
    COMPANIES_CSV_BLOB_NAME, 
    ACCOUNTS_JSON_BLOB_NAME, 
    COMPANY_ASSIGNMENTS_BLOB_NAME  
)
  
def _ensure_container(container_name: str):  
    container_client = get_blob_container_client(container_name)  
    try:  
        container_client.create_container()  
    except ResourceExistsError:  
        pass  
    return container_client  
  
  
def load_companies() -> List[Dict[str, str]]:  
    """  
    Blob上の companies.csv を読み込む  
    想定列: client_id, client_name, project_id, project_name
    """  
    try:  
        _ensure_container(MASTERDATA_CONTAINER_NAME)  
        blob_client = get_blob_client(MASTERDATA_CONTAINER_NAME, COMPANIES_CSV_BLOB_NAME)  
        raw = blob_client.download_blob().readall()  
        text = raw.decode("utf-8-sig")  
  
        reader = csv.DictReader(io.StringIO(text))  
        items: List[Dict[str, str]] = []  
  
        for row in reader:  
            client_id = (row.get("client_id") or "").strip()  
            client_name = (row.get("client_name") or "").strip()  
            project_id = (row.get("project_id") or "").strip()  
            project_name = (row.get("project_name") or "").strip()  
            if not client_id:  
                continue  
  
            items.append({  
                "client_id": client_id,  
                "client_name": client_name,  
                "project_id": project_id,  
                "project_name": project_name,  
            })  
  
        return items  
  
    except ResourceNotFoundError:  
        return []  
    except Exception as e:  
        print(f"[company_storage] load_companies failed: {e}")  
        return []  
  
  
def load_accounts() -> List[Dict[str, Any]]:  
    """  
    Blob上の accounts.json を読み込む  
    """  
    try:  
        _ensure_container(MASTERDATA_CONTAINER_NAME)  
        blob_client = get_blob_client(MASTERDATA_CONTAINER_NAME, ACCOUNTS_JSON_BLOB_NAME)  
        raw = blob_client.download_blob().readall()  
        data = json.loads(raw.decode("utf-8"))  
        return data if isinstance(data, list) else []  
    except ResourceNotFoundError:  
        return []  
    except Exception as e:  
        print(f"[company_storage] load_accounts failed: {e}")  
        return []  
  
  
def save_accounts(items: List[Dict[str, Any]]) -> None:  
    try:  
        _ensure_container(MASTERDATA_CONTAINER_NAME)  
        blob_client = get_blob_client(MASTERDATA_CONTAINER_NAME, ACCOUNTS_JSON_BLOB_NAME)  
        payload = json.dumps(items, ensure_ascii=False, indent=2)  
        blob_client.upload_blob(payload.encode("utf-8"), overwrite=True)  
    except Exception as e:  
        print(f"[company_storage] save_accounts failed: {e}")  
        raise  
  
  
def load_company_assignments() -> List[Dict[str, Any]]:  
    """  
    Blob上の company_assignments.json を読み込む  
    """  
    try:  
        _ensure_container(MASTERDATA_CONTAINER_NAME)  
        blob_client = get_blob_client(MASTERDATA_CONTAINER_NAME, COMPANY_ASSIGNMENTS_BLOB_NAME)  
        raw = blob_client.download_blob().readall()  
        data = json.loads(raw.decode("utf-8"))  
        return data if isinstance(data, list) else []  
    except ResourceNotFoundError:  
        return []  
    except Exception as e:  
        print(f"[company_storage] load_company_assignments failed: {e}")  
        return []  
  
  
def save_company_assignments(items: List[Dict[str, Any]]) -> None:  
    try:  
        _ensure_container(MASTERDATA_CONTAINER_NAME)  
        blob_client = get_blob_client(MASTERDATA_CONTAINER_NAME, COMPANY_ASSIGNMENTS_BLOB_NAME)  
        payload = json.dumps(items, ensure_ascii=False, indent=2)  
        blob_client.upload_blob(payload.encode("utf-8"), overwrite=True)  
    except Exception as e:  
        print(f"[company_storage] save_company_assignments failed: {e}")  
        raise  