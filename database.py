import sqlite3
from datetime import datetime
from typing import Dict, List, Optional

class ComplaintDatabase:
    def __init__(self, db_path: str = "complaints.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create complaints table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                property_address TEXT NOT NULL,
                tenant_name TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT DEFAULT 'New',
                assigned_to TEXT,
                resolution_notes TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_complaint(self, data: Dict) -> int:
        """Create a new complaint and return its ID."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO complaints (property_address, tenant_name, category, priority, description, status)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            data['property_address'],
            data['tenant_name'],
            data['category'],
            data['priority'],
            data['description'],
            data.get('status', 'New')
        ))
        
        complaint_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return complaint_id
    
    def get_complaint(self, complaint_id: int) -> Optional[Dict]:
        """Get a complaint by ID."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM complaints WHERE id = ?', (complaint_id,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None
    
    def get_all_complaints(self, filters: Dict = None) -> List[Dict]:
        """Get all complaints with optional filters."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = 'SELECT * FROM complaints'
        params = []
        
        if filters:
            conditions = []
            if 'category' in filters:
                conditions.append('category = ?')
                params.append(filters['category'])
            if 'priority' in filters:
                conditions.append('priority = ?')
                params.append(filters['priority'])
            if 'status' in filters:
                conditions.append('status = ?')
                params.append(filters['status'])
            
            if conditions:
                query += ' WHERE ' + ' AND '.join(conditions)
        
        query += ' ORDER BY created_at DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def update_complaint(self, complaint_id: int, data: Dict):
        """Update a complaint's information."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        fields = []
        values = []
        for key, value in data.items():
            if key != 'id':
                fields.append(f"{key} = ?")
                values.append(value)
        
        values.append(complaint_id)
        
        cursor.execute(f'''
            UPDATE complaints 
            SET {', '.join(fields)}, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', values)
        
        conn.commit()
        conn.close()
    
    def get_statistics(self) -> Dict:
        """Get complaint statistics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        stats = {}
        
        # Total counts
        cursor.execute('SELECT COUNT(*) FROM complaints')
        stats['total'] = cursor.fetchone()[0]
        
        # By category
        cursor.execute('SELECT category, COUNT(*) FROM complaints GROUP BY category')
        stats['by_category'] = {row[0]: row[1] for row in cursor.fetchall()}
        
        # By priority
        cursor.execute('SELECT priority, COUNT(*) FROM complaints GROUP BY priority')
        stats['by_priority'] = {row[0]: row[1] for row in cursor.fetchall()}
        
        # By status
        cursor.execute('SELECT status, COUNT(*) FROM complaints GROUP BY status')
        stats['by_status'] = {row[0]: row[1] for row in cursor.fetchall()}
        
        conn.close()
        return stats

# Global database instance
complaint_db = ComplaintDatabase()
