# Sistema de Automação Industrial

Aplicação em Python para preparar filas de códigos a partir de arquivos CSV, comunicar-se com um controlador industrial por TCP/IP e acompanhar o processo de impressão e validação por QR Code.

## Funcionalidades

- Importação e validação de arquivos CSV.
- Identificação da coluna que contém os códigos (automática ou informada pelo operador).
- Geração de template XML e preparação da fila sequencial.
- Comunicação TCP/IP com controlador industrial.
- Envio de comandos e acompanhamento de eventos.
- Captura de QR Codes por câmera.
- Dashboard web para acompanhar códigos enviados, impressos e lidos.
- Geração de relatório local de comparação.

## Tecnologias

- Python 3.10+
- Flask
- Pandas
- lxml
- Socket TCP/IP
- OpenCV e Pyzbar
- XML
- Threads

## Estrutura

```text
.
├── main.py
├── requirements.txt
├── .env.example
├── rea_connect/
│   ├── captura_qr.py
│   ├── connect_client.py
│   ├── messages.py
│   ├── rea_commands.py
│   ├── rea_manager.py
│   └── tratamento_csv.py
└── webserver/
    ├── app.py
    └── templates/
```

## Instalação

1. Crie e ative um ambiente virtual:

   ```bash
   python -m venv .venv
   ```

   Windows:

   ```powershell
   .venv\\Scripts\\Activate.ps1
   ```

   Linux/macOS:

   ```bash
   source .venv/bin/activate
   ```

2. Instale as dependências:

   ```bash
   pip install -r requirements.txt
   ```

3. Copie `.env.example` para `.env` e ajuste os endereços locais:

   ```env
   CONTROLLER_HOST=IP_DO_CONTROLADOR
   CONTROLLER_PORT=22171
   FLASK_HOST=127.0.0.1
   FLASK_PORT=5000
   CAMERA_URL=http://IP_DA_CAMERA:4747/video
   ```

4. Execute:

   ```bash
   python main.py
   ```

5. Acesse `http://127.0.0.1:5000`.

## Uso básico

1. Abra a página **Projeto CSV**.
2. Informe o IP do controlador e conecte.
3. Selecione um arquivo CSV. A coluna de códigos é identificada automaticamente quando contém a palavra "CODIGO"; caso contrário, informe o nome exato no campo correspondente.
4. Processe o arquivo e confira a quantidade de códigos carregados.
5. Envie a fila ao controlador e utilize os comandos de início/parada conforme o procedimento operacional do equipamento.
6. Inicie a captura da câmera e acompanhe a validação no dashboard.

## Observações importantes

- O sistema deve ser executado em uma estação autorizada e na mesma rede do controlador e da câmera.
- Não publique arquivos CSV reais, códigos de produção, endereços IP internos, logs de comunicação ou configurações locais.
- Os arquivos de execução são gerados localmente e estão excluídos do versionamento pelo `.gitignore`.
- A comunicação com o equipamento precisa ser validada no ambiente físico antes de qualquer uso operacional.
- A biblioteca Pyzbar pode exigir a instalação do componente nativo ZBar no sistema operacional.

## Status

Projeto em evolução. As rotinas de interface, configuração e validação de CSV foram organizadas; a comunicação TCP/IP e o fluxo de impressão ainda exigem testes integrados com o controlador e a câmera.
