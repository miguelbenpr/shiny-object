<div align="center">
  <img src="shiny-object/assets/icon.svg" width="96" alt="Shiny Object icon" />

  # Shiny Object

  **Stop chasing ideas. Start finishing projects.**

  An open-source agent skill for overcoming shiny object syndrome and turning unfinished ideas into usable results.

  [![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
  [![GitHub release](https://img.shields.io/github/v/release/Miguelbenijr/shiny-object)](https://github.com/Miguelbenijr/shiny-object/releases)
  ![Languages](https://img.shields.io/badge/languages-English%20%7C%20Español-blue)

  [Download](#download) · [How it works](#how-it-works) · [Installation](#installation) · [Español](#español)
</div>

## Why Shiny Object?

Having ideas is easy. Finishing them is harder. Shiny Object helps an AI agent turn scattered projects into a focused, realistic path toward a deliverable — and work on it rather than simply provide advice.

## How it works

| Step | What the skill helps you do |
| --- | --- |
| Choose | Compare ideas by evidence, personal value, risk and remaining effort. |
| Define | Agree on an observable finish line and a useful first version. |
| Validate | Investigate assumptions that could change the decision. |
| Plan | Work backwards from delivery, checking dependencies, time and budget. |
| Execute | Produce and test concrete work at each milestone. |
| Finish | Check the deliverable, save progress and revisit parked ideas only when appropriate. |

It also helps you resume stalled projects, deal with distractions and decide when stopping is the right choice. It does not diagnose or treat medical conditions.

## Download

| Language | Package | Read the source |
| --- | --- | --- |
| English | [Download .skill](https://github.com/Miguelbenijr/shiny-object/raw/main/shiny-object.skill) | [SKILL.md](shiny-object/SKILL.md) |
| Español | [Descargar .skill](https://github.com/Miguelbenijr/shiny-object/raw/main/shiny-object-es.skill) | [SKILL.md](shiny-object-es/SKILL.md) |

See [Releases](https://github.com/Miguelbenijr/shiny-object/releases) for versioned downloads.

## Installation

Shiny Object is distributed as a skill folder and a packaged `.skill` archive. It is not a standalone application.

- If your AI environment supports importing `.skill` packages, download your language and import it using that environment's skill manager.
- If your environment supports the [Agent Skills](https://agentskills.io/) folder format, copy the complete `shiny-object/` or `shiny-object-es/` directory into its documented skills directory.
- If your environment has no native skill support, you can provide the `SKILL.md` instructions and relevant reference files manually. Some capabilities may be unavailable.

Installation and automatic activation depend on the host. Persistent memory, file access, research, Python execution and other tools are only available if the host provides them. Python 3 is used by the optional planning checker; it has no third-party dependencies.

## Try it

> I have three unfinished projects. Use Shiny Object to help me choose one, define what finished means and start working on it.

> I want to launch a new product, but I keep changing direction. Help me test whether it is worth doing and build a realistic plan.

> Where did we leave off? Resume my active project and help me finish the next pending task.

The skill can keep a project record in available memory or a local `shiny-object.md` file. When neither is available, it can provide a record to save manually.

## Repository structure

```text
shiny-object/
├── shiny-object/          # English skill
│   ├── SKILL.md
│   ├── agents/
│   ├── assets/
│   ├── references/
│   └── scripts/
├── shiny-object-es/       # Spanish skill
├── shiny-object.skill
├── shiny-object-es.skill
├── LICENSE
└── README.md
```

Both versions include research, calendar and delivery guidance, plus an optional Python checker that simulates a specified plan under two duration and cost scenarios. It does not optimize the schedule or predict probabilities. See the [English calendar guide](shiny-object/references/calendar.md) or [Spanish calendar guide](shiny-object-es/references/calendario.md) for executable examples.

## Español

**Deja de saltar de idea en idea. Empieza a terminar proyectos.**

Shiny Object es una skill de código abierto para elegir, validar, planificar y terminar proyectos. Ayuda a definir una entrega concreta, comprobar la viabilidad, avanzar con un objetivo activo y recuperar el trabajo cuando vuelves después de una pausa.

Descarga la [versión española](https://github.com/Miguelbenijr/shiny-object/raw/main/shiny-object-es.skill) o copia la carpeta [`shiny-object-es/`](shiny-object-es/) completa en el directorio de skills de tu entorno compatible. La instalación y las herramientas disponibles dependen del entorno utilizado.

Ejemplo: «Tengo tres proyectos a medias. Usa Shiny Object para ayudarme a elegir uno, definir cuándo estará terminado y empezar a trabajar en él».

## Contributing

Ideas, bug reports and improvements are welcome. Open an [issue](https://github.com/Miguelbenijr/shiny-object/issues) or submit a pull request. When proposing changes, include an example of the problem, the expected behavior and, where relevant, equivalent changes for both language versions.

## License

Released under the [MIT License](LICENSE).

---

**Less brainstorming. More execution.**
