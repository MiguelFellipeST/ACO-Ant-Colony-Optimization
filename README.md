# Ant Colony Optimization (ACO) - Inteligência Artificial

> 🇺🇸 **English summary**
>
> **Ant Colony Optimization** is a metaheuristic that finds routes in graphs, built for the Artificial Intelligence course. The project includes a visual interface with custom sprites, an R script that generates graphs from 10 to 160 nodes, and an experimental analysis of convergence and runtime.
>
> **Tech:** Python · R · CSV

## Descrição do Projeto
Este documento apresenta o trabalho desenvolvido na disciplina de **Inteligência Artificial**, feito por Miguel Fellipe de Souza Teixeira, como parte do curso de Engenharia de Computação do Instituto Federal de Minas Gerais - Campus Bambuí (IFMG-Bambuí).

O projeto consiste na implementação de uma meta-heurística baseada em **Ant Colony Optimization (ACO)** para resolução de problemas de roteamento/otimização em grafos, acompanhada de visualização gráfica, gerador de grafos em R e análise experimental de convergência e tempo de execução.

## Demonstração
<div align="center">
  <p>Clique na imagem abaixo para assistir ao vídeo de demonstração:</p>

  <a href="https://www.youtube.com/watch?v=3oe5y90-e8g">
    <img src="https://img.youtube.com/vi/3oe5y90-e8g/0.jpg" alt="Demonstração do ACO - Inteligência Artificial">
  </a>
</div>

## Funcionalidades Principais
O sistema inclui as seguintes implementações e recursos:

* Otimização por Colônia de Formigas (ACO): algoritmo meta-heurístico aplicado à busca de rotas em grafos a partir de instâncias em `.csv`
* Visualização e Interface: camada interativa/gráfica em Python utilizando recursos visuais (`sprites/` e `fonte/`) para acompanhar a execução e os resultados
* Geração de Instâncias de Grafos: script em R para geração de grafos sintéticos com diferentes tamanhos (`grafo_10.csv` até `grafo_160.csv`)
* Análise Experimental: geração de gráficos de convergência por grafo e comparativo de tempo de execução

## Arquitetura do Projeto
O código e os artefatos experimentais estão organizados em módulos e pastas específicas:

### Componentes Principais
* **ACO.py:** Implementa a lógica principal da meta-heurística ACO, avaliação de caminhos/custos e atualização de feromônio
* **interface.py:** Gerencia a interface e a apresentação visual da simulação/execução
* **grafosgerados/gerador_grafos.R:** Script em linguagem R responsável por gerar as instâncias de grafos em formato CSV
* **grafosgerados/ e grafo1.csv–grafo3.csv:** Conjuntos de dados de grafos utilizados nos testes e experimentos
* **sprites/ e fonte/:** Assets gráficos (`formiga.png`, `bandeira.png`, `tenda.png`, `seta.png`) e tipografia (`fonte.ttf`) empregados na visualização
* **Gráficos de Resultados (.png):** Arquivos `convergencia_grafo1.png`, `convergencia_grafo2.png`, `convergencia_grafo3.png` e `tempo_execucao.png` com os resultados dos testes

## Tecnologias Utilizadas
* Linguagem de Programação: Python 3.x e R
* Dados e Experimentos: Arquivos CSV e gráficos exportados em PNG
* Recursos Visuais: Sprites em PNG e fonte TrueType (`.ttf`)

## Execução
Para reproduzir ou testar o projeto localmente:

1. **(Opcional) Gerar grafos em R:** Execute `gerador_grafos.R` no R / RStudio para gerar ou atualizar as instâncias em `grafosgerados/`.
2. **Executar o projeto em Python:** Abra o terminal na pasta do projeto e execute:

```bash
python interface.py
```
## Autor

- Miguel Fellipe de Souza Teixeira

---
*Trabalho desenvolvido para a disciplina de Inteligência Artificial - IFMG Campus Bambuí, 2026.*
