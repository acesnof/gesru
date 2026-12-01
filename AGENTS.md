# Cabeçalhos de pesquisa em tabelas

Usar a barra de `/unidade/requisicoes/` como padrão visual da aplicação. Dentro do `card` do Inspinia 4.1.0, colocar numa linha o filtro de ano, quando aplicável, a pesquisa com lupa, o botão «Limpar filtros» e a contagem de registos. Alinhar as ações da página à direita. Os controlos têm a mesma altura e podem passar para a linha seguinte em ecrãs estreitos. A barra fica imediatamente acima da tabela.

Em Requisições, reutilizar `unidade/requisicoes/_barra_tabela.html`. Manter os filtros específicos de cada coluna por baixo do respetivo título e preservar a pesquisa, a contagem e a ordenação existentes.

Nas restantes páginas da Unidade, usar `unidade/_campo_pesquisa_tabela.html` para o campo com lupa e `.unidade-barra-pesquisa` para alinhar os controlos e as ações.
