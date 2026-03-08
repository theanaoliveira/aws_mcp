from typing import Optional, Dict, Any, List
from datetime import datetime, timedelta


class HRService:
    """Serviço para gestão de RH com dados fake"""
    
    def __init__(self):
        # Dados fake de funcionários
        self.employees = {
            "12345678900": {
                "cpf": "12345678900",
                "name": "João Silva",
                "position": "Desenvolvedor Senior",
                "department": "Tecnologia",
                "admission_date": "2020-01-15",
                "salary": 12000.00,
                "manager": "Maria Santos"
            },
            "98765432100": {
                "cpf": "98765432100",
                "name": "Maria Santos",
                "position": "Tech Lead",
                "department": "Tecnologia",
                "admission_date": "2018-06-01",
                "salary": 18000.00,
                "manager": "Carlos Oliveira"
            },
            "11122233344": {
                "cpf": "11122233344",
                "name": "Ana Costa",
                "position": "Analista de RH",
                "department": "Recursos Humanos",
                "admission_date": "2021-03-10",
                "salary": 8000.00,
                "manager": "Patricia Lima"
            }
        }
        
        # Políticas da empresa
        self.policies = {
            "jornada": {
                "title": "Jornada de Trabalho",
                "content": "A jornada de trabalho é de 8 horas diárias, de segunda a sexta-feira. Horário flexível entre 8h-10h para entrada e 17h-19h para saída. Intervalo de 1 hora para almoço."
            },
            "ferias": {
                "title": "Política de Férias",
                "content": "Funcionários têm direito a 30 dias de férias após 12 meses de trabalho. Férias podem ser divididas em até 3 períodos, sendo um deles de no mínimo 14 dias. Solicitação deve ser feita com 30 dias de antecedência."
            },
            "home_office": {
                "title": "Trabalho Remoto",
                "content": "Modelo híbrido: 3 dias presenciais e 2 dias remotos por semana. Dias remotos devem ser acordados com o gestor. Equipamentos fornecidos pela empresa."
            },
            "beneficios": {
                "title": "Benefícios",
                "content": "Vale refeição: R$ 35/dia, Vale transporte, Plano de saúde (Unimed), Plano odontológico, Gympass, Auxílio home office: R$ 200/mês"
            }
        }
        
        # Saldo de férias (dias disponíveis)
        self.vacation_balance = {
            "12345678900": {"available_days": 25, "used_days": 5, "scheduled": []},
            "98765432100": {"available_days": 30, "used_days": 0, "scheduled": ["2024-07-01 a 2024-07-15"]},
            "11122233344": {"available_days": 18, "used_days": 12, "scheduled": []}
        }
    
    def get_employee(self, cpf: str) -> Optional[Dict[str, Any]]:
        """Busca informações de um funcionário por CPF"""
        return self.employees.get(cpf)
    
    def list_employees(self) -> List[Dict[str, Any]]:
        """Lista todos os funcionários"""
        return list(self.employees.values())
    
    def get_policy(self, topic: str) -> Optional[Dict[str, str]]:
        """Busca política da empresa por tópico"""
        return self.policies.get(topic.lower())
    
    def list_policies(self) -> List[str]:
        """Lista todos os tópicos de políticas disponíveis"""
        return list(self.policies.keys())
    
    def get_vacation_balance(self, cpf: str) -> Optional[Dict[str, Any]]:
        """Busca saldo de férias de um funcionário"""
        return self.vacation_balance.get(cpf)
    
    def calculate_vacation_days(self, admission_date: str) -> Dict[str, Any]:
        """Calcula dias de férias disponíveis baseado na data de admissão"""
        try:
            admission = datetime.strptime(admission_date, "%Y-%m-%d")
            today = datetime.now()
            months_worked = (today.year - admission.year) * 12 + (today.month - admission.month)
            
            # 30 dias a cada 12 meses
            full_periods = months_worked // 12
            available_days = full_periods * 30
            
            # Dias proporcionais do período atual
            remaining_months = months_worked % 12
            proportional_days = (remaining_months * 30) // 12
            
            return {
                "admission_date": admission_date,
                "months_worked": months_worked,
                "full_vacation_periods": full_periods,
                "available_days": available_days,
                "proportional_days": proportional_days,
                "total_days": available_days + proportional_days
            }
        except ValueError:
            return {"error": "Data de admissão inválida. Use formato YYYY-MM-DD"}
