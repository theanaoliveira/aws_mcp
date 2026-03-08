from fastmcp import FastMCP
from services.hr_service import HRService
from starlette.responses import JSONResponse
import logging
import sys

# Configure logging
logging.basicConfig(
    level=logging.WARNING,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    stream=sys.stdout
)
logger = logging.getLogger(__name__)

hr_service = HRService()
mcp = FastMCP("hr-mcp")

@mcp.custom_route("/health", methods=["GET"])
async def health_check(request):
    return JSONResponse({"status": "healthy", "service": "hr-mcp-server"})

@mcp.tool()
def get_employee_info(cpf: str) -> dict:
    """
    Busca informações detalhadas de um funcionário
    
    Args:
        cpf: CPF do funcionário (apenas números, ex: 12345678900)
    """
    data = hr_service.get_employee(cpf)
    
    if not data:
        return {"error": f"Funcionário com CPF '{cpf}' não encontrado"}
    
    return data

@mcp.tool()
def list_employees() -> dict:
    """
    Lista todos os funcionários da empresa
    
    Returns:
        Lista com informações básicas de todos os funcionários
    """
    employees = hr_service.list_employees()
    
    return {
        "total": len(employees),
        "employees": employees
    }

@mcp.tool()
def get_company_policy(topic: str) -> dict:
    """
    Busca políticas e normas da empresa
    
    Args:
        topic: Tópico da política (ex: jornada, ferias, home_office, beneficios)
    """
    policy = hr_service.get_policy(topic)
    
    if not policy:
        available_topics = hr_service.list_policies()
        return {
            "error": f"Política '{topic}' não encontrada",
            "available_topics": available_topics
        }
    
    return policy

@mcp.tool()
def get_vacation_balance(cpf: str) -> dict:
    """
    Consulta saldo de férias de um funcionário
    
    Args:
        cpf: CPF do funcionário (apenas números, ex: 12345678900)
    """
    balance = hr_service.get_vacation_balance(cpf)
    
    if not balance:
        return {"error": f"Saldo de férias não encontrado para CPF '{cpf}'"}
    
    employee = hr_service.get_employee(cpf)
    
    return {
        "employee_name": employee.get("name") if employee else "Desconhecido",
        "cpf": cpf,
        **balance
    }

@mcp.tool()
def calculate_vacation_days(admission_date: str) -> dict:
    """
    Calcula quantos dias de férias um funcionário tem direito baseado na data de admissão
    
    Args:
        admission_date: Data de admissão no formato YYYY-MM-DD (ex: 2020-01-15)
    """
    return hr_service.calculate_vacation_days(admission_date)

# Export ASGI app for uvicorn (path vazio para usar no mount)
app = mcp.http_app()