from typing import Dict, Tuple

def classify_complaint(description: str) -> Tuple[str, str]:
    """
    Classify a complaint based on its description.
    Returns (category, priority).
    """
    description_lower = description.lower()
    
    # Determine category
    category = "Other"
    if any(word in description_lower for word in ['leak', 'plumbing', 'water', 'pipe', 'drain', 'toilet', 'faucet', 'shower']):
        category = "Maintenance - Plumbing"
    elif any(word in description_lower for word in ['electric', 'power', 'outlet', 'light', 'switch', 'breaker']):
        category = "Maintenance - Electrical"
    elif any(word in description_lower for word in ['hvac', 'heating', 'cooling', 'ac', 'air condition', 'furnace', 'thermostat']):
        category = "Maintenance - HVAC"
    elif any(word in description_lower for word in ['appliance', 'refrigerator', 'stove', 'oven', 'dishwasher', 'washer', 'dryer']):
        category = "Maintenance - Appliances"
    elif any(word in description_lower for word in ['noise', 'loud', 'party', 'music', 'disturbance']):
        category = "Noise Complaint"
    elif any(word in description_lower for word in ['parking', 'vehicle', 'car', 'towed', 'spot']):
        category = "Parking Issue"
    elif any(word in description_lower for word in ['hoa', 'violation', 'rule', 'policy', 'regulation']):
        category = "HOA Violation"
    elif any(word in description_lower for word in ['safety', 'security', 'dangerous', 'hazard', 'broken lock', 'intruder']):
        category = "Safety/Security"
    elif any(word in description_lower for word in ['pest', 'bug', 'rodent', 'mouse', 'rat', 'insect', 'cockroach']):
        category = "Pest Control"
    
    # Determine priority
    priority = "Medium"
    
    # Emergency keywords
    if any(word in description_lower for word in ['emergency', 'urgent', 'immediate', 'gas leak', 'fire', 'flooding', 'no water', 'no heat', 'broken lock', 'safety hazard']):
        priority = "Emergency"
    # High priority keywords
    elif any(word in description_lower for word in ['major leak', 'not working', 'broken', 'severe', 'dangerous']):
        priority = "High"
    # Low priority keywords
    elif any(word in description_lower for word in ['cosmetic', 'minor', 'small', 'when possible', 'non-urgent']):
        priority = "Low"
    
    return category, priority

def get_routing_info(category: str, priority: str) -> str:
    """Get routing information based on category and priority."""
    routing = {
        "Maintenance - Plumbing": "Maintenance Team - Plumbing Division",
        "Maintenance - Electrical": "Maintenance Team - Electrical Division",
        "Maintenance - HVAC": "Maintenance Team - HVAC Division",
        "Maintenance - Appliances": "Maintenance Team - Appliance Repair",
        "Noise Complaint": "Property Management - Tenant Relations",
        "Parking Issue": "Property Management - Facilities",
        "HOA Violation": "HOA Compliance Officer",
        "Safety/Security": "Security Team",
        "Pest Control": "Pest Control Service",
        "Other": "General Property Management"
    }
    
    assigned = routing.get(category, "General Property Management")
    
    if priority == "Emergency":
        assigned = "Emergency Response Team"
    
    return assigned
