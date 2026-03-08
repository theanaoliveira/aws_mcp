# my_mcp_server.py

from fastmcp import FastMCP
from services.pokemon_service import PokemonService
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

pokemon_service = PokemonService()
mcp = FastMCP("aws-mcp")

@mcp.custom_route("/health", methods=["GET"])
async def health_check(request):
    return JSONResponse({"status": "healthy", "service": "mcp-server"})

@mcp.tool()
def get_pokemon_info(name_or_id: str) -> dict:
    """
    Busca informações detalhadas de um Pokémon
    
    Args:
        name_or_id: Nome ou ID do Pokémon (ex: pikachu, 25)
    """
    data = pokemon_service.get_pokemon(name_or_id)
    
    if not data:
        return {"error": f"Pokémon '{name_or_id}' não encontrado"}
    
    return {
        "id": data.get("id"),
        "name": data.get("name"),
        "height": data.get("height"),
        "weight": data.get("weight"),
        "types": [t["type"]["name"] for t in data.get("types", [])],
        "abilities": [a["ability"]["name"] for a in data.get("abilities", [])],
        "stats": {s["stat"]["name"]: s["base_stat"] for s in data.get("stats", [])}
    }


@mcp.tool()
def get_pokemon_ability(ability_name: str) -> dict:
    """
    Busca informações sobre uma habilidade Pokémon
    
    Args:
        ability_name: Nome da habilidade (ex: overgrow, blaze)
    """
    data = pokemon_service.get_ability(ability_name)
    
    if not data:
        return {"error": f"Habilidade '{ability_name}' não encontrada"}
    
    effect = next((e["effect"] for e in data.get("effect_entries", []) if e["language"]["name"] == "en"), "N/A")
    
    return {
        "id": data.get("id"),
        "name": data.get("name"),
        "effect": effect,
        "pokemon": [p["pokemon"]["name"] for p in data.get("pokemon", [])[:10]]
    }


@mcp.tool()
def get_pokemon_type(type_name: str) -> dict:
    """
    Busca informações sobre um tipo Pokémon
    
    Args:
        type_name: Nome do tipo (ex: fire, water, grass)
    """
    data = pokemon_service.get_type(type_name)
    
    if not data:
        return {"error": f"Tipo '{type_name}' não encontrado"}
    
    return {
        "id": data.get("id"),
        "name": data.get("name"),
        "double_damage_to": [t["name"] for t in data.get("damage_relations", {}).get("double_damage_to", [])],
        "double_damage_from": [t["name"] for t in data.get("damage_relations", {}).get("double_damage_from", [])],
        "half_damage_to": [t["name"] for t in data.get("damage_relations", {}).get("half_damage_to", [])],
        "half_damage_from": [t["name"] for t in data.get("damage_relations", {}).get("half_damage_from", [])],
        "no_damage_to": [t["name"] for t in data.get("damage_relations", {}).get("no_damage_to", [])],
        "no_damage_from": [t["name"] for t in data.get("damage_relations", {}).get("no_damage_from", [])]
    }


@mcp.tool()
def search_pokemon_list(limit: int = 20, offset: int = 0) -> dict:
    """
    Lista Pokémons com paginação
    
    Args:
        limit: Número de resultados (padrão: 20, máximo: 100)
        offset: Offset para paginação (padrão: 0)
    """
    if limit > 100:
        limit = 100
    
    data = pokemon_service.search_pokemon(limit, offset)
    
    if not data:
        return {"error": "Erro ao buscar lista de Pokémons"}
    
    return {
        "count": data.get("count"),
        "next": data.get("next"),
        "previous": data.get("previous"),
        "results": data.get("results", [])
    }

# Export ASGI app for uvicorn
app = mcp.http_app()