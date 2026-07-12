PRD v1.0
AI Project Auditor

Tagline

Your AI Quality Engineer.

Analyze. Prioritize. Improve.

Problema

Projetos desenvolvidos com IA crescem rapidamente.

Mas também acumulam diversos problemas:

funcionalidades incompletas
botões sem ação
loading inconsistente
UX inconsistente
componentes duplicados
telas mortas
código morto
flows quebrados
regressões
mensagens de erro ruins
falta de feedback ao usuário
performance irregular

Hoje não existe uma ferramenta que faça uma auditoria completa antes do desenvolvedor gastar milhares de tokens perguntando:

"Analise meu projeto inteiro."

Objetivo

Criar um Auditor Inteligente capaz de analisar automaticamente um projeto inteiro e responder:

O que está quebrado?

O que está inconsistente?

O que está duplicado?

O que pode melhorar?

O que deve ser corrigido primeiro?

Público
Indie Developers
Startups
SaaS
AI Coding Users
Cursor
Claude Code
OpenCode
Aider
Cline
RooCode
Windsurf
Lovable
Bolt
Unity Developers
Electron Apps
Desktop Apps
Python Apps
Plataformas
Web
Electron
Python
PySide
Qt
React
Vue
Angular
Flutter Web
Next.js
ASP.NET
Unity Web
Unity Desktop
Arquitetura
                AI Project Auditor

                Project Scanner
                       │
        ┌──────────────┼───────────────┐
        │              │               │
 Static Analyzer   Runtime Scanner   UI Scanner
        │              │               │
        └──────────────┼───────────────┘
                       │
             Issue Classification Engine
                       │
        ┌──────────────┼──────────────┐
        │              │              │
     Dashboard      Markdown      HTML Report
Módulo 1
Project Scanner

Detecta automaticamente:

React

Angular

Python

Electron

Unity

Qt

ASP.NET

Flutter

Node

Docker

Git

CI/CD

Módulo 2
Static Analysis

Analisa:

✔ funções nunca chamadas

✔ classes mortas

✔ imports mortos

✔ assets órfãos

✔ imagens duplicadas

✔ componentes repetidos

✔ services duplicados

✔ APIs nunca usadas

✔ código comentado

✔ TODO esquecidos

✔ FIXME

✔ hardcoded strings

✔ secrets

✔ tokens

✔ senhas

✔ dead routes

Módulo 3
Runtime Analysis

Executa automaticamente a aplicação.

Monitora:

CPU

RAM

Leaks

Threads

Exceptions

Logs

Timeouts

Freeze

Crash

FPS

GC

Módulo 4
Smart Explorer

Esse é o coração do sistema.

Ele utiliza Playwright para:

Abrir a aplicação

↓

Explorar menus

↓

Abrir telas

↓

Clicar em todos os botões

↓

Preencher formulários

↓

Executar scans

↓

Voltar

↓

Continuar

O Playwright fornece uma base robusta para automação, snapshots de acessibilidade e integração com testes de acessibilidade usando axe-core.

Para cada botão

Verifica:

✔ respondeu

✔ travou

✔ loading apareceu

✔ spinner apareceu

✔ progresso

✔ toast

✔ snackbar

✔ popup

✔ erro

✔ timeout

✔ botão duplicado

✔ botão sem função

✔ botão invisível

✔ botão inacessível

Módulo 5
UX Auditor

Analisa automaticamente:

Padding

Spacing

Tipografia

Ícones

Responsividade

Feedback

Estados

Hover

Disabled

Loading

Empty States

Dialogs

Navegação

Consistência

Dark Mode

Módulo 6
Functional Auditor

Classifica funcionalidades em:

OK

Incomplete

Broken

Missing Feedback

Duplicated

Deprecated

Experimental
Exemplo
Memory Cleaner

Status:

92%

Problemas:

2

Botão Scan

✔ Funciona

Botão Cancel

✖ Não responde

Progress

✖ Não aparece

Toast

✔ OK
Módulo 7
AI Consistency Engine

Essa é a grande inovação.

Ele aprende padrões do projeto.

Exemplo:

Todos os botões Scan

↓

devem

mostrar spinner

↓

mostrar progresso

↓

desabilitar botão

↓

mostrar toast

↓

mostrar tempo

↓

mostrar resultado

Depois procura automaticamente exceções.

Scan Memory

✔

Scan Cache

✖

Scan Temp

✔

Scan Registry

✖

Módulo 8
Visual Auditor

Screenshot

↓

Comparação

↓

Diferenças

↓

Classificação

Integrações com Playwright e ferramentas de visual regression permitem detectar mudanças de layout e gerar explicações para as diferenças encontradas.

Módulo 9
Accessibility

axe-core

ARIA

Keyboard

Contrast

Screen Reader

Focus

Tab Order

WCAG

A combinação Playwright + axe-core cobre uma grande parte dos problemas automatizáveis de acessibilidade.

Módulo 10
AI Recommendations

Em vez de:

"Seu projeto tem problemas."

Ele gera:

Problema

Botão Scan Cache

Não possui loading.

Impacto

Alto

Correção

Adicionar LoadingOverlay.

Tempo

5 minutos.

Prioridade

P1.
Dashboard
Project Health

92%

UI

89%

UX

74%

Performance

97%

Security

100%

Accessibility

91%

Consistency

68%

Coverage

81%
Relatório
Project Audit

Resumo

312 telas

984 botões

113 dialogs

52 formulários

1.982 funções

──────────────

Problemas

143

──────────────

Alta

12

──────────────

Média

37

──────────────

Baixa

94
Roadmap
v1
Scanner
Playwright
Static Analysis
Dashboard
Markdown
HTML
v2
IA Local (Ollama)
Auto Fix Suggestions
CI/CD
GitHub Action
VS Code Extension
v3
Auto Fix
Auto PR
Auto Test
Auto Refactor
Design System Detection
Unity Support
Electron Support
PySide Support
Stack sugerida
Backend: Python 3.13 + FastAPI
Frontend: React + Tailwind + shadcn/ui
Automação: Playwright
Análise estática: Tree-sitter + Semgrep + Ruff (Python)
Visual Regression: Playwright + pixelmatch
Acessibilidade: axe-core
IA local: Ollama (Qwen, Gemma ou Llama)
Banco: SQLite (local) ou PostgreSQL
Fila de tarefas: Celery ou Dramatiq
Relatórios: Markdown, HTML e PDF
CI/CD: GitHub Actions