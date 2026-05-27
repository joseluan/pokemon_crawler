"""
HTTP Client assíncrono com retry automático, rate limiting e headers rotativos.
Usa aiohttp para requisições não-bloqueantes.
"""

import logging
import random
import curl_cffi

log = logging.getLogger(__name__)

# User-Agents para rotação (evita bloqueios simples)
USER_AGENTS = [
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7_9 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/26.0 Mobile/15E148 Safari/604.1",
    "Mozilla/5.0 (iPhone; CPU iPhone OS 18_7_9 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) CriOS/149.0.7827.26 Mobile/15E148 Safari/604.1",
    "okhttp/5.0.0-alpha.6,EasyPlex (Android 7.1.2; TX2; Android rk322x_box; pt)",
    "okhttp/4.12.0 (Linux; U; Android 15; 24117RN76E MIUI/OS2.0.211.0.VOGEUXM) (mipicks; 6021220; 2594)",
]


class CrawlerPokemon:
    """
    Cliente HTTP assíncrono com:
    - Retry com backoff exponencial
    - Rate limiting via semáforo
    - Rotação de User-Agent
    - Timeout configurável
    - Context manager para gerenciamento de sessão
    """ 

    
    def _get_headers(self) -> dict:
        """Retorna headers com User-Agent rotativo."""
        return {
            "Host": "bulbapedia.bulbagarden.net",
            "User-Agent": random.choice(USER_AGENTS),
            'Connection': 'keep-alive', 
            'sec-ch-ua': '"Chromium";v="148", "Google Chrome";v="148", "Not/A)Brand";v="99"', 
            'sec-ch-ua-mobile': '?0', 
            'sec-ch-ua-platform': '"Windows"', 
            'Upgrade-Insecure-Requests': '1', 
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8,application/signed-exchange;v=b3;q=0.7', 
            'Sec-Fetch-Site': 'none', 
            'Sec-Fetch-Mode': 'navigate', 
            'Sec-Fetch-User': '?1', 
            'Sec-Fetch-Dest': 'document', 
            'Accept-Encoding': 'gzip, deflate, br, zstd', 
            'Accept-Language': 'pt-BR,pt;q=0.9'

        }

    def get_page(self, pokemon_url: str) -> str:
        response = curl_cffi.get(pokemon_url, headers=self._get_headers())
        response.raise_for_status()
        return response.text