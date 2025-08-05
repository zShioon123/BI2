from src.models.user import db
from datetime import datetime

class PDFData(db.Model):
    __tablename__ = 'pdf_data'
    
    id = db.Column(db.Integer, primary_key=True)
    filename = db.Column(db.String(255), nullable=False)
    report_type = db.Column(db.String(100), nullable=False)
    generated_date = db.Column(db.DateTime, nullable=True)
    date_range = db.Column(db.String(100), nullable=True)
    upload_date = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Campos específicos para dados de performance
    agent_name = db.Column(db.String(100), nullable=True)
    group_name = db.Column(db.String(100), nullable=True)
    tickets_assigned = db.Column(db.Integer, nullable=True)
    tickets_resolved = db.Column(db.Integer, nullable=True)
    tickets_reopened = db.Column(db.Integer, nullable=True)
    tickets_reassigned = db.Column(db.Integer, nullable=True)
    private_notes = db.Column(db.Integer, nullable=True)
    responses = db.Column(db.Integer, nullable=True)
    
    # Campos de tempo
    avg_first_response_time = db.Column(db.String(50), nullable=True)
    avg_next_response_time = db.Column(db.String(50), nullable=True)
    avg_resolution_time = db.Column(db.String(50), nullable=True)
    
    # Campos de SLA
    resolution_sla_percent = db.Column(db.Float, nullable=True)
    first_response_sla_percent = db.Column(db.Float, nullable=True)
    fcr_percent = db.Column(db.Float, nullable=True)
    
    # Campos de violações
    first_response_violations = db.Column(db.Integer, nullable=True)
    resolution_violations = db.Column(db.Integer, nullable=True)
    fcr_violations = db.Column(db.Integer, nullable=True)
    
    def to_dict(self):
        return {
            'id': self.id,
            'filename': self.filename,
            'report_type': self.report_type,
            'generated_date': self.generated_date.isoformat() if self.generated_date else None,
            'date_range': self.date_range,
            'upload_date': self.upload_date.isoformat() if self.upload_date else None,
            'agent_name': self.agent_name,
            'group_name': self.group_name,
            'tickets_assigned': self.tickets_assigned,
            'tickets_resolved': self.tickets_resolved,
            'tickets_reopened': self.tickets_reopened,
            'tickets_reassigned': self.tickets_reassigned,
            'private_notes': self.private_notes,
            'responses': self.responses,
            'avg_first_response_time': self.avg_first_response_time,
            'avg_next_response_time': self.avg_next_response_time,
            'avg_resolution_time': self.avg_resolution_time,
            'resolution_sla_percent': self.resolution_sla_percent,
            'first_response_sla_percent': self.first_response_sla_percent,
            'fcr_percent': self.fcr_percent,
            'first_response_violations': self.first_response_violations,
            'resolution_violations': self.resolution_violations,
            'fcr_violations': self.fcr_violations
        }

