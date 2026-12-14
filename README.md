# Atlas curricular do 5.º ao 9.º ano

[Consultar as matérias por disciplina](CURRICULO.md) ou gerar o atlas interativo para procurar nos objetivos e abrir a página correspondente nos documentos da Direção-Geral da Educação (DGE). O 1.º ciclo fica fora do Atlas.

## Disciplinas por ano

| Disciplina | 5.º | 6.º | 7.º | 8.º | 9.º |
| --- | ---: | ---: | ---: | ---: | ---: |
| Português | 45 | 56 | 42 | 40 | 39 |
| Matemática | 110 | 95 | 131 | 115 | 102 |
| Inglês | 61 | 56 | 46 | 49 | 50 |
| História e Geografia de Portugal | 61 | 66 | — | — | — |
| Ciências Naturais | 37 | 53 | 31 | 35 | 50 |
| História | — | — | 53 | 52 | 51 |
| Geografia | — | — | 25 | 32 | 29 |
| Físico-Química | — | — | 41 | 37 | 33 |
| Educação Física | — | — | 20 | 16 | 21 |
| TIC | — | — | 28 | 22 | 24 |
| Francês | — | — | 11 | 9 | 10 |
| Espanhol | — | — | 29 | 24 | 37 |
| Alemão | — | — | 38 | 30 | 28 |
| Educação Moral e Religiosa Católica | — | — | 24 | 22 | 18 |
| Educação Moral e Religiosa Evangélica | — | — | 38 | 42 | 44 |

O traço indica que o Atlas não tem documento para essa combinação. No 2.º ciclo mantêm-se as cinco disciplinas originais. No 3.º ciclo, História e Geografia têm programas separados. As línguas estrangeiras II e as duas opções de Educação Moral e Religiosa representam percursos distintos.

## Componentes comuns ao 3.º ciclo

Cidadania e Desenvolvimento (54 entradas), Educação Visual (14), Educação Tecnológica (24) e Educação Musical (13) aparecem nos três anos, sem triplicar as 105 entradas. A oferta de Educação Tecnológica e de Educação Musical depende da escola. Em Cidadania, a seleção inclui as dimensões que abrangem simultaneamente o 2.º e o 3.º ciclos. Português Língua Não Materna está organizado por nível de proficiência e fica fora deste índice por ano.

Há 2 363 entradas, das quais 640 vêm do 2.º ciclo e 1 723 do 3.º. Entre as novas, 1 670 são aprendizagens e as restantes são orientações, sugestões e áreas temáticas. A contagem depende da divisão de parágrafos e enumerações. Não representa o número de aulas ou cartões necessários. Os textos vêm das tabelas de operacionalização. Os anexos de obras literárias e de conceitos geográficos do 3.º ciclo ficam acessíveis por ligação direta ao PDF. As 12 ligações editoriais de progressão comparam o 5.º e o 6.º ano.

## Gerar e abrir o atlas

É preciso Python 3.9 ou superior, curl e as ferramentas Poppler `pdftotext` e `pdftohtml`. Em macOS, o pacote Homebrew chama-se `poppler`. Em Debian ou Ubuntu, chama-se `poppler-utils`. A extração foi testada com Poppler 24.02.0 em Ubuntu 24.04.

```sh
git clone https://github.com/hugo-alves/atlas-curricular-2-ciclo.git
cd atlas-curricular-2-ciclo
python3 gerar.py
python3 -m unittest discover -s tests
```

Abre **dist/index.html** no navegador. A pesquisa e a navegação funcionam offline. As referências abrem os PDF da DGE e precisam de internet. O mesmo comando produz **dist/curriculo.json**, com os textos e as relações entre entradas.

Na primeira execução, o gerador descarrega os 56 PDF da DGE, verifica o SHA-256 de cada ficheiro e guarda-os em `.cache/`. Nas execuções seguintes reutiliza os exemplares verificados. Se o documento disponível numa ligação mudar, o comando assinala a diferença antes de gerar o atlas.

## Referências para 2026/27

O manifesto regista a edição de cada documento, incluindo Matemática de 2021, a revisão de História de 2022 e Cidadania e Desenvolvimento de setembro de 2025. Antes de adotar outra edição, verificar as páginas e rever os agrupamentos. [Índice da DGE](https://www.dge.mec.pt/aprendizagens-essenciais-ensino-basico) · [Homologação de 2018](https://diariodarepublica.pt/dr/detalhe/despacho/6944-a-2018-115738779) · [Matemática de 2021](https://diariodarepublica.pt/dr/detalhe/despacho/8209-2021-169831748) · [Calendário anunciado pelo Ministério](https://portugal.gov.pt/pt/gc25/comunicacao/comunicados/meci-vai-reforcar-estudo-de-autores-de-lingua-portuguesa-da-cplp-nos-ensinos-basico-e-secundario)

## Usar os dados

- [Índice estruturado](dados/indice.json) — uma entrada por identificador, com domínio, tema, subtema, tipo e páginas inicial e final. A chave `fonte` remete para o documento no manifesto. As quatro fontes de ciclo usam o sufixo `C` e `ano: null`. As restantes têm ano numérico de 5 a 9.
- [Manifesto de fontes](dados/fontes.json) — disciplina, ano, edição, ligação e assinatura SHA-256 dos 56 documentos.
- [Progressões](dados/progressoes.json) — pares de identificadores do 5.º e 6.º ano e a explicação da ligação.
- [Interface](app/) e [extração](scripts/) — a interface usa HTML, CSS e JavaScript. Os scripts recuperam a coluna dos objetivos, juntam descritores divididos entre páginas e organizam os resultados.

O gerador confere cada identificador, classificação e intervalo de páginas com o índice revisto. Ao atualizar uma edição, é preciso rever as regras de extração e as ligações afetadas.

## Proveniência

Este atlas é um projeto independente de consulta. Os descritores curriculares provêm da Direção-Geral da Educação. A aplicação identifica a disciplina, o ano e a página de origem. Os PDF e o texto integral extraído são obtidos localmente durante a geração. A DGE atribui a si os direitos sobre os seus conteúdos e indica condições para a utilização e a atribuição da fonte. [Política da DGE](https://www.dge.mec.pt/politica-de-privacidade) · [Termos indicados pela DGE](https://creativecommons.org/licenses/by-nc-nd/2.5/pt/)

A inspiração para explorar relações entre aprendizagens veio do [Marble Skill Taxonomy](https://github.com/withmarbleapp/os-taxonomy). A estrutura curricular deste atlas parte dos documentos portugueses.
