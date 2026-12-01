# YoutubePlus para NVDA

> O YoutubePlus é um complemento para pessoas que gostam de usar o YouTube, mas consideram difícil acessar muitos dos recursos do site, como a leitura dos comentários dos vídeos.
>
> Disponibilizamos esses recursos por meio da interface do NVDA, em um formato fácil de navegar, compatível com atalhos de teclado e totalmente personalizável — sem exigir que você utilize chaves de API ou conecte qualquer conta pessoal ao complemento.
>
> Você pode acompanhar seus canais favoritos e ter a certeza de que verá todos os vídeos publicados por eles, sem que o algoritmo do YouTube filtre o conteúdo.
>
> Também oferecemos um sistema de Favoritos para vídeos, canais e playlists, além de uma lista de vídeos para assistir posteriormente, permitindo salvar conteúdos nos quais você tem interesse, mas ainda não teve tempo de assistir.
>
> Há uma ferramenta de pesquisa de vídeos integrada, que exibe os resultados na mesma interface utilizada em todo o complemento — não se trata apenas de uma caixa de pesquisa que abre o YouTube no navegador.
>
> Também está incluído um recurso de download para salvar vídeos ou arquivos de áudio, embora seja oferecido como uma funcionalidade adicional, e não como o foco principal do complemento. Se sua principal necessidade for baixar conteúdo, existem outros complementos dedicados a essa funcionalidade que você pode explorar.
>
> O único recurso que este complemento não oferece é um reprodutor de vídeo integrado. Acreditamos que o próprio reprodutor web do YouTube já oferece acessibilidade suficiente. Caso você ainda encontre limitações, poderá utilizar outros complementos, como o [browserNav](https://addonstore.nvaccess.org/?channel=stable&language=en&apiVersion=2025.3.2&addonId=browsernav), para melhorar sua experiência.

## Atalhos de teclado e comandos

Este complemento utiliza um sistema de atalhos em camadas para evitar conflitos com outros complementos ou comandos do NVDA.

Pressione **NVDA+Y** para entrar no modo de comandos do YoutubePlus. Em seguida, pressione uma das teclas abaixo para acessar cada recurso ou janela.

**Observação:** Se o atalho principal (`NVDA+Y`) entrar em conflito com outro complemento, você poderá alterá-lo em `NVDA -> Preferências -> Gestos de entrada...`, na categoria "YoutubePlus".

### Teclas disponíveis na camada do YoutubePlus

* a: (adicionar a...) — Abre um submenu que permite escolher onde adicionar o vídeo ou canal atual.
* f: (abrir vídeos favoritos) — Abre a janela de vídeos favoritos.
* c: (abrir canais favoritos) — Abre a janela de canais favoritos.
* p: (abrir playlists favoritas) — Abre a janela de playlists favoritas.
* w: (mostrar lista de reprodução) — Abre a lista de vídeos para assistir posteriormente.
* d: (baixar) — Solicita a confirmação para baixar o vídeo ou somente o áudio.
* e: (pesquisar) — Abre a janela de pesquisa de vídeos.
* q: (pesquisa rápida) — Pesquisa imediatamente no YouTube utilizando o texto selecionado no momento ou o conteúdo da área de transferência, caso nada esteja selecionado, sem abrir primeiro a janela de pesquisa.
* control+h: (histórico de pesquisas) — Abre diretamente a janela de Favoritos na guia Histórico de pesquisas.
* i: (informações) — Abre a janela de detalhes do vídeo.
* t: (mostrar marcações de tempo) — Exibe as marcações de tempo ou capítulos, caso estejam disponíveis.
* g: (obter descrição da miniatura) — Baixa a miniatura do vídeo e a envia para o aplicativo Be My Eyes para obter uma descrição em tempo real.
* m: (abrir gerenciamento de inscrições) — Abre a janela de gerenciamento de inscrições.
* s: (abrir feed de inscrições) — Exibe os vídeos dos canais que você acompanha.
* u: (abrir Gerenciador de Perfis de Usuário) — Abre a janela de gerenciamento de perfis de usuário.
* l: (mostrar comentários) — Exibe os comentários (detalhes explicados abaixo).
* shift+l: (parar monitoramento do chat ao vivo) — Interrompe o monitoramento do chat ao vivo.
* r: (alternar leitura automática do chat ao vivo) — Ativa ou desativa a leitura automática das mensagens recebidas no chat ao vivo. Quando um perfil de voz está sendo utilizado, também interrompe imediatamente a reprodução da voz do chat.
* v: (mostrar chat ao vivo) — Reabre a janela do chat ao vivo caso você a tenha fechado enquanto a transmissão ainda estiver ativa.
* y: (abrir configurações do YoutubePlus) — Abre rapidamente as configurações do NVDA e posiciona o foco na categoria YoutubePlus.
* h: (ajuda) — Abre uma janela que apresenta todos os atalhos disponíveis.

**Observação:** Para comandos que atuam diretamente sobre um vídeo, o complemento verifica primeiro a janela do navegador que está aberta. Se uma página de vídeo do YouTube estiver ativa, será utilizada a URL desse vídeo. Caso nenhuma página de vídeo esteja aberta, o complemento verificará a área de transferência em busca de uma URL do YouTube.

**Em todas as listas do complemento:** pressione NVDA+End (NVDA+Shift+End no layout de notebook) para ouvir a posição da linha atual, por exemplo, "23 de 67". Uma célula cujo texto seja muito longo para ser exibido completamente termina com "(mais...)"; leia o texto completo na caixa somente leitura ao lado da lista.

## Detalhes dos recursos e comandos

### a: (adicionar a...)

Este comando da camada do YoutubePlus envia as informações do vídeo ou canal para o destino selecionado:

* Adicionar aos vídeos favoritos (v)
* Adicionar aos canais favoritos (c)
* Adicionar às playlists favoritas (p)
* Inscrever-se no canal (s)
* Adicionar à lista de reprodução (w)

O complemento verifica primeiro a página atualmente aberta no navegador. Se for uma página de vídeo do YouTube, extrai a URL e processa as informações de acordo com a opção selecionada. Se a página não for um vídeo do YouTube ou não houver um navegador aberto, verifica a área de transferência em busca de uma URL do YouTube.

A maioria dos comandos funciona com qualquer tipo de URL do YouTube, pois o complemento consegue extrair as informações necessárias. Por exemplo, se você estiver em uma página de vídeo e escolher "Adicionar aos canais favoritos", o complemento poderá extrair automaticamente a URL do canal. O mesmo se aplica à inscrição em um canal.

A única exceção são as playlists: você precisa estar com uma página de playlist do YouTube aberta ou ter uma URL válida de playlist do YouTube copiada para a área de transferência.

Quando você adiciona um vídeo aos **Vídeos favoritos** ou à **Lista de reprodução** e já criou categorias nessa guia, uma caixa de diálogo pergunta qual categoria deverá ser utilizada. A última categoria utilizada já estará selecionada. Marque **Não perguntar novamente** para adicionar sempre os vídeos à lista principal, como acontecia anteriormente. Essa pergunta poderá ser reativada nas Configurações.

A pergunta aparece neste menu, no menu **Ação**, na Ação rápida e nos botões **Adicionar novo... da área de transferência**. Ela nunca será exibida quando você não tiver categorias.

### d: (baixar vídeo/áudio)

Este comando abre uma pequena caixa de diálogo perguntando se você deseja baixar o vídeo ou somente o áudio. Você pode definir a pasta de destino e ajustar a qualidade e o formato nas [Configurações](#configurações).

**O download de vídeos requer o FFmpeg.** O YouTube não disponibiliza mais a maioria dos vídeos como um único arquivo contendo vídeo e áudio. Portanto, é necessário utilizar o FFmpeg para combinar os fluxos separados.

O YoutubePlus não inclui o próprio FFmpeg no pacote, para evitar aumentar desnecessariamente o tamanho da configuração do NVDA de cada usuário com uma cópia desse programa.

Se o FFmpeg não for encontrado no sistema durante o download de um vídeo e a ferramenta `winget` do Windows estiver disponível, o YoutubePlus oferecerá a instalação automática do FFmpeg por meio de uma única pergunta com as opções Sim/Não. Após a instalação, o download continuará automaticamente, sem necessidade de reiniciar o NVDA.

Se nem o FFmpeg nem o `winget` estiverem disponíveis, você receberá uma mensagem informando isso e o download será cancelado corretamente.

Por padrão, downloads somente de áudio não precisam do FFmpeg. Ele será necessário apenas se você tiver escolhido um formato de áudio diferente de "Melhor disponível (sem conversão)" nas configurações avançadas de formato abaixo, pois a conversão para outro formato de áudio também utiliza o FFmpeg.

Observe que o recurso de download é oferecido por conveniência e pode apresentar limitações quando utilizado intensivamente. Se precisar baixar grandes quantidades de conteúdo do YouTube, recomendamos outras ferramentas especializadas.

### e: (pesquisar)

Este comando abre uma janela de pesquisa do YouTube. Digite sua consulta no campo de pesquisa e pressione Enter para pesquisar imediatamente.

Você também pode pressionar Tab para ajustar a quantidade de resultados exibidos — o complemento memoriza esse valor para as próximas pesquisas.

O campo de pesquisa é uma caixa combinada que memoriza suas pesquisas anteriores. Pressione a seta para baixo (ou Alt+Seta para baixo) para abrir uma lista de palavras-chave utilizadas anteriormente e selecionar uma delas, sem precisar digitá-la novamente.

Abaixo do campo de consulta, existem quatro filtros que permitem refinar os resultados e podem ser combinados livremente (por exemplo, playlists enviadas neste mês, ordenadas pela quantidade de visualizações):

* **Tipo de conteúdo:** Vídeos (padrão), Canais ou Playlists.
* **Duração:** Qualquer, Curta (menos de 4 minutos), Média (de 4 a 20 minutos) ou Longa (mais de 20 minutos).
* **Data de envio:** Qualquer, Última hora, Hoje, Esta semana, Este mês ou Este ano.
* **Ordenar por:** Relevância (padrão), Data de envio ou Número de visualizações.

Os resultados são exibidos no mesmo formato de [lista de vídeos](#lista-de-vídeos) utilizado em todo o complemento, e não como uma página web do YouTube.

Um resultado do tipo Canal permite abrir ou copiar a URL do canal e apresenta um menu Ação reduzido, sem opções de download, comentários ou outras ações exclusivas de vídeos.

Um resultado do tipo Playlist pode ser expandido para exibir sua própria lista de vídeos, da mesma maneira que uma playlist favorita.

#### Pesquisar dentro de um canal

O campo **Dentro do canal** restringe a pesquisa aos vídeos de um único canal, em vez de pesquisar em todo o YouTube.

Quando esse campo está preenchido, os quatro filtros mencionados anteriormente não se aplicam à página de pesquisa específica do canal e ficam ocultos.

Comece a digitar o nome de um canal e uma lista suspensa sugerirá canais provenientes do Histórico de pesquisas, dos Canais favoritos e dos Canais inscritos.

Se o texto digitado não corresponder a nenhum desses canais (por exemplo, um canal que você nunca pesquisou ou adicionou aos favoritos), o complemento fará uma pesquisa no YouTube e exibirá uma janela de seleção para que você confirme qual canal deseja utilizar. Ele nunca escolherá um canal silenciosamente por conta própria.

Você também pode colar diretamente a URL de um canal, em vez de digitar seu nome.

Outra possibilidade é abrir essa caixa de diálogo com um canal já preenchido: na guia Canal da janela Favoritos, selecione um canal e pressione o botão **Pesquisar neste canal...**.

#### q: (pesquisa rápida)

Uma alternativa mais rápida à janela de pesquisa descrita anteriormente.

Selecione um texto em qualquer aplicativo (ou copie uma consulta para a área de transferência, caso nada esteja selecionado) e pressione Q na camada do YoutubePlus.

O complemento pesquisará imediatamente no YouTube utilizando esse texto e a quantidade de resultados salva na última pesquisa. Não será necessário abrir uma caixa de diálogo nem pressionar outras teclas.

#### Histórico de pesquisas

Todas as pesquisas realizadas — tanto pela janela de pesquisa quanto pela pesquisa rápida — são salvas automaticamente, juntamente com os filtros utilizados, incluindo um canal definido pelo campo "Dentro do canal".

Pressione **Control+H** na camada do YoutubePlus para acessar diretamente a guia Histórico de pesquisas na janela Favoritos. Nela, você poderá:

* Pressionar Enter ou o botão **Pesquisar novamente** para repetir uma pesquisa anterior, utilizando exatamente os mesmos filtros ou o mesmo canal, no caso de uma pesquisa restrita a um canal. Uma pesquisa desse tipo é exibida na lista como "palavra-chave (no Nome do canal)", facilitando sua identificação.
* Pressionar **Nova pesquisa (Alt+N)** para abrir a janela de pesquisa.
* Pressionar Delete ou o botão **Remover** para excluir uma entrada individual.
* Pressionar o botão **Limpar tudo** para apagar todo o histórico.

### i: (informações do vídeo)

Exibe os seguintes detalhes do vídeo atual:

* Título
* Canal
* Duração
* Data de envio
* Visualizações
* Curtidas
* Comentários
* Descrição

### t: (marcações de tempo / capítulos)

Exibe a lista de marcações de tempo ou capítulos do vídeo, caso o criador tenha incluído essas informações.

Se o complemento informar "Nenhum capítulo encontrado neste vídeo", significa simplesmente que o vídeo não possui informações de capítulos.

Essa janela oferece mais praticidade do que ler os capítulos diretamente no navegador:

* Um campo de pesquisa para filtrar a lista de marcações de tempo ou capítulos — os resultados são atualizados instantaneamente, sem precisar pressionar Enter.
* A lista completa é exibida com a descrição de cada seção primeiro, seguida pela sua posição no tempo.
* Uma área de texto somente leitura para ler descrições longas dos capítulos.
* Um botão "Abrir capítulo" — ou pressione Espaço ou Enter — para ir diretamente ao capítulo correspondente no vídeo.
* Botão Copiar título (Alt+C) para copiar o nome do capítulo.
* Botão Copiar URL (Alt+U) para copiar a URL com a marcação de tempo correspondente ao capítulo.
* Botão Exportar (Alt+E) para salvar todas as informações de marcações de tempo e capítulos em um arquivo de texto.

### g: (obter descrição da miniatura)

Baixa uma imagem de miniatura e a envia para o aplicativo **Be My Eyes** para obter uma descrição em tempo real, sem precisar sair do NVDA.

Este comando identifica o contexto automaticamente:

* Descreve a miniatura do vídeo quando você está em uma página de vídeo.
* Descreve o avatar do canal quando você está em uma página de canal.
* Descreve a capa da playlist quando você está em uma página de playlist.

O comando utiliza a mesma ordem de detecção de URLs dos demais comandos: primeiro a janela ativa do navegador e, em seguida, a área de transferência.

Também está disponível no menu Ação do vídeo (somente para miniaturas de vídeos) e como uma Ação rápida configurável (tecla Espaço).

O complemento sempre seleciona a imagem de maior resolução disponibilizada pelo yt-dlp, garantindo que o arquivo enviado ao Be My Eyes seja o melhor possível.

Você também pode solicitar diretamente a descrição do avatar de um canal ou da capa de uma playlist na janela Favoritos, sem precisar abrir a página correspondente em lugar algum. Consulte os botões **Descrever avatar** e **Descrever capa** na seção [Favoritos](#favoritos), abaixo.

**Observação:** É necessário ter o aplicativo [Be My Eyes](https://www.bemyeyes.com/) instalado separadamente no sistema. O complemento não instala nem inclui esse aplicativo.

Se ele não estiver instalado, o YoutubePlus oferecerá a opção de abrir a página do aplicativo na Microsoft Store para que você possa instalá-lo imediatamente.

### Favoritos

Uma janela que exibe seus itens favoritos salvos, divididos em cinco guias por tipo:

* **Vídeo:** Exibe os vídeos salvos, organizados em categorias criadas por você. Uma árvore de categorias fica à esquerda e a lista de vídeos da categoria selecionada fica à direita (consulte [Categorias](#categorias-guias-vídeo-e-lista-de-reprodução), abaixo). Inclui os botões Ação e Copiar para cada item, descritos posteriormente.
* **Canal:** Exibe os canais salvos, acompanhados de um painel com a descrição do canal. Inclui botões para abrir o canal, navegar pelo conteúdo de acordo com o tipo, pesquisar dentro do canal e descrever seu avatar utilizando o Be My Eyes (Alt+D).
* **Playlist:** Exibe as playlists salvas. Pressione Espaço, Enter ou Alt+V para expandir e mostrar todos os vídeos de uma playlist. Inclui o botão Abrir na Web (Alt+W) e o botão Descrever capa (Alt+D), que permite obter uma descrição da imagem de capa da playlist por meio do Be My Eyes.
* **Lista de reprodução:** Exibe os vídeos salvos para assistir posteriormente, utilizando o mesmo layout de árvore de categorias e lista da guia Vídeo, mas com seu próprio conjunto independente de categorias.
* **Histórico de pesquisas:** Exibe todas as pesquisas realizadas, com opções para repetir, remover ou limpar as entradas (consulte [Histórico de pesquisas](#histórico-de-pesquisas), acima).

#### Comandos da janela Favoritos

* Pressione Control+1 até Control+5 para alternar entre as guias.
* Pressione Control+Seta para cima/baixo para reorganizar as guias.
* Pressione Control+C (copiar), Control+X (recortar) ou Control+V (colar) para reorganizar os itens.
  * As guias Vídeos favoritos e Lista de reprodução permitem copiar e mover itens entre si, incluindo itens que estejam dentro de uma categoria. Cada uma dessas guias mantém sua própria lista independente de categorias. Portanto, quando um item é transferido entre elas, será colocado na categoria atualmente selecionada na guia de destino.
  * As guias Canais favoritos e Playlists favoritas permitem apenas mover itens dentro de suas próprias listas.
* Pressione Alt+R ou Delete para remover um item.
* Pressione Alt+N para adicionar um novo item a partir da área de transferência. Nas guias de canais e playlists, a URL precisa corresponder ao tipo da guia.
* Pressione **Alt+O (Ordenar...)** para abrir a caixa de diálogo de ordenação da guia atual — consulte [Ordenação](#ordenação), abaixo.
* O campo de pesquisa filtra os resultados instantaneamente enquanto você digita, sem necessidade de pressionar Enter.

#### Categorias (guias Vídeo e Lista de reprodução)

As guias Vídeo e Lista de reprodução permitem organizar os itens em categorias personalizadas, utilizando uma visualização em árvore à esquerda, separada da lista de itens à direita.

Cada guia mantém suas próprias categorias. Criar uma categoria em uma delas não afeta a outra.

Sempre existe um nó padrão para os itens sem categoria ("Vídeos" na guia Vídeo e "Lista de reprodução" na guia Lista de reprodução).

Com o foco na árvore de categorias:

* Pressione **Control+=** para adicionar uma nova categoria.
* Pressione **F2** para renomear a categoria selecionada.
* Pressione **Delete** para remover a categoria selecionada. Se ela ainda contiver itens, será exibida uma pergunta para decidir se eles deverão ser movidos para o nó padrão ou excluídos juntamente com a categoria.
* Pressione **Control+Shift+Seta para cima** / **Control+Shift+Seta para baixo** para reorganizar a categoria selecionada.
* Pressione Enter ou Tab para mover o foco para a lista de itens da categoria.
* Clique com o botão direito do mouse ou pressione a tecla Aplicativo/Menu para abrir um menu de contexto. Seu conteúdo depende do item selecionado:
  * Um nó de categoria apresenta opções de gerenciamento de categorias (Adicionar/Renomear/Excluir/Mover).
  * O nó padrão apresenta apenas a opção Adicionar categoria.

Com o foco na lista de itens (lado direito), clique com o botão direito do mouse ou pressione a tecla Aplicativo/Menu para abrir o mesmo menu Ação utilizado em todo o complemento (Visualizar informações, Comentários, Baixar, Adicionar a... etc.). Esse menu é independente do menu de contexto das categorias exibido na árvore.

Os comandos Recortar, Copiar e Colar na lista de itens funcionam conforme descrito anteriormente. Ao colar, os itens sempre serão colocados na categoria atualmente selecionada na árvore.

#### Ordenação

O botão **Ordenar... (Alt+O)** está disponível em qualquer guia que possua uma lista ordenável, incluindo Vídeo, Lista de reprodução e Histórico de pesquisas.

Ele abre uma caixa de diálogo com as seguintes opções:

* **Ordenar por:** Campo utilizado para ordenar os itens (Título, Canal, Duração, Data de envio, Data de adição — os campos variam ligeiramente de acordo com a guia).
* **Crescente / Decrescente.**
* **Ordenar somente a categoria atual:** Quando marcado, reorganiza apenas os itens da categoria atualmente selecionada na árvore, deixando todas as outras categorias inalteradas. Essa opção vem desmarcada por padrão, o que significa que a ordenação será aplicada simultaneamente a todas as categorias.
* **Aplicar permanentemente (salvar no arquivo):** Quando marcado, a nova ordem é gravada imediatamente no disco. Quando desmarcado, a ordenação é temporária: altera o que você está visualizando no momento, mas é revertida na próxima vez que a lista for carregada novamente ou quando você realizar uma pesquisa.
* **Limpar ordenação:** Descarta qualquer ordenação temporária e restaura a ordem salva no disco.

#### Lista de vídeos

Nas guias Vídeo e Lista de reprodução, assim como em qualquer outra visualização que apresente uma lista de vídeos, você encontrará os botões **Ação...** e **Copiar...**.

Esses controles são padrão em todas as visualizações de listas de vídeos. O feed de inscrições acrescenta uma opção adicional: "Cancelar inscrição deste canal".

Pressione Enter sobre qualquer item para abrir o vídeo no navegador ou pressione a barra de espaço para executar a ação rápida configurada nas [Configurações](#configurações).

##### Botão Ação

Pressione Alt+A para abrir o menu Ação, que inclui:

* Visualizar informações do vídeo... (i)
* Visualizar comentários / Repetição do chat... (c)
* Visualizar capítulos/Marcações de tempo... (t)
* Obter descrição da miniatura (Be My Eyes)... (g)
* Baixar vídeo (d)
* Baixar áudio (a)
* Adicionar aos vídeos favoritos (f)
* Adicionar aos canais favoritos (f)
* Adicionar à lista de reprodução (w)
* Abrir vídeo no navegador (b)
* Abrir canal no navegador (h)
* Mostrar vídeos do canal (v)
* Mostrar Shorts do canal (s)
* Mostrar transmissões ao vivo do canal (l)
* Mostrar playlists do canal (l)
* Mostrar podcasts do canal (p)

##### Botão Copiar

Pressione Alt+C para abrir o menu Copiar, que inclui:

* Copiar título (t)
* Copiar URL do vídeo (u)
* Copiar nome do canal (c)
* Copiar URL do canal (h)
* Copiar resumo (s)

### Feed de inscrições

Uma janela que exibe os vídeos dos canais que você acompanha por meio do complemento.

Esse recurso é independente das inscrições da sua conta do YouTube: não exige vinculação de contas nem o fornecimento de dados pessoais.

Diferentemente da janela Favoritos, essa visualização utiliza guias padrão divididas por tipo de conteúdo:

* **Todos:** Combina todos os tipos de conteúdo.
* **Vídeo:** Exibe somente vídeos convencionais.
* **Shorts:** Exibe somente vídeos curtos.
* **Ao vivo:** Exibe transmissões ao vivo e suas respectivas gravações.

Além dessas categorias padrão, você pode criar categorias personalizadas e configurar quais canais deverão aparecer em cada uma delas.

#### Comandos do feed de inscrições

* Pressione Control+1 até Control+0 para acessar diretamente uma guia de categoria (até 10 categorias).
* Pressione Control+Seta para cima/baixo para reorganizar as categorias, da mesma maneira que na janela Favoritos.
* Pressione F2 para renomear uma categoria, exceto as quatro categorias padrão.
* Pressione Control+= para adicionar uma nova categoria.
* Pressione Control+- para remover uma categoria, exceto as quatro categorias padrão.
* Utilize os botões Ação e Copiar de cada vídeo ou pressione Enter para abri-lo no navegador.
* Pressione Delete ou Alt+S para marcar um vídeo como assistido. Ele será removido da lista.
* Pressione Control+Delete para marcar todos os vídeos da guia atual como assistidos.

Botões adicionais disponíveis nessa janela:

* **Marcar como assistido (Alt+S):** Remove o vídeo da lista. A tecla Delete também executa essa ação.
* **Adicionar nova inscrição a partir da URL da área de transferência (Alt+N):** Inscreve-se em um canal utilizando a URL copiada para a área de transferência.
* **Atualizar feed (Alt+U):** Executa manualmente uma atualização de todos os canais inscritos. Por padrão, o complemento também atualiza automaticamente o feed sempre que o NVDA é iniciado.

Quando uma atualização termina enquanto a janela está aberta, as listas são atualizadas sem fechar a janela: o foco permanece no mesmo vídeo em cada guia (ou passa para o próximo, caso o vídeo tenha sido marcado como assistido), e o NVDA não anuncia novamente a linha.

* **Mais... (Alt+M):** Abre um submenu com opções adicionais:
  * Marcar todos os vídeos da guia atual como assistidos (Ctrl+Delete) (a).
  * Mostrar todos os vídeos (incluindo os já assistidos) (v) — alterna entre exibir somente vídeos não assistidos e exibir todos os vídeos. Essa configuração é salva automaticamente.
  * Gerenciar inscrições... (m).
  * Adicionar nova categoria... Ctrl+= (c).
  * Renomear categoria atual... F2 (r).
  * Remover categoria atual... Ctrl+-.
  * Limpar todos os vídeos do feed... — remove todos os vídeos do banco de dados sem remover suas inscrições. É útil quando o banco de dados cresce muito e começa a afetar o desempenho do NVDA.

### Gerenciar inscrições

Esta janela exibe todos os canais nos quais você está inscrito.

A primeira seção apresenta a lista de canais, seguida das opções de gerenciamento de cada canal:

* **Filtrar por categoria:** Filtra a lista de canais por categoria. O padrão é "Todas".
* **Atribuir às categorias:** Permite escolher em quais categorias o conteúdo desse canal deverá aparecer.
* **Tipos de conteúdo a buscar:** Permite escolher quais tipos de conteúdo deverão ser atualizados para esse canal (Vídeos, Shorts e Ao vivo). É útil para canais que publicam somente determinados tipos de conteúdo.
* **Visualizar conteúdo... (Alt+C):** Permite navegar pelo conteúdo do canal, da mesma maneira que o botão Ação.
* **Adicionar nova inscrição a partir da área de transferência... (Alt+N):** Inscreve-se em um novo canal utilizando a URL presente na área de transferência.
* **Cancelar inscrição deste canal (Alt+U):** Remove o canal das suas inscrições.
* **Salvar alterações:** **Importante:** você precisa pressionar esse botão antes de fechar a janela. Caso contrário, suas alterações não serão salvas.

### Gerenciador de Perfis de Usuário

Esta janela permite gerenciar seus perfis de usuário.

O complemento acompanha um perfil chamado "default" (padrão).

Você pode adicionar, excluir ou renomear perfis nessa janela. Para alternar entre eles, acesse o painel de Configurações do complemento.

Nessa janela:

* Pressione F2 para renomear o perfil selecionado.
* Pressione Delete para remover o perfil selecionado.

**Observação:** A exclusão de um perfil remove permanentemente todos os dados associados a ele. Todos os vídeos, canais e inscrições salvos nesse perfil serão perdidos.

### l: (mostrar comentários)

Existem três tipos de comentários no YouTube:

* **Comentário:** Comentários convencionais publicados pelos espectadores em vídeos comuns.
* **Chat ao vivo:** Mensagens enviadas durante uma transmissão ao vivo.
* **Repetição do chat ao vivo:** Registro das mensagens do chat de uma transmissão realizada anteriormente, caso o proprietário do canal não tenha removido esse conteúdo.

O YoutubePlus oferece acesso aos três tipos por meio deste comando.

#### Chat ao vivo

Para vídeos que estão sendo transmitidos ao vivo no momento, pressione L e o complemento abrirá uma nova janela exibindo as mensagens recebidas no chat.

Somente as mensagens recebidas depois que você ativar o comando serão exibidas. As mensagens anteriores não serão capturadas.

Você pode fechar essa janela e reabri-la posteriormente utilizando o comando V na camada do YoutubePlus, desde que a transmissão ainda esteja ativa e o NVDA não tenha sido reiniciado.

Pressionar L novamente na mesma transmissão que já está sendo monitorada não reinicia o processo. O complemento simplesmente abre novamente a janela do chat ao vivo ou a traz para primeiro plano, caso já esteja aberta.

Se você pressionar L em outra transmissão ao vivo enquanto uma transmissão já estiver sendo monitorada, o complemento solicitará a confirmação da troca e, em seguida, perguntará se deseja salvar as mensagens coletadas até aquele momento antes de substituí-las.

Utilize o comando R para alternar a leitura em voz alta das novas mensagens recebidas.

Esse recurso funciona bem em transmissões com poucas mensagens. Em transmissões com grande volume de mensagens, pode ser mais conveniente desativar a leitura automática e navegar manualmente pela janela.

Pressione Shift+L para interromper o monitoramento do chat do vídeo atual.

Cinco configurações afetam diretamente esse recurso:

* **Falar automaticamente as mensagens recebidas no chat ao vivo:** Quando marcado, o NVDA lê imediatamente em voz alta as novas mensagens recebidas. É a mesma funcionalidade do comando R, mas salva como preferência padrão.
* **Perfil de voz:** Lê as mensagens recebidas no chat ao vivo utilizando as configurações de voz de um dos perfis de configuração do NVDA, por exemplo, com outro sintetizador. Disponível somente quando a leitura automática está ativada. Os detalhes são apresentados abaixo.
* **Sons de alerta do chat ao vivo:** Reproduz um som quando chega um Super Chat, um Super Sticker ou uma notificação de novo membro. Funciona independentemente de a leitura automática estar ativada. Os detalhes são apresentados abaixo.
* **Intervalo de atualização do chat ao vivo:** Define com que frequência, em segundos, o complemento verifica a chegada de novas mensagens. O padrão é 5 segundos.
* **Limite do histórico de mensagens:** Define a quantidade máxima de mensagens armazenadas na memória durante uma sessão. A janela do chat ao vivo exibe somente as mensagens mais recentes, respeitando esse limite (padrão: 50.000, máximo: 200.000). O complemento mantém todas as mensagens em segundo plano para exportação, até o limite máximo de 200.000, a fim de evitar consumo excessivo de memória.

Quando uma transmissão termina — ou quando o complemento detecta que ela foi encerrada — uma caixa de diálogo será exibida automaticamente perguntando se você deseja exportar todas as mensagens coletadas.

Pressione Sim para salvar o histórico do chat em um arquivo.

##### Perfil de voz

A configuração Perfil de voz permite que o chat ao vivo seja lido com uma voz diferente daquela utilizada normalmente pelo NVDA, por exemplo, com outro sintetizador, como o SAPI 5.

Para utilizá-la, crie um perfil no NVDA (`Menu NVDA -> Perfis de configuração...`) com o sintetizador e as configurações de voz desejados para o chat. Em seguida, selecione esse perfil nas configurações do YoutubePlus.

O perfil será utilizado somente como fonte das configurações de voz. Ele nunca será ativado. Tudo o que o NVDA disser continuará utilizando sua voz habitual.

Escolha "(Nenhum, manter a voz atual)" para desativar esse recurso.

O chat é lido por um sintetizador separado, que funciona paralelamente ao NVDA, de maneira semelhante à reprodução de mídia em segundo plano.

Pressionar teclas, navegar pelas janelas ou qualquer outra fala do NVDA não pausa, interrompe nem cancela a leitura do chat. As duas vozes podem ser ouvidas simultaneamente. Portanto, escolha uma voz claramente diferente para o chat.

Pressione R na camada do YoutubePlus para interromper imediatamente essa reprodução.

As mensagens são lidas uma após a outra.

Em transmissões nas quais as mensagens chegam mais rapidamente do que podem ser lidas, somente as mensagens mais recentes que estão aguardando serão pronunciadas (as 20 mensagens comuns mais recentes).

Todas as mensagens continuam disponíveis na janela do chat ao vivo e no arquivo exportado.

Super Chats, Super Stickers e notificações de novos membros são lidos antes das mensagens comuns e são preservados mesmo quando outras mensagens são ignoradas.

Se o modo de fala do NVDA estiver configurado como desativado, bipes ou fala sob demanda, as mensagens do chat não serão lidas em voz alta. Elas continuarão sendo exibidas na janela do chat ao vivo e em um dispositivo de linha braille.

##### Sons de alerta

Os eventos Super Chat, Super Sticker e Novo membro (quando uma pessoa se torna membro do canal) podem reproduzir sons próprios quando ocorrem.

Escolha nas configurações quais eventos deverão produzir sons.

Os arquivos de áudio utilizados são:

* `superchat.wav`
* `supersticker.wav`
* `membership.wav`

Esses arquivos ficam na pasta `sounds` do complemento.

Se algum arquivo estiver ausente, será reproduzido um bipe em seu lugar.

Os alertas são reproduzidos independentemente de a leitura automática estar ativada. Assim, você pode ouvir os alertas sem precisar acompanhar todas as mensagens.

Quando vários eventos do mesmo tipo acontecem simultaneamente, o som é reproduzido apenas uma vez.

Esses eventos também aparecem na janela do chat ao vivo, como as demais mensagens, identificados como *Super Chat*, *Super Sticker* ou *Novo membro*, e são incluídos no arquivo exportado.

Quando a leitura automática está **desativada**, a mensagem que provocou o alerta é lida em voz alta imediatamente após a reprodução do som, utilizando o perfil de voz, caso você tenha selecionado um.

Dessa maneira, um alerta nunca será apenas um som sem identificação.

Quando a leitura automática está ativada, todas as mensagens já são lidas normalmente, portanto, nenhuma leitura adicional é necessária.

##### Problemas conhecidos

* O perfil de voz inicia um segundo sintetizador paralelamente ao próprio NVDA. Se ele não puder ser iniciado, você receberá uma mensagem e o chat será lido utilizando a voz atual. Alguns sintetizadores podem não oferecer suporte à execução de uma segunda instância.
* Não é recomendável utilizar o mesmo driver de sintetizador para o NVDA e para a voz do chat (por exemplo, Vocalizer nos dois). Alguns drivers compartilham o mecanismo de voz entre instâncias e, em transmissões com mensagens muito rápidas, as duas vozes podem interferir uma na outra. A voz do chat pode ficar silenciosa ou a própria fala do NVDA pode ser afetada. O complemento tenta reiniciar automaticamente a voz do chat. Se ela continuar silenciosa, pressione R duas vezes (desativar e depois ativar novamente). Se a voz do próprio NVDA for afetada, reinicie o NVDA. Escolher um sintetizador diferente para o perfil do chat evita esse problema.
* Transmissões com chats muito rápidos ainda não foram testadas de maneira abrangente. Se o NVDA deixar de responder durante uma transmissão desse tipo, desative o perfil de voz ou desative a leitura automática e leia as mensagens diretamente na janela do chat ao vivo.

#### Comentários / Repetição do chat ao vivo

Em vídeos enviados normalmente ou transmissões arquivadas, você pode acessar os comentários da mesma maneira.

Se tanto a repetição do chat ao vivo quanto os comentários convencionais estiverem disponíveis, uma caixa de diálogo perguntará qual deles você deseja carregar.

Não existe limite para a quantidade de comentários exibidos, embora o carregamento possa demorar em vídeos com muitos comentários.

Os comentários fixados são exibidos primeiro, seguidos por todos os demais, respeitando a ordem de classificação configurada nas Configurações (mais recentes primeiro ou mais antigos primeiro).

#### Seções da janela de comentários

* **Campo de pesquisa:** Digite um texto para filtrar os comentários. Os resultados são atualizados instantaneamente.
* **Caixa combinada de filtros:** Selecione uma opção de filtro. O complemento preencherá automaticamente o campo de pesquisa:
  * Sem filtro — padrão; exibe todos os comentários.
  * Filtrar pelo autor selecionado — exibe somente os comentários do autor selecionado.
  * Mostrar somente Super Chats.
  * Mostrar somente Super Stickers.
  * Mostrar somente Super Thanks.
* **Lista de comentários:** Exibe o nome do autor seguido pela mensagem.
* **Área de texto somente leitura:** Permite percorrer o texto completo do comentário selecionado. É útil quando um comentário é muito longo para ser exibido integralmente na lista.
* **Botão Copiar (Alt+C ou Ctrl+C):** Copia o comentário selecionado.
* **Botão Exportar (Alt+E):** Salva todos os comentários como um arquivo de texto na pasta definida nas Configurações.
* **Campo Valor total de contribuições:** Exibido somente nas repetições do chat ao vivo; apresenta o total de doações realizadas pelos espectadores durante a transmissão.

## Configurações

Acesse as configurações em `NVDA -> Preferências -> Configurações...` e selecione a categoria **"YoutubePlus"**.

* **Perfil ativo:** Seleciona o perfil que será utilizado. É necessário reiniciar o NVDA depois de alternar entre perfis.
* **Botão Gerenciar perfis:** Abre a janela Gerenciador de Perfis de Usuário.
* **Ação rápida (barra de espaço):** Escolhe o que a tecla Espaço executará nas janelas de listas de vídeos. Todas as opções disponíveis no menu Ação podem ser selecionadas.
* **Modo de notificação:** Define como o complemento sinaliza as atividades executadas em segundo plano:
  * *Bipe:* Tons curtos.
  * *Som:* Efeito sonoro.
  * *Silencioso:* Nenhuma notificação sonora (as respostas faladas continuam ocorrendo).
* **Ordem de classificação padrão:** Define se as listas (comentários, vídeos de canais) serão organizadas por **Mais recentes primeiro** ou **Mais antigos primeiro**.
* **Itens a buscar:** Define quantos itens serão recuperados por tipo de conteúdo ao navegar por um canal e durante as atualizações do feed de inscrições. Padrão: 20.
* **Tipos de conteúdo padrão:** Define quais tipos de conteúdo deverão ser buscados para novos canais inscritos: Vídeos, Shorts e/ou Ao vivo.
* **Intervalo de atualização em segundo plano:** Define com que frequência o complemento verifica a existência de novos conteúdos dos canais inscritos. Pode ser desativado ou configurado entre 15 minutos e 24 horas. Por padrão, o complemento também realiza uma atualização automática sempre que o NVDA é iniciado.
* **Perguntar qual categoria utilizar ao adicionar um vídeo aos favoritos ou à lista de reprodução:** Quando marcado (padrão), adicionar um vídeo aos Vídeos favoritos ou à Lista de reprodução exibe uma pergunta sobre a categoria, caso você tenha criado categorias. A opção **Não perguntar novamente** da caixa de diálogo desmarca essa configuração.
* **Falar automaticamente as mensagens recebidas no chat ao vivo:** Quando marcado, o NVDA lê em voz alta as novas mensagens do chat assim que elas chegam.
* **Perfil de voz:** Permite escolher um dos perfis de configuração do NVDA para ler as mensagens recebidas no chat ao vivo. Somente as mensagens do chat ao vivo utilizam as configurações de voz desse perfil (sintetizador, voz, velocidade, entonação e volume). Tudo o que o NVDA disser continuará utilizando sua voz habitual, e o perfil nunca será ativado globalmente.

  As mensagens do chat são lidas por um sintetizador separado. Portanto, o perfil pode utilizar um sintetizador diferente daquele usado pelo próprio NVDA, e pressionar teclas ou ouvir qualquer fala do NVDA não interromperá essa reprodução.

  Escolha "(Nenhum, manter a voz atual)" para desativar esse recurso.

  Essa opção somente estará disponível quando a leitura automática estiver ativada. Ela também será utilizada para ler a mensagem associada a um som de alerta quando a leitura automática estiver desativada.
* **Sons de alerta do chat ao vivo:** Permite escolher quais eventos do chat ao vivo deverão reproduzir sons quando ocorrerem: Super Chat, Super Sticker e Novo membro. Funciona independentemente de a leitura automática estar ativada.

  Quando a leitura automática estiver desativada, a mensagem que provocou o alerta será lida em voz alta após a reprodução do som.
* **Intervalo de atualização do chat ao vivo:** Define com que frequência, em segundos, o complemento verifica a chegada de novas mensagens. Padrão: 5 segundos.
* **Limite do histórico de mensagens:** Define a quantidade máxima de mensagens do chat armazenadas na memória durante uma sessão. Padrão: 50.000; máximo: 200.000.
* **Formato padrão das legendas:** Define o formato dos arquivos de legendas utilizados nos downloads: SRT, VTT, TTML ou TXT (texto simples, sem marcações de tempo).
* **Opções de qualidade e formato de download (Alt+D):** Uma seção expansível, recolhida por padrão. Pressione Alt+D em qualquer lugar da página de Configurações ou acione diretamente essa seção para expandi-la ou recolhê-la. Ela contém:
  * *Qualidade de vídeo preferida:* Melhor disponível ou um limite máximo de resolução, de 2160p até 360p.
  * *Contêiner de vídeo preferido:* MP4, MKV ou WebM.
  * *Qualidade de áudio preferida (durante a conversão):* Melhor disponível ou uma taxa de bits entre 320 e 96 kbps. Aplica-se somente quando o formato de áudio abaixo não estiver definido como "Melhor disponível".
  * *Formato de áudio preferido:* Melhor disponível (sem conversão, padrão — baixa qualquer formato que o YouTube já disponibilize, sem necessidade do FFmpeg) ou conversão para MP3, WAV, M4A/AAC, FLAC, Opus ou Vorbis (OGG). Qualquer uma dessas conversões requer o FFmpeg, assim como acontece nos downloads de vídeos.
* **Método de utilização de cookies (Experimental):** Define de onde o complemento deverá obter os cookies. Isso pode resolver o erro "Faça login para confirmar que você não é um robô" e permitir o acesso a vídeos que exigem sua conta, como seus próprios vídeos privados.

  As opções disponíveis são:
  * *Não utilizar cookies* (padrão).
  * *Firefox (todos os contêineres)*.
  * *Firefox (somente cookies fora dos contêineres)*.

  Utilize a última opção se você tiver vários contêineres do Firefox com cookies do YouTube e o processo de autenticação estiver falhando.

  Somente o Firefox é oferecido porque os cookies dos navegadores baseados no Chromium não podem ser lidos de maneira confiável.

  Primeiro, faça login no YouTube utilizando o Firefox.
  * **Verificar cookies:** Verifica o método selecionado sem salvá-lo. Informa quantos cookies foram encontrados, se os cookies de autenticação do YouTube estão presentes e qualquer mensagem retornada pelo yt-dlp. Pressione Aplicar para utilizar o método.
* **Caminho padrão da pasta de downloads e exportações:** Define a pasta de destino dos vídeos e arquivos de áudio baixados, além dos arquivos de chat exportados.
* **Fazer backup dos dados agora:** Realiza manualmente uma cópia de segurança de todos os dados do perfil ativo. O complemento também executa automaticamente um backup diário em segundo plano.
* **Restaurar dados de um backup:** Exibe uma lista dos backups disponíveis (até os últimos cinco dias), permitindo escolher de qual data deseja restaurar os dados.

## Informações adicionais

Este complemento utiliza duas bibliotecas principais: [pytchat](https://pypi.org/project/pytchat/), para monitoramento do chat ao vivo, e [yt-dlp](https://pypi.org/project/yt-dlp/), para todos os demais acessos aos dados do YouTube.

Agradecemos sinceramente aos desenvolvedores dessas duas bibliotecas.

### Sobre o yt-dlp

O [yt-dlp](https://github.com/yt-dlp/yt-dlp) é uma das ferramentas de código aberto mais poderosas para baixar vídeos e áudios de sites de todo o mundo, oferecendo suporte a mais de 1.000 sites, e não apenas ao YouTube.

É gratuito, de código aberto e mantido ativamente por uma comunidade global, sem anúncios ou malware, diferentemente de muitas ferramentas de download disponíveis em navegadores.

Atualmente, o YouTube exige um ambiente de execução JavaScript e o componente yt-dlp-ejs para preparar os formatos de download de vídeos e áudios.

O complemento inclui ambos (o ambiente de execução QuickJS e o yt-dlp-ejs) e os utiliza durante os downloads.

Os comandos que apenas consultam informações, comentários ou capítulos ignoram essa etapa, mantendo sua execução rápida.

Dito isso, observe as seguintes orientações de utilização:

1. **Uso responsável:** Evite buscar grandes quantidades de dados ou enviar solicitações repetidas em um curto intervalo de tempo. O YouTube pode detectar atividades incomuns e restringir temporariamente o acesso a partir do seu endereço IP.
2. **Direitos autorais e privacidade:** Quaisquer dados ou conteúdos recuperados devem ser utilizados somente para visualização ou análise pessoal. Respeite os Termos de Serviço de cada plataforma e não utilize os dados de maneira que infrinja direitos autorais.
3. **Responsabilidade:** Você é responsável pela maneira como utiliza este software. O desenvolvedor do complemento fornece apenas a interface para acessar os dados do YouTube por meio da biblioteca yt-dlp.

**Dica:** Se precisar processar grandes quantidades de dados, distribua as solicitações ao longo do tempo para manter a estabilidade da conexão e evitar restrições de acesso.
