# Documentación de Dominio

Cómo deben consumir las habilidades de ingeniería la documentación de dominio de este repositorio al explorar el código fuente.

## Antes de explorar, lee esto

- **`GLOSSARY.md`** en la raíz del repositorio, o
- **`GLOSSARY-MAP.md`** en la raíz si existe: apunta a un `GLOSSARY.md` por contexto. Lee cada uno que sea relevante para el tema.
- **`docs/adr/`**: lee los ADR que afecten el área en la que estás a punto de trabajar. En repositorios multicontexto, revisa también `src/<contexto>/docs/adr/` para decisiones acotadas al contexto.

Si alguno de estos archivos no existe, **continúa en silencio**. No marques su ausencia ni sugieras crearlos de antemano. La habilidad `/domain-modeling` los crea de forma diferida (lazy) cuando los términos o decisiones se resuelven efectivamente.

## Idioma

Todos los documentos de ADR (`docs/adr/`) y la documentación de dominio deben estar redactados en castellano.

## Estructura de archivos

Repositorio de contexto único (la mayoría de los repositorios):

```
/
├── GLOSSARY.md
├── docs/adr/
│   ├── 0001-event-sourced-orders.md
│   └── 0002-postgres-for-write-model.md
└── src/
```

Repositorio multicontexto (presencia de `GLOSSARY-MAP.md` en la raíz):

```
/
├── GLOSSARY-MAP.md
├── docs/adr/                          ← decisiones a nivel de sistema
└── src/
    ├── ordering/
    │   ├── GLOSSARY.md
    │   └── docs/adr/                  ← decisiones específicas de contexto
    └── billing/
        ├── GLOSSARY.md
        └── docs/adr/
```

## Usa el vocabulario del glosario

Cuando tu salida nombre un concepto de dominio (en el título de un issue, propuesta de refactorización, hipótesis o nombre de test), utiliza el término tal como está definido en `GLOSSARY.md`. No recurras a sinónimos que el glosario evita explícitamente.

Si el concepto que necesitas aún no está en el glosario, es una señal: o estás inventando vocabulario que el proyecto no usa (reconsidéralo) o existe una brecha real (anótala para `/domain-modeling`).

## Señala conflictos con ADR existentes

Si tu propuesta contradice un ADR existente, ponlo de manifiesto explícitamente en lugar de anularlo en silencio:

> _Contradice el ADR-0007 (pedidos con event sourcing), pero merece reabrirse porque…_
