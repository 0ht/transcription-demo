# modules/account_sync.py  
import os  
from typing import List, Dict, Any  
  
import msal  
import requests  
  
from modules.company_storage import save_accounts  
  
GRAPH_TENANT_ID = os.getenv("TENANT_ID", "")  
GRAPH_CLIENT_ID = os.getenv("CLIENT_ID", "")  
GRAPH_CLIENT_SECRET = os.getenv("CLIENT_SECRET", "")  
  
SYNC_USER_EMAILS = [x.strip() for x in os.getenv("SYNC_USER_EMAILS", "").split(",") if x.strip()]  
SYNC_GROUP_IDS = [x.strip() for x in os.getenv("SYNC_GROUP_IDS", "").split(",") if x.strip()]  
ADMIN_GROUP_ID = os.getenv("ADMIN_GROUP_ID", "").strip()


GRAPH_SCOPE = ["https://graph.microsoft.com/.default"]  
  
  
def _get_access_token() -> str:  
    if not GRAPH_TENANT_ID or not GRAPH_CLIENT_ID or not GRAPH_CLIENT_SECRET:  
        raise RuntimeError("GRAPH_TENANT_ID / GRAPH_CLIENT_ID / GRAPH_CLIENT_SECRET is not configured")  
  
    authority = f"https://login.microsoftonline.com/{GRAPH_TENANT_ID}"  
    app = msal.ConfidentialClientApplication(  
        GRAPH_CLIENT_ID,  
        authority=authority,  
        client_credential=GRAPH_CLIENT_SECRET,  
    )  
    result = app.acquire_token_for_client(scopes=GRAPH_SCOPE)  
    token = result.get("access_token")  
    if not token:  
        raise RuntimeError(f"failed to get graph token: {result}")  
    return token  
  
  
def _graph_get(url: str, token: str) -> dict:  
    resp = requests.get(  
        url,  
        headers={"Authorization": f"Bearer {token}"},  
        timeout=30,  
    )  
    resp.raise_for_status()  
    return resp.json()  
  
  
def _get_user_by_email(email: str, token: str) -> Dict[str, Any]:  
    url = f"https://graph.microsoft.com/v1.0/users/{email}?$select=id,displayName,mail,userPrincipalName"  
    data = _graph_get(url, token)  
    return {  
        "user_id": data.get("id", ""),  
        "user_email": (data.get("mail") or data.get("userPrincipalName") or "").lower(),  
        "user_name": data.get("displayName", ""),  
        "source": "user",  
    }  
  
  
def _get_group_members(group_id: str, token: str) -> List[Dict[str, Any]]:  
    items: List[Dict[str, Any]] = []  
    url = f"https://graph.microsoft.com/v1.0/groups/{group_id}/members?$select=id,displayName,mail,userPrincipalName"  
  
    while url:  
        data = _graph_get(url, token)  
        for x in data.get("value", []):  
            user_email = (x.get("mail") or x.get("userPrincipalName") or "").lower()  
            user_id = x.get("id", "")  
            user_name = x.get("displayName", "")  
  
            if not user_id and not user_email:  
                continue  
  
            items.append({  
                "user_id": user_id,  
                "user_email": user_email,  
                "user_name": user_name,  
                "source": "group",  
                "group_id": group_id,  
            })  
  
        url = data.get("@odata.nextLink")  
  
    return items  
  
  
def sync_accounts_from_entra() -> List[Dict[str, Any]]:  
    token = _get_access_token()  
  
    collected: List[Dict[str, Any]] = []  
  
    for email in SYNC_USER_EMAILS:  
        try:  
            collected.append(_get_user_by_email(email, token))  
        except Exception as e:  
            print(f"[account_sync] user sync failed: {email}: {e}")  
  
    for group_id in SYNC_GROUP_IDS:  
        try:  
            collected.extend(_get_group_members(group_id, token))  
        except Exception as e:  
            print(f"[account_sync] group sync failed: {group_id}: {e}")  
  
    dedup = {}  
    for item in collected:  
        key = (item.get("user_id") or "").strip() or (item.get("user_email") or "").strip().lower()  
        if not key:  
            continue  
  
        if key not in dedup:  
            dedup[key] = {  
                "user_id": item.get("user_id", ""),  
                "user_email": (item.get("user_email", "") or "").lower(),  
                "user_name": item.get("user_name", ""),  
                "source": item.get("source", ""),  
            }  
  
    result = list(dedup.values())  
    result.sort(key=lambda x: ((x.get("user_name") or ""), (x.get("user_email") or "")))  
  
    save_accounts(result)  
    return result  