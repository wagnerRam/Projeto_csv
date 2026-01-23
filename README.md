# Projeto CSV – Comunicação TCP/IP com REA-PI em Python

Este projeto tem como objetivo estudar e implementar a comunicação TCP/IP em Python com o controlador REA-PI, realizando o envio de dados provenientes de um arquivo CSV para impressão, além do monitoramento de eventos retornados pelo controlador.

O foco principal do projeto é compreender o funcionamento de sockets TCP, troca de mensagens XML, controle de conexão, envio sequencial de dados e integração com um webserver para operação e monitoramento.

---

## Objetivo do Projeto

- Implementar comunicação TCP/IP em Python utilizando sockets
- Enviar dados de um arquivo CSV para o controlador REA-PI
- Gerar mensagens XML no padrão REA-JET
- Enviar códigos de forma sequencial, evitando buffers únicos
- Monitorar eventos de impressão retornados pelo controlador
- Registrar logs e gerar relatórios para validação
- Integrar uma interface web para controle e visualização

---

## Tecnologias Utilizadas

- Python 3
- Socket TCP/IP
- XML
- Flask (webserver)
- Pandas (leitura e tratamento de CSV)
- OpenCV e Pyzbar (leitura de QR Code)
- Threads para processamento assíncrono

---

## Comunicação TCP/IP

A comunicação com o controlador REA-PI é realizada via socket TCP, seguindo o protocolo definido pelo fabricante.

### Principais conceitos abordados

- Conexão cliente/servidor
- Handshake inicial
- Envio de mensagens com Content-Length
- Recebimento assíncrono de eventos
- Reconexão em caso de falha de comunicação
- Processamento de mensagens XML

### Funções e chamadas importantes estudadas

- `socket()`
- `connect()`
- `sendall()`
- `recv()`
- `shutdown()`
- `close()`

---

## Processamento de CSV

O projeto lê um arquivo CSV contendo os códigos a serem impressos, localiza automaticamente a coluna correspondente ao código, normaliza os dados e gera:

- Um XML de template no padrão `SETLABELCONTENT`
- Uma lista de códigos para envio sequencial
- Arquivos CSV auxiliares para controle e comparação

---

## Envio Sequencial de Códigos

Ao invés de enviar todos os códigos em um único buffer, o projeto envia cada código individualmente utilizando o comando `ADDLABELCONTENT`.

Essa abordagem permite:

- Interromper o envio em caso de perda de conexão
- Retomar o processo de forma controlada
- Melhor rastreabilidade entre envio, impressão e leitura
- Melhor tratamento de erros

---

## Monitoramento de Eventos do REA-PI

O sistema recebe e processa eventos retornados pelo controlador, como:

- `IMAGESTART`
- `PRINTSTART`
- `PRINTEND`
- `WARNING`
- `ERROR`
- `MESSAGE`

Esses eventos são utilizados para atualizar o estado interno do sistema e correlacionar os códigos enviados com os códigos efetivamente impressos.

---

## Leitura por Câmera e Validação

O projeto integra uma câmera para leitura de QR Code, permitindo comparar o código impresso com o código lido fisicamente.

O resultado da comparação é utilizado para:

- Validação da impressão
- Geração de relatórios
- Identificação de falhas de leitura ou impressão

---

## Relatórios e Logs

O sistema gera automaticamente:

- Logs de comunicação XML recebida
- Relatórios CSV contendo:
  - códigos enviados
  - códigos impressos
  - códigos lidos (SIM / NÃO)

Esses arquivos permitem auditoria e análise do processo de impressão.

---

## Webserver

O projeto utiliza Flask para fornecer uma interface web que permite:

- Upload do arquivo CSV
- Conexão com o controlador REA-PI
- Controle de início e parada do processo
- Visualização do estado do sistema
- Integração com a captura por câmera

---

## Materiais de Estudo

### Documentação e Tutoriais – TCP/IP e Sockets em Python

**Vídeos**

- https://www.youtube.com/watch?v=TTeObciriHg
- https://www.youtube.com/watch?v=BlQbUV_W954
- https://www.youtube.com/watch?v=2nfGscP2qWg
- https://www.youtube.com/watch?v=VhhNlWdLPzA
- https://www.youtube.com/watch?v=3QiPPX-KeSc
- https://www.youtube.com/watch?v=7gek0eCnbHs

**Playlist completa**

- https://www.youtube.com/playlist?list=PLbSzIoFzr3Xn31hQ7lFrPgR8vYVYfxqex

**Leitura técnica**

- https://realpython.com/python-sockets/

---

### Webserver e Dashboards

- https://blog.miguelgrinberg.com/post/the-flask-mega-tutorial-part-ii-templates
- https://realpython.com/tutorials/flask/
- http://flask.palletsprojects.com/en/latest/
- https://github.com/plotly/dash-sample-apps
