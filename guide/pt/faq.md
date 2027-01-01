🇺🇸 [English](https://albertosca.github.io/moonlighter/faq/) · 🇧🇷 [Português](faq.md)

# Perguntas frequentes

Respostas diretas às perguntas que as pessoas fazem antes de confiar suas candidaturas a uma ferramenta, e depois soluções para os problemas mais comuns.

## Perguntas

### O moonlighter se candidata por mim?

Não. O moonlighter nunca envia uma candidatura. Ele escaneia, dá nota e rascunha uma folha de respostas completa; você cola as respostas no formulário do empregador e envia por conta própria. Ele nunca abre o formulário e nunca clica em enviar — a automação de browser que um dia fazia isso saiu do produto em 12/08/2026 (veja [Engenharia](engineering.md#deixamos-de-dirigir-o-browser)).

### Ele pode errar uma resposta?

Pode — qualquer LLM pode. O moonlighter reduz o espaço para isso: as respostas são rascunhadas a partir do seu perfil, e o modelo é instruído a responder UNKNOWN quando o seu perfil não lhe dá base, o que volta para você como uma lacuna; perguntas que as guardas reconhecem como de salário, compliance ou dados demográficos recebem o valor que você configurou ou ficam com você, nunca uma resposta rascunhada; e uma resposta de texto livre dirigida a você em vez do empregador vira uma lacuna. Nada disso torna uma resposta rascunhada correta por construção, e é por isso que você revisa toda folha antes de enviar.

### Funciona sem o Claude?

Em parte. As [ferramentas de linha de comando](reference/cli.md) rodam de qualquer shell ou cron job sem o Claude como cliente MCP, e `moonlighter-scan --no-eval` escaneia sem nenhuma chamada de LLM. Dar nota às vagas, rascunhar respostas e classificar respostas de recrutadores precisa de um backend de LLM: o da Anthropic, pelo Claude Code CLI (`llm_backend: cli`) ou pela API (`llm_backend: api`), o do Cursor, pela CLI do Cursor (`llm_backend: cursor`), o da OpenAI, pela CLI do Codex (`llm_backend: codex`), ou qualquer provedor em que você entrou no opencode (`llm_backend: opencode`). O opencode também pode ser o cliente MCP no lugar do Claude: veja a [Instalação](getting-started/install.md).

### O que sai da minha máquina?

Seu pipeline — vagas, respostas rascunhadas, histórico de candidaturas — é um arquivo SQLite local em `MOONLIGHTER_HOME`. O que sai é o que vai para os serviços que você configura. Para o LLM: descrições de vagas, um subconjunto filtrado do seu perfil, os bullets do seu banco de CV quando o [CV sob medida](guides/tailored-cv.md) está ligado e qualquer texto de página que você cole no `prepare_application_from_paste`. Com `cli` ou `api` esse provedor é a Anthropic; com `cursor`, é o Cursor e o modelo da conta; com `codex`, é a OpenAI e o modelo que você nomear; com `opencode`, é o provedor do `provedor/modelo` que você nomear. Além disso: requisições só de leitura aos portais de vagas e, se você ligar o [acompanhamento pelo Gmail](getting-started/gmail.md), seus e-mails recentes, lidos pela API do Gmail e enviados ao LLM para serem classificados. Não existe servidor do moonlighter nem telemetria. O [PRIVACY.md](https://github.com/albertosca/moonlighter/blob/main/PRIVACY.md) (em inglês) tem os detalhes.

### O que uma chamada do opencode envia e guarda?

Cada chamada roda `opencode run` uma vez, num diretório temporário privado, com uma configuração que o moonlighter escreve para aquela chamada: toda ferramenta, servidor MCP, skill e plugin fica negado, a sua própria configuração do opencode e os arquivos `AGENTS.md` não são carregados, e o prompt vai pela entrada padrão. O prompt vai para o provedor que você nomeou em `llm_model` / `eval_model`. O opencode registra cada chamada como uma sessão no próprio banco; o moonlighter apaga essa sessão quando a chamada volta. Uma chamada que estoura o tempo é morta e a saída dela é descartada; o moonlighter nunca lê o id da sessão, e essa sessão fica no histórico do opencode.

## Solução de problemas

- **As ferramentas do moonlighter não aparecem no Claude** — servidores MCP são lidos no início da sessão: reinicie o Claude Code (ou abra uma sessão nova) depois de registrar.
- **`uvx moonlighter` roda uma versão velha** — o uvx faz cache de ambientes; rode `uvx --refresh moonlighter` uma vez depois de um release.
- **O scan não acha nada** — confira o `company_list.yaml`: cada entrada precisa do slug real da empresa no ATS (a parte da URL da página de vagas dela), sob a chave de fonte certa. Teste uma empresa com o `scan_company` antes de escanear tudo.
- **Erros de LLM com `llm_backend: cli`** — o backend padrão chama o [Claude Code CLI](https://claude.ai/code); ele precisa estar instalado e logado. Troque para `llm_backend: api` + `ANTHROPIC_API_KEY` se preferir pagar em créditos de API.
- **Erros de LLM com `llm_backend: cursor`** — a CLI do Cursor (`agent`, ou `cursor-agent`) precisa estar instalada, e o `agent login` feito.
- **Erros de LLM com `llm_backend: codex`** — a CLI `codex` precisa estar instalada e o `codex login` feito com uma conta ChatGPT (login por API key é recusado), e `llm_model` / `eval_model` precisam nomear modelos que essa conta consiga rodar, não ids do Claude. Se o `codex` do seu PATH for um wrapper de shell, o moonlighter roda o primeiro binário `codex` nativo que vier depois no PATH, sem as flags do seu wrapper.
- **Erros de LLM com `llm_backend: opencode`** — a CLI `opencode` precisa estar instalada, o `opencode auth login` feito para o provedor, e `llm_model` / `eval_model` escritos como `provedor/modelo`, do jeito que o `opencode models` lista. Na inicialização o `get_pipeline` avisa quando o opencode não lista um modelo configurado, e quando o seu opencode não é a versão 2.4, em que o isolamento das chamadas do moonlighter foi verificado.
- **As ferramentas do moonlighter não aparecem no opencode** — rode `opencode mcp list`; ele deve mostrar `✓ moonlighter connected`. Uma entrada sem `"protocol": "2026-07-28"` falha no handshake, e uma sem `"codemode": false` esconde as ferramentas atrás da ferramenta `execute` do opencode. O bloco a usar está na Opção C de [Instalação](getting-started/install.md). Se o modelo disser que as ferramentas do moonlighter não existem logo depois de o opencode abrir, a pergunta chegou antes de elas conectarem: pergunte de novo.
- **Avisos de "missing profile / CV"** — peça ao Claude para rodar o `get_pipeline`: além do funil, ele reporta exatamente qual arquivo de configuração falta e onde ele deve ficar.
- **A sincronização do Gmail não faz nada** — o acompanhamento por e-mail é opcional e fica desligado até o `setup_email` completar o fluxo OAuth; veja [Acompanhamento pelo Gmail](getting-started/gmail.md).

Continua travado? [Abra uma discussion](https://github.com/albertosca/moonlighter/discussions) — um relato que inclui o que o `get_pipeline` imprimiu é resolvido mais rápido.

[← Voltar ao README](https://github.com/albertosca/moonlighter/blob/main/README.pt.md)
