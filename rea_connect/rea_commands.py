from rea_connect.messages import montar_mensagem
from rea_connect.tratamento_csv import gerar_xml

def enviar_xml(s, xml):
    s.sendall(montar_mensagem(xml))
    resposta = s.recv(8192).decode("utf-8")
    print(f"resposta: {resposta}")
    return resposta

def enviar_comando(s, comando):
    match comando:
        case "start":
            setjob = """<REA-JET>
            <REA-PI version="3.9">
            <Command name="SETJOB" id="10">
            <Data><Job id="0"/></Data>
            </Command>
            </REA-PI>
            </REA-JET>"""
            enviar_xml(s, setjob)

            startjob = """<REA-JET>
            <REA-PI version="3.9">
            <Command name="STARTJOB" id="1">
            <Data><Job id="0"/></Data>
            </Command>
            </REA-PI>
            </REA-JET>"""
            enviar_xml(s, startjob)

        case "stop":
            stopjob = """<REA-JET>
            <REA-PI version="3.9">
            <Command name="STOPJOB" id="2">
            <Data><Job id="0"/></Data>
            </Command>
            </REA-PI>
            </REA-JET>"""
            enviar_xml(s, stopjob)

        case "info":
            info = """<REA-JET>
            <REA-PI version="3.9">
            <Command name="GETDEVICEINFO" id="5"/>
            </REA-PI>
            </REA-JET>"""
            enviar_xml(s, info)

        case "enviar_csv":
            xml_codigos = gerar_xml()
            enviar_xml(s, xml_codigos)

        case "sair":
            s.close()
            print("Conexão encerrada")
            exit()
