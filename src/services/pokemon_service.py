import requests
from typing import Optional, Dict, Any


class PokemonService:
    """Serviço para integração com a PokeAPI"""
    
    BASE_URL = "https://pokeapi.co/api/v2"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Pokemon-MCP-Service/1.0'
        })
    
    def get_pokemon(self, name_or_id: str) -> Optional[Dict[str, Any]]:
        """Busca informações de um Pokémon por nome ou ID"""
        try:
            response = self.session.get(
                f"{self.BASE_URL}/pokemon/{name_or_id.lower()}",
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException:
            return None
    
    def get_ability(self, name_or_id: str) -> Optional[Dict[str, Any]]:
        """Busca informações de uma habilidade"""
        try:
            response = self.session.get(
                f"{self.BASE_URL}/ability/{name_or_id.lower()}",
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException:
            return None
    
    def get_type(self, name_or_id: str) -> Optional[Dict[str, Any]]:
        """Busca informações de um tipo"""
        try:
            response = self.session.get(
                f"{self.BASE_URL}/type/{name_or_id.lower()}",
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException:
            return None
    
    def search_pokemon(self, limit: int = 20, offset: int = 0) -> Optional[Dict[str, Any]]:
        """Lista Pokémons com paginação"""
        try:
            response = self.session.get(
                f"{self.BASE_URL}/pokemon",
                params={"limit": limit, "offset": offset},
                timeout=10
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException:
            return None
