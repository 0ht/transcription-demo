# modules/ownership.py  
from typing import List  
from modules.company_storage import load_company_assignments  
  
  
def get_accessible_customer_ids(user_id: str, user_email: str, is_admin: bool) -> List[str]:  
    if is_admin:  
        return ["*"]  
  
    user_id = (user_id or "").strip()  
    user_email = (user_email or "").strip().lower()  
  
    assignments = load_company_assignments()  
    result = []  
  
    for item in assignments:  
        customer_id = str(item.get("customer_id", "")).strip()  
        owners = item.get("owners", []) or []  
  
        for owner in owners:  
            owner_id = str(owner.get("user_id", "")).strip()  
            owner_email = str(owner.get("user_email", "")).strip().lower()  
  
            if user_id and owner_id and user_id == owner_id:  
                result.append(customer_id)  
                break  
  
            if user_email and owner_email and user_email == owner_email:  
                result.append(customer_id)  
                break  
  
    return result  
  
  
def user_can_access_customer(user_id: str, user_email: str, is_admin: bool, customer_id: str) -> bool:  
    if is_admin:  
        return True  
  
    customer_id = (customer_id or "").strip()  
    if not customer_id:  
        return False  
  
    accessible = get_accessible_customer_ids(user_id, user_email, is_admin)  
    return customer_id in accessible  