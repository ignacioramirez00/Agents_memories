## Qué construir
Implementar un enrutador estructurado de clasificación de intenciones basado en LLM que califique la confianza y derive las consultas de alta confianza directamente a los agentes de dominio, delegando de forma controlada las solicitudes ambiguas (confianza < 70%) a un nodo de aclaración que ofrezca las dos alternativas principales.

## Criterios de aceptación
- [ ] El nodo de enrutador estructurado analiza las solicitudes del usuario asignando una intención (`news`, `portfolio`, `recommend`, `general`, `goodbye`) con una puntuación de confianza (0.0 a 1.0).
- [ ] Una arista condicional redirige las solicitudes con confianza < 0.70 a `clarification_node`.
- [ ] `clarification_node` formula un mensaje presentando las dos opciones candidatas principales al usuario.
- [ ] Pruebas unitarias en `tests/test_router.py` verifican el enrutamiento directo de alta confianza y la activación de la aclaración en baja confianza.

## Bloqueado por
- #1
