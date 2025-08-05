from flask import Blueprint, request, jsonify, current_app
import os
import fitz  # PyMuPDF
import re
from datetime import datetime, timedelta
from src.models.user import db
from src.models.pdf_data import PDFData
import pandas as pd

pdf_bp = Blueprint('pdf', __name__)

def extract_pdf_text(pdf_path):
    """Extrai texto de um arquivo PDF usando PyMuPDF"""
    doc = fitz.open(pdf_path)
    text = ""
    for page in doc:
        text += page.get_text()
    doc.close()
    return text

def parse_agent_performance_data(text, filename):
    """Extrai dados específicos de relatórios de performance de agentes"""
    data_entries = []
    
    # Extrair data de geração
    generated_date = None
    date_match = re.search(r'Generated Date:\s*([^\\n]+)', text)
    if date_match:
        try:
            generated_date = datetime.strptime(date_match.group(1).strip(), '%B %d, %Y')
        except:
            pass
    
    # Extrair range de datas
    date_range = None
    range_match = re.search(r'Date Range:\s*([^\\n]+)', text)
    if range_match:
        date_range = range_match.group(1).strip()
    
    # Extrair dados de atividade dos agentes
    lines = text.split('\\n')
    in_activity_section = False
    
    for i, line in enumerate(lines):
        line = line.strip()
        
        # Detectar início da seção de atividade
        if 'Nome do agente' in line and 'Tickets atribuídos' in line:
            in_activity_section = True
            continue
        
        # Detectar fim da seção
        if in_activity_section and ('Agent activity by' in line or 'Tempo' in line):
            in_activity_section = False
            continue
        
        # Processar linhas de dados
        if in_activity_section and line and not line.startswith('---'):
            parts = line.split()
            if len(parts) >= 6:
                try:
                    # Tentar extrair dados numéricos
                    agent_name = ' '.join(parts[:-6])
                    tickets_assigned = int(parts[-6])
                    tickets_resolved = int(parts[-5])
                    tickets_reopened = int(parts[-4])
                    tickets_reassigned = int(parts[-3])
                    private_notes = int(parts[-2])
                    responses = int(parts[-1])
                    
                    if agent_name and agent_name != '---':
                        data_entry = PDFData(
                            filename=filename,
                            report_type='agent_performance',
                            generated_date=generated_date,
                            date_range=date_range,
                            agent_name=agent_name,
                            tickets_assigned=tickets_assigned,
                            tickets_resolved=tickets_resolved,
                            tickets_reopened=tickets_reopened,
                            tickets_reassigned=tickets_reassigned,
                            private_notes=private_notes,
                            responses=responses
                        )
                        data_entries.append(data_entry)
                except (ValueError, IndexError):
                    continue
    
    return data_entries

def determine_report_type(filename, text):
    """Determina o tipo de relatório baseado no nome do arquivo e conteúdo"""
    filename_lower = filename.lower()
    
    if 'agent_performance' in filename_lower:
        return 'agent_performance'
    elif 'resolution' in filename_lower and 'response_time' in filename_lower:
        return 'resolution_response_time'
    elif 'sla_reports' in filename_lower:
        return 'sla_reports'
    elif 'customer_analysis' in filename_lower:
        return 'customer_analysis'
    elif 'satisfaction_survey' in filename_lower:
        return 'satisfaction_survey'
    elif 'timesheet_summary' in filename_lower:
        return 'timesheet_summary'
    elif 'tickets_creation' in filename_lower:
        return 'tickets_creation'
    elif 'backlogs' in filename_lower:
        return 'backlogs'
    else:
        return 'unknown'

