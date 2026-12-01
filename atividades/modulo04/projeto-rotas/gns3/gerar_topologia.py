"""Gera a topologia da atividade do Modulo 04 (projeto-rotas.gns3project).

Uso (nesta pasta):
    python3 gerar_topologia.py [molde.gns3project] [saida.gns3project]
Padrao: molde = o cenario da aula 14 (roteiros/modulo04/cenarios/14-campus.gns3project),
saida = projeto-rotas.gns3project.

O que sai: so a topologia, cabeada e SEM configuracao (os grupos fazem tudo).
  - RG-1, RG-2, RG-3 (o nucleo, um roteador por regiao) e PR-31 (o roteador de um predio
    da regiao 3): copia da definicao do EXOS do molde (imagem, RAM, portas), com node_id e
    MAC novos e sem disco proprio (o GNS3 cria um disco de fabrica ao ligar);
  - PROVEDOR, PC-21 e PC-31 em VPCS, so com o nome (sem IP);
  - cabos do nucleo RG-1:1-RG-2:1 e RG-1:2-RG-3:1, e o cabo de reserva RG-2:2-RG-3:2, que
    vem SUSPENSO: de fabrica, todas as portas estao na Default e o triangulo seria um laco
    de camada 2 ao ligar;
  - RG-1:3-PROVEDOR (a saida), RG-2:3-PC-21, RG-3:3-PR-31:1 e PR-31:2-PC-31.
Cada execucao gera IDs e MACs novos: depois de publicar, nao regenere sem necessidade.
Testado so na estrutura (GNS3 2.2.61); abrir no GNS3 antes de publicar.
"""
import json, uuid, zipfile, copy, sys, os

aqui = os.path.dirname(os.path.abspath(__file__))
molde_path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    aqui, "..", "..", "..", "..", "roteiros", "modulo04", "cenarios", "14-campus.gns3project")
out_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(aqui, "projeto-rotas.gns3project")
with zipfile.ZipFile(molde_path) as zm:
    molde = json.loads(zm.read([n for n in zm.namelist() if n.endswith('.gns3')][0]))
exos_molde = copy.deepcopy([n for n in molde['topology']['nodes'] if n['node_type'] == 'qemu'][0])

LABEL_STYLE = "font-family: TypeWriter;font-size: 10.0;font-weight: bold;fill: #000000;fill-opacity: 1.0;"
VPCS_TEMPLATE = "19021f99-e36f-394d-b4a1-8aaa902ab9cc"   # template interno do VPCS no GNS3 2.2

macs = set()
def novo_id_com_mac():
    while True:
        nid = str(uuid.uuid4())
        h = nid.replace('-', '')
        mac = f"0c:{h[2:4]}:{h[4:6]}:{h[6:8]}:00:00"   # mesmo padrao do GNS3 (ver o molde)
        if mac not in macs:
            macs.add(mac); return nid, mac

# O nucleo em triangulo (RG-1 em cima, com a saida), o predio abaixo da regiao 3.
EXOS = [("RG-1", 0, -200), ("RG-2", -280, 20), ("RG-3", 280, 20), ("PR-31", 280, 220)]
VPCS = [("PROVEDOR", 0, -390), ("PC-21", -280, 230), ("PC-31", 280, 410)]

nodes, ids = [], {}
console = 5000
for nome, x, y in EXOS:
    n = copy.deepcopy(exos_molde)
    nid, mac = novo_id_com_mac()
    n.update(name=nome, node_id=nid, console=console, x=x, y=y, z=1)
    n['label'] = dict(rotation=0, style=LABEL_STYLE, text=nome, x=-5, y=-25)
    n['properties']['mac_address'] = mac
    nodes.append(n); ids[nome] = nid; console += 2

vpcs_cfg = {}
for nome, x, y in VPCS:
    nid = str(uuid.uuid4())
    nodes.append({
        "compute_id": "vm", "console": console, "console_auto_start": False,
        "console_type": "telnet", "custom_adapters": [], "first_port_name": None,
        "height": 59, "label": dict(rotation=0, style=LABEL_STYLE, text=nome, x=0, y=-25),
        "locked": False, "name": nome, "node_id": nid, "node_type": "vpcs",
        "port_name_format": "Ethernet{0}", "port_segment_size": 0, "properties": {},
        "symbol": ":/symbols/vpcs_guest.svg", "template_id": VPCS_TEMPLATE,
        "width": 65, "x": x, "y": y, "z": 1})
    ids[nome] = nid; console += 2
    vpcs_cfg[nid] = f"set pcname {nome}\n"          # so o nome: sem IP

NOMES_EXOS = {nome for nome, _, _ in EXOS}
def ponta(nome, porta):
    if nome in NOMES_EXOS:          # EXOS: adaptador N = PortN
        return {"adapter_number": porta, "node_id": ids[nome], "port_number": 0,
                "label": dict(rotation=0, style=LABEL_STYLE, text=f"Port{porta}", x=10, y=10)}
    return {"adapter_number": 0, "node_id": ids[nome], "port_number": 0,     # VPCS
            "label": dict(rotation=0, style=LABEL_STYLE, text="Ethernet0", x=10, y=10)}

RESERVA = (("RG-2", 2), ("RG-3", 2))
cabos = [
    (("RG-1", 1), ("RG-2", 1)),             # nucleo
    (("RG-1", 2), ("RG-3", 1)),             # nucleo
    RESERVA,                                # nucleo, reserva: fecha o triangulo
    (("RG-1", 3), ("PROVEDOR", 0)),         # a saida
    (("RG-2", 3), ("PC-21", 0)),
    (("RG-3", 3), ("PR-31", 1)),            # o predio 31
    (("PR-31", 2), ("PC-31", 0)),
]
links = [{"filters": {}, "link_id": str(uuid.uuid4()),
          "link_style": {"color": "#000000", "type": 1, "width": 2},
          "nodes": [ponta(*a), ponta(*b)], "suspend": (a, b) == RESERVA} for a, b in cabos]

nota = "\n".join([
    "Regiao 1 (RG-1): a saida para o provedor",
    "Regiao 2 (RG-2) e regiao 3 (RG-3); PR-31: o predio 31, na regiao 3",
    "RG-2:2 - RG-3:2: cabo de reserva do nucleo (vem suspenso)",
])
drawings = [{
    "drawing_id": str(uuid.uuid4()), "locked": False, "rotation": 0, "x": -480, "y": 330, "z": 2,
    "svg": ('<svg height="60" width="470"><text fill="#000000" fill-opacity="1.0" '
            'font-family="TypeWriter" font-size="10.0" font-weight="bold">' + nota + '</text></svg>')}]

proj = {k: molde[k] for k in molde if k != 'topology'}
proj.update(name="projeto-rotas", project_id=str(uuid.uuid4()), show_interface_labels=True)
proj['topology'] = {"computes": [], "drawings": drawings, "links": links, "nodes": nodes}

with zipfile.ZipFile(out_path, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr("project.gns3", json.dumps(proj, indent=4, ensure_ascii=False))
    z.writestr("README.txt", "Project: 'projeto-rotas'\nAuthor: Thiago Nobrega\n\n"
               "Atividade do Modulo 04: a rede de tres regioes (so a topologia, sem "
               "configuracao)\n")
    for d in ("project-files/images/", "project-files/captures/", "project-files/vpcs/"):
        z.writestr(d, "")
    for nid, cfg in vpcs_cfg.items():
        z.writestr(f"project-files/vpcs/{nid}/startup.vpc", cfg)
print("gerado:", out_path)
