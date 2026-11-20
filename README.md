# Atlas curricular do 2.º ciclo

Consulta as Aprendizagens Essenciais de Português, Matemática, Inglês, História e Geografia de Portugal e Ciências Naturais do 5.º e do 6.º ano em Portugal. Podes [explorar o índice aqui no GitHub](CURRICULO.md) ou gerar o atlas interativo para pesquisar nos descritores, comparar os dois anos e abrir a página de origem de cada entrada.

| Disciplina | 5.º ano | 6.º ano |
| --- | ---: | ---: |
| Português | 45 | 56 |
| Matemática | 110 | 95 |
| Inglês | 61 | 56 |
| História e Geografia de Portugal | 61 | 66 |
| Ciências Naturais | 37 | 53 |

As 640 entradas incluem 625 aprendizagens, duas áreas temáticas, duas sugestões e onze referências de leitura. Os totais refletem a forma de organizar os documentos. As 12 ligações de progressão são propostas editoriais para comparar objetivos dos dois anos.

## Gerar e abrir o atlas

É preciso Python 3.9 ou superior, curl e as ferramentas Poppler `pdftotext` e `pdftohtml`. Em macOS, o pacote Homebrew chama-se `poppler`. Em Debian ou Ubuntu, chama-se `poppler-utils`. A extração foi testada com Poppler 26.01.0.

```sh
git clone https://github.com/hugo-alves/atlas-curricular-2-ciclo.git
cd atlas-curricular-2-ciclo
python3 gerar.py
```

Abre **dist/index.html** no navegador. A pesquisa e a navegação funcionam offline. As referências abrem os PDF da DGE e precisam de internet. O mesmo comando produz **dist/curriculo.json**, com os textos e as relações entre entradas.

Na primeira execução, o gerador descarrega os dez PDF da DGE, verifica o SHA-256 de cada ficheiro e guarda-os em `.cache/`. Nas execuções seguintes reutiliza os exemplares verificados. Se o documento disponível numa ligação mudar, o comando assinala a diferença antes de gerar o atlas.

## Referências para 2026/27

Para estas disciplinas e anos, as referências são as Aprendizagens Essenciais homologadas em 2018 e a revisão de Matemática homologada em 2021. O Ministério prevê a aplicação das versões finais da revisão em curso a partir de 2027/28. [Índice da DGE](https://www.dge.mec.pt/aprendizagens-essenciais-ensino-basico) · [Homologação de 2018](https://diariodarepublica.pt/dr/detalhe/despacho/6944-a-2018-115738779) · [Matemática de 2021](https://diariodarepublica.pt/dr/detalhe/despacho/8209-2021-169831748) · [Calendário anunciado pelo Ministério](https://portugal.gov.pt/pt/gc25/comunicacao/comunicados/meci-vai-reforcar-estudo-de-autores-de-lingua-portuguesa-da-cplp-nos-ensinos-basico-e-secundario)

## Usar os dados

- [Índice estruturado](dados/indice.json) — uma entrada por identificador, com domínio, tema, subtema, tipo e páginas inicial e final. A chave `fonte` remete para o documento no manifesto.
- [Manifesto de fontes](dados/fontes.json) — disciplina, ano, edição, ligação e assinatura SHA-256 dos dez documentos.
- [Progressões](dados/progressoes.json) — pares de identificadores do 5.º e 6.º ano e a explicação da ligação.
- [Interface](app/) e [extração](scripts/) — a interface usa HTML, CSS e JavaScript. Os scripts recuperam a coluna dos objetivos, juntam descritores divididos entre páginas e organizam os resultados.

O gerador confere cada identificador, classificação e intervalo de páginas com o índice revisto. Ao atualizar uma edição, é preciso rever as regras de extração e as ligações afetadas.

## Proveniência

Este atlas é um projeto independente de consulta. Os descritores curriculares provêm da Direção-Geral da Educação. A aplicação identifica a disciplina, o ano e a página de origem. Os PDF e o texto integral extraído são obtidos localmente durante a geração. A DGE atribui a si os direitos sobre os seus conteúdos e indica condições para a utilização e a atribuição da fonte. [Política da DGE](https://www.dge.mec.pt/politica-de-privacidade) · [Termos indicados pela DGE](https://creativecommons.org/licenses/by-nc-nd/2.5/pt/)

A inspiração para explorar relações entre aprendizagens veio do [Marble Skill Taxonomy](https://github.com/withmarbleapp/os-taxonomy). A estrutura curricular deste atlas parte dos documentos portugueses.