@pdf_bp.route('/upload', methods=['POST'])
def upload_pdf():
    """Endpoint para upload de arquivos PDF"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'Nenhum arquivo foi enviado'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'Nenhum arquivo selecionado'}), 400
        
        if not file.filename.lower().endswith('.pdf'):
            return jsonify({'error': 'Apenas arquivos PDF são aceitos'}), 400
        
        # Criar diretório de upload se não existir
        upload_dir = os.path.join(current_app.root_path, 'uploads')
        os.makedirs(upload_dir, exist_ok=True)
        
        # Salvar arquivo
        filename = file.filename
        filepath = os.path.join(upload_dir, filename)
        file.save(filepath)
        
        # Extrair texto do PDF
        text = extract_pdf_text(filepath)
        
        # Determinar tipo de relatório
        report_type = determine_report_type(filename, text)
        
        # Processar dados baseado no tipo
        data_entries = []
        if report_type == 'agent_performance':
            data_entries = parse_agent_performance_data(text, filename)
        else:
            # Para outros tipos, criar entrada básica
            data_entry = PDFData(
                filename=filename,
                report_type=report_type
            )
            data_entries = [data_entry]
        
        # Salvar no banco de dados
        for entry in data_entries:
            db.session.add(entry)
        
        db.session.commit()
        
        # Remover arquivo temporário
        os.remove(filepath)
        
        return jsonify({
            'message': f'Arquivo {filename} processado com sucesso',
            'report_type': report_type,
            'entries_created': len(data_entries)
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': f'Erro ao processar arquivo: {str(e)}'}), 500

@pdf_bp.route('/data', methods=['GET'])
def get_data():
    """Endpoint para obter dados com filtros de data"""
    try:
        # Obter parâmetros de filtro
        date_filter = request.args.get('date_filter', '6_months')  # 6_months, 1_month, 7_days
        report_type = request.args.get('report_type', None)
        
        # Calcular data de corte baseada no filtro
        now = datetime.utcnow()
        if date_filter == '7_days':
            cutoff_date = now - timedelta(days=7)
        elif date_filter == '1_month':
            cutoff_date = now - timedelta(days=30)
        else:  # 6_months
            cutoff_date = now - timedelta(days=180)
        
        # Construir query
        query = PDFData.query.filter(PDFData.upload_date >= cutoff_date)
        
        if report_type:
            query = query.filter(PDFData.report_type == report_type)
        
        # Executar query
        data = query.all()
        
        # Converter para dicionário
        result = [item.to_dict() for item in data]
        
        return jsonify({
            'data': result,
            'count': len(result),
            'date_filter': date_filter,
            'cutoff_date': cutoff_date.isoformat()
        }), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao obter dados: {str(e)}'}), 500

@pdf_bp.route('/dashboard-data', methods=['GET'])
def get_dashboard_data():
    """Endpoint para obter dados formatados para dashboard"""
    try:
        date_filter = request.args.get('date_filter', '6_months')
        
        # Obter dados filtrados
        now = datetime.utcnow()
        if date_filter == '7_days':
            cutoff_date = now - timedelta(days=7)
        elif date_filter == '1_month':
            cutoff_date = now - timedelta(days=30)
        else:
            cutoff_date = now - timedelta(days=180)
        
        data = PDFData.query.filter(PDFData.upload_date >= cutoff_date).all()
        
        # Agrupar dados por tipo de relatório
        dashboard_data = {
            'summary': {
                'total_reports': len(data),
                'report_types': len(set([item.report_type for item in data])),
                'date_range': date_filter
            },
            'agent_performance': [],
            'tickets_summary': {
                'total_assigned': 0,
                'total_resolved': 0,
                'total_reopened': 0
            }
        }
        
        # Processar dados de performance de agentes
        agent_data = [item for item in data if item.report_type == 'agent_performance']
        
        for item in agent_data:
            if item.agent_name and item.agent_name != '---':
                dashboard_data['agent_performance'].append({
                    'agent_name': item.agent_name,
                    'tickets_assigned': item.tickets_assigned or 0,
                    'tickets_resolved': item.tickets_resolved or 0,
                    'tickets_reopened': item.tickets_reopened or 0,
                    'resolution_rate': round((item.tickets_resolved or 0) / max(item.tickets_assigned or 1, 1) * 100, 2)
                })
                
                dashboard_data['tickets_summary']['total_assigned'] += item.tickets_assigned or 0
                dashboard_data['tickets_summary']['total_resolved'] += item.tickets_resolved or 0
                dashboard_data['tickets_summary']['total_reopened'] += item.tickets_reopened or 0
        
        return jsonify(dashboard_data), 200
        
    except Exception as e:
        return jsonify({'error': f'Erro ao gerar dados do dashboard: {str(e)}'}), 500

