# Harmony

[Demonstração de 60 segundos](docs/harmony-demo.mp4) · [Perfis de CPU, memória, áudio e vídeo](docs/CAPACITY-PROFILES.md)

| Transmissão | Recepção |
|---|---|
| ![Harmony 0.4.2 · VM 1](docs/evidence/client-0.png) | ![Harmony 0.4.2 · VM 8](docs/evidence/client-7.png) |

[Harmony 0.4.2 · WebRTC · 8 VMs · 720p](docs/EXE-WAN-0.4.2.md) · [Screen relay tests](apps/desktop/src/lib/screen-relay.test.ts)

[English overview](README.en.md) · [Fluxo de mídia](docs/P2P-CALLS.md) · [Medições](docs/EXE-WAN-0.4.2.md)

![Teste de voz e vídeo do Harmony 0.4.2 em oito máquinas virtuais](docs/evidence/exe-wan-0.4.2-20261115.png)

[Baixar a prévia 0.4.13 para Windows x64 (.exe)](https://github.com/BersaneV/Harmony/releases/download/v0.4.13/Harmony_0.4.13_x64-setup.exe) · [Notas da versão](https://github.com/BersaneV/Harmony/releases/tag/v0.4.13). O servidor já vem configurado: instale, abra e crie sua conta. Convites podem ser abertos por link no aplicativo ou no navegador. Qualquer pessoa pode criar uma conta com usuário e senha; cada comunidade controla a entrada por seus convites. Consulte os [resultados e limites dos testes](docs/VALIDATION.md).

**Servidor do piloto: https://harmony.go.altare.global**. A instalação nova já usa esse endereço. Para uma instância própria, abra “Usar outro servidor” na tela de acesso; endereços válidos já salvos são preservados. A instância está na Altare Always Free, sem cartão e sem depender do Mac. Contas e comunidades anteriores foram preservadas. [Hospedagem, recursos, operação e limites](docs/HOSTING.md).

Comunidades, conversas e compartilhamento de tela em uma plataforma open source, hospedada por você. Cliente Windows com Tauri 2, React e TypeScript; servidor Rust com SQLite, arquivos locais privados e chamadas WebRTC P2P; LiveKit opcional.

**Versão de desenvolvimento.** A [prova automatizada da 0.4.2 com oito EXEs em VMs Windows e oito IPs UDP públicos](docs/EXE-WAN-0.4.2.md) passou: voz nos oito clientes, sete recepções em 720p a 28,96–28,98 FPS efetivos para alvo de 30 e zero congelamentos na fase sustentada. A resolução escolhida manualmente tem prioridade durante a adaptação. Captura em Windows físico e redes residenciais/5G continuam sem validação. Não há conta obrigatória em serviço pago. Os ensaios posteriores de [1080p60 e 1440p60 com oito EXEs](docs/EXE-WAN-HIGHRES.md) reprovaram a meta de FPS; voz passou em 8/8, mas essas qualidades ainda não estão aprovadas.

## O que já funciona

- Cadastro aberto com usuário e senha, login, sessões rotativas e recuperação administrada, com revogação de sessões.
- Comunidades, canais de texto/voz, membros, cargos personalizados, permissões por canal, amigos, conversas diretas e grupos.
- Chat com histórico persistente SQLite, atualização ao vivo, edição, exclusão, busca, reações, leitura e retry sem mensagens duplicadas.
- Anexos privados com upload/download autorizados e prévia de imagens, GIFs, áudio e vídeo por clique.
- Voz, câmera, tela e áudio da tela com WebRTC P2P, entrando pelo canal sem códigos. Prévia antes de transmitir, controles de resolução 144p–2160p, FPS 15/24/30/60, bitrate e estatísticas efetivas. Perfis de qualidade dependem da máquina e da rede.
- Volume individual, dispositivos, push-to-talk, moderação, temas e administração de contas. Microfone e saída são lembrados entre chamadas. No Windows, “Dispositivos e voz” oferece o ajuste explícito para manter os sons dos outros aplicativos; limitações de Bluetooth clássico são explicadas na mesma tela.
- Executável Tauri com credenciais no cofre do sistema, navegação restrita e build NSIS para Windows.

## Executar

Servidor Linux dedicado com Docker Engine/Compose:

```sh
python3 scripts/configure.py
docker compose up -d --build
```

O gerador cria segredos únicos em `.env`, ignorado pelo Git, e recusa sobrescrever uma configuração existente. A senha inicial é `HARMONY_BOOTSTRAP_PASSWORD`. Banco e arquivos ficam no volume privado `data`; a API escuta em loopback e também serve o cliente web em `http://127.0.0.1:8080`. confira [operação e configuração pública](docs/OPERATIONS.md) antes de abrir a rede.

Cliente de desenvolvimento:

```sh
npm ci
npm run dev
```

Abra a URL informada pelo Vite e conecte ao servidor. No Windows com os [pré-requisitos Tauri](https://v2.tauri.app/start/prerequisites/), `npm run desktop:build -- --bundles nsis` gera o instalador. O build não equivale à homologação de captura em hardware real.

## Verificação e documentação

```sh
cargo fmt --all --check
cargo clippy --workspace --all-targets --locked -- -D warnings
python3 scripts/with-env.py cargo test --workspace --locked -- --include-ignored
npm run typecheck
npm test
npm run build
HARMONY_TEST_STORAGE=1 HARMONY_TEST_MEDIA=1 python3 scripts/with-env.py node scripts/smoke.mjs
```

Os testes de integração exigem serviços locais e usam contas descartáveis. Veja os requisitos e limites em:

- [Arquitetura e diagrama](ARCHITECTURE.md) · [SVG](arquitetura-v1.svg) · [Mermaid](arquitetura-v1.mmd)
- [Contrato de API](docs/API.md) · [Servidor](docs/BACKEND.md) · [Cliente](apps/desktop/README.md)
- [Operação, backup e build](docs/OPERATIONS.md) · [Roadmap](ROADMAP.md)
- [Validação e pendências da versão](docs/VALIDATION.md) · [Oito EXEs Windows 0.4.2: ping, voz e tela](docs/EXE-WAN-0.4.2.md)
- [Revisão de segurança](docs/SECURITY-REVIEW.md) · [Teste de mídia real](docs/MEDIA-RTC-VALIDATION.md)
- [Análise REA do Discord](docs/REA-DISCORD.md)

```mermaid
flowchart LR
  Client[Windows / Web responsivo] -->|HTTPS e WSS| Edge[Caddy]
  Edge --> App[Harmony: API Rust + frontend]
  App --> DB[(SQLite)]
  App --> Files[(Arquivos privados locais)]
  Worker[Worker Rust isolado + FFmpeg] --> DB
  Worker --> Files
  Client <-->|Voz / câmera / tela P2P| Peer[Outros participantes]
  Client -.->|STUN: descobrir rota| STUN[Servidor STUN configurável]
  Edge -.-> SFU[LiveKit / TURN opcional]
  Client <-.->|Modo LiveKit explícito| SFU
```

A arquitetura anterior está preservada no histórico e nos arquivos `arquitetura-v1.*`. O desenho acima representa o perfil simplificado atual. Desde a versão 0.4.0, as chamadas reais usam P2P por padrão, sem prazo de dois minutos. A 0.4.1 corrige a contenção na autorização e passou no ensaio anterior com oito Chromes em um runner Ubuntu, nas condições de [VALIDATION.md](docs/VALIDATION.md). A primeira prova Windows/WAN 0.4.1 reprovou uma tela e permanece registrada. A 0.4.2 prioriza a resolução manual e [passou a nova rodada de oito EXEs externos](docs/EXE-WAN-0.4.2.md), com os limites descritos no relatório. O LiveKit fica no perfil opcional `sfu`. Conexões diretas podem falhar em redes restritivas e o upload cresce por espectador. [Banco/migração](docs/EMBEDDED-DATABASE.md), [arquivos locais](docs/LOCAL-STORAGE.md) e [chamadas P2P](docs/P2P-CALLS.md) detalham os limites.

## Licença e custos

Código próprio sob [Apache-2.0](LICENSE). Dependências mantêm suas licenças. O [inventário de versões/licenças](docs/dependency-licenses.json) e os [avisos de terceiros](apps/desktop/src-tauri/resources/THIRD-PARTY-NOTICES.txt) são gerados a partir dos pacotes fixados; os avisos acompanham o instalador. O projeto não incorpora código ou assets proprietários do Discord/Crystal, não é um cliente alternativo autenticado no Discord e não depende desses serviços para funcionar.

Software sem assinatura não elimina consumo de internet, disco ou energia. Nenhum script provisiona recurso faturável, faz upgrade automático ou contrata hospedagem. Cotas e políticas do host precisam ser aplicadas e medidas antes de liberar o piloto. O conteúdo não é E2EE nesta versão; o administrador da infraestrutura pode acessar dados persistidos. Não há gravação automática de chamadas.

## Worker, personalização e atualizações

A versão0.2.0 acrescenta o worker de mídia privado (miniaturas, metadados e MP4 faststart), temas avançados com imagens/fontes locais e atualizações Windows assinadas com versão vinculada. Consulte [worker](docs/MEDIA-WORKER.md), [personalização](docs/PERSONALIZATION.md) e [updater](docs/UPDATES.md). A versão 0.3.0 reúne API e worker como processos separados no serviço `harmony`. Desde 0.4.0, a implantação padrão usa `harmony` e, no perfil público, `caddy`; `livekit` só é iniciado explicitamente com `--profile sfu`. Requer host Linux com Landlock ABI 3 (kernel 6.2+) e falha antes de abrir a API quando o isolamento não está disponível.
