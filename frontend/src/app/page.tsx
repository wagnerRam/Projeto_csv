
"use client";

import Image from "next/image";
import { useCallback, useEffect, useState } from "react";
import {
  Activity,
  Bell,
  Camera,
  CheckCircle2,
  ChevronRight,
  CircleHelp,
  ClipboardList,
  FileSpreadsheet,
  Gauge,
  History,
  LayoutDashboard,
  Menu,
  Monitor,
  Play,
  Printer,
  RefreshCw,
  Settings,
  ShieldCheck,
  Square,
  Upload,
  Wifi,
  X,
} from "lucide-react";


const navigation = [
  { label: "Dashboard", icon: LayoutDashboard },
  { label: "Projeto CSV", icon: FileSpreadsheet },
  { label: "Câmera / Verificação", icon: Camera },
  { label: "Equipamento REA", icon: Monitor },
  { label: "Logs e Histórico", icon: History },
  { label: "Configurações", icon: Settings },
];

type EstadoREA = {
  status: string;
  ip: string;
  label_enviado: boolean;
  enviados: string[];
  impressos: string[];
  lidos: string[];
  lido: string | null;
};

function Panel({
  title,
  icon: Icon,
  children,
  action,
}: {
  title: string;
  icon: React.ElementType;
  children: React.ReactNode;
  action?: React.ReactNode;
}) {
  return (
    <section className="min-w-0 rounded-2xl bg-white p-5 shadow-[0_3px_14px_rgba(28,27,24,0.04)] sm:p-6">
      <div className="mb-5 flex items-center justify-between gap-3">
        <div className="flex items-center gap-2.5">
          <Icon size={19} strokeWidth={2} className="text-[#29292c]" />
          <h2 className="text-base font-semibold">{title}</h2>
        </div>
        {action}
      </div>
      {children}
    </section>
  );
}

export default function Home() {
  const [menuOpen, setMenuOpen] = useState(false);
  const [selectedFile, setSelectedFile] = useState("");


  
  const [estado, setEstado] = useState<EstadoREA | null>(null);
  const [apiOnline, setApiOnline] = useState(false);

  const atualizarEstado = useCallback(async () => {
    try {
      const response = await fetch("/api/estado", { cache: "no-store" });

      if (!response.ok) {
        throw new Error("Backend indisponível");
      }

      const data: EstadoREA = await response.json();
      setEstado(data);
      setApiOnline(true);
    } catch {
      setApiOnline(false);
      setEstado(null);
    }
  }, []);

  useEffect(() => {
    void atualizarEstado();

    const intervalo = window.setInterval(() => {
      void atualizarEstado();
    }, 2000);

    return () => window.clearInterval(intervalo);
  }, [atualizarEstado]);

  const conectado = estado?.status === "conectado";

  const indicadores = [
    {
      label: "Códigos enviados",
      value: estado ? estado.enviados.length : "—",
      description: apiOnline ? "Carregados no sistema" : "Backend indisponível",
      icon: Upload,
    },
    {
      label: "Códigos impressos",
      value: estado ? estado.impressos.length : "—",
      description: apiOnline ? "Registrados pelo equipamento" : "Backend indisponível",
      icon: Printer,
    },
    {
      label: "Códigos lidos",
      value: estado ? estado.lidos.length : "—",
      description: apiOnline ? "Capturados pela câmera" : "Backend indisponível",
      icon: Camera,
    },
    {
      label: "Conferência",
      value: estado
        ? `${estado.lidos.length}/${estado.enviados.length}`
        : "—",
      description: "Lidos / enviados",
      icon: ShieldCheck,
    },
  ];

  return (
    <div className="min-h-screen bg-[#f1eee3] text-[#171716]">
      {/* Sidebar desktop */}
      <aside className="fixed inset-y-0 left-0 z-40 hidden w-[250px] flex-col bg-[#2b2b2e] px-4 py-5 text-white lg:flex">
        <div className="mb-8 flex h-[76px] items-center justify-center border-b border-white/10 pb-5">
          <Image
            src="/logo-aleusa.webp"
            alt="Aleusa Brasil"
            width={220}
            height={80}
            priority
            className="h-auto max-h-[68px] w-full object-contain"
          />
        </div>

        <p className="mb-3 px-3 text-[10px] font-semibold uppercase tracking-[0.18em] text-white/40">
          Menu principal
        </p>

        <nav className="flex flex-col gap-1.5">
          {navigation.map((item, index) => {
            const Icon = item.icon;
            const active = index === 0;

            return (
              <a
                key={item.label}
                href="#"
                className={`flex items-center gap-3 rounded-xl px-3 py-3 text-[13px] transition ${active
                  ? "bg-[#c91f26] font-semibold text-white"
                  : "text-white/75 hover:bg-white/10 hover:text-white"
                  }`}
              >
                <Icon size={18} />
                {item.label}
                {active && <ChevronRight size={15} className="ml-auto" />}
              </a>
            );
          })}
        </nav>

        <div className="mt-auto border-t border-white/10 pt-5">
          <div className="flex items-center gap-2 px-2 text-xs text-white/70">
            <span
              className={`size-2 rounded-full ${
                conectado ? "bg-green-400" : "bg-amber-400"
              }`}
            />
            {conectado ? "Equipamento conectado" : "Aguardando conexão"}
          </div>
          <p className="mt-3 px-2 text-[11px] text-white/40">
            Sistema de Controle REA
          </p>
          <p className="mt-1 px-2 text-[11px] text-white/40">
            Versão 1.0.0
          </p>
        </div>
      </aside>

      {/* Menu mobile */}
      {menuOpen && (
        <div className="fixed inset-0 z-50 lg:hidden">
          <button
            aria-label="Fechar menu"
            onClick={() => setMenuOpen(false)}
            className="absolute inset-0 bg-black/50"
          />
          <aside className="absolute inset-y-0 left-0 flex w-[270px] flex-col bg-[#2b2b2e] p-5 text-white shadow-xl">
            <div className="mb-8 flex items-center justify-between">
              <Image
                src="/logo-aleusa.webp"
                alt="Aleusa Brasil"
                width={190}
                height={70}
                className="h-auto w-[190px] object-contain"
              />
              <button onClick={() => setMenuOpen(false)} aria-label="Fechar">
                <X />
              </button>
            </div>
            <nav className="flex flex-col gap-2">
              {navigation.map((item, index) => {
                const Icon = item.icon;
                return (
                  <a
                    href="#"
                    key={item.label}
                    onClick={() => setMenuOpen(false)}
                    className={`flex items-center gap-3 rounded-xl px-3 py-3 text-sm ${index === 0
                      ? "bg-[#c91f26] text-white"
                      : "text-white/75 hover:bg-white/10"
                      }`}
                  >
                    <Icon size={18} />
                    {item.label}
                  </a>
                );
              })}
            </nav>
          </aside>
        </div>
      )}

      {/* Conteúdo */}
      <div className="min-h-screen min-w-0 lg:ml-[250px]">
        <header className="flex min-h-[82px] items-center justify-between gap-4 bg-white px-4 py-4 shadow-[0_2px_10px_rgba(0,0,0,0.025)] sm:px-7">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMenuOpen(true)}
              className="rounded-lg p-2 hover:bg-[#f1eee3] lg:hidden"
              aria-label="Abrir menu"
            >
              <Menu size={22} />
            </button>
            <div>
              <h1 className="text-xl font-bold tracking-tight">Dashboard</h1>
              <p className="mt-1 text-xs text-[#777469]">
                Visão geral da produção e do equipamento
              </p>
            </div>
          </div>

          <div className="hidden items-center gap-5 sm:flex">
            <div className="flex items-center gap-2 text-xs">
              <span
                className={`size-2.5 rounded-full ${
                  conectado ? "bg-green-500" : "bg-amber-400"
                }`}
              />
              <div>
                <p className="font-semibold">TCP</p>
                <p className="text-[#777469]">
                  {conectado ? "Conectado" : "Desconectado"}
                </p>
              </div>
            </div>
            <div className="h-9 w-px bg-[#e1dccb]" />
            <div className="flex items-center gap-2 text-xs">
              <Bell size={18} className="text-[#777469]" />
              <span className="text-[#777469]">Notificações</span>
            </div>
          </div>
        </header>

        <main className="mx-auto max-w-[1600px] space-y-5 p-4 sm:p-6 lg:p-7">
          {/* Indicadores */}
          <div className="grid grid-cols-1 gap-4 min-[480px]:grid-cols-2 2xl:grid-cols-4">
            {indicadores.map((item) => {
              const Icon = item.icon;
              return (
                <div
                  key={item.label}
                  className="flex min-w-0 items-center gap-4 rounded-2xl bg-white p-5 shadow-[0_3px_14px_rgba(28,27,24,0.04)]"
                >
                  <div className="flex size-11 shrink-0 items-center justify-center rounded-xl bg-[#c91f26]/10 text-[#c91f26]">
                    <Icon size={21} />
                  </div>
                  <div className="min-w-0">
                    <p className="text-xs text-[#777469]">{item.label}</p>
                    <p className="mt-1 text-2xl font-bold tabular-nums">
                      {item.value}
                    </p>
                    <p className="mt-1 text-[10px] text-[#999589]">
                      {item.description}
                    </p>
                  </div>
                </div>
              );
            })}
          </div>

          {/* Equipamento e CSV */}
          <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
            <Panel
              title="Status do Equipamento"
              icon={Gauge}
              action={
                <span
                  className={`rounded-full px-3 py-1 text-[11px] font-semibold ${
                    conectado
                      ? "bg-green-50 text-green-700"
                      : "bg-amber-50 text-amber-700"
                  }`}
                >
                  {conectado ? "Conectado" : "Desconectado"}
                </span>
              }
            >
              <div className="space-y-4">
                {[
                  ["Conexão TCP", conectado ? "Conectado" : "Não conectado", Wifi],
                  ["Endereço IP", estado?.ip || "Não informado", Monitor],
                  [
                    "Conteúdo enviado",
                    estado?.label_enviado ? "Enviado ao REA" : "Não enviado",
                    ClipboardList,
                  ],
                  ["Estado do Job", "Não disponibilizado pela API", Play],
                ].map(([label, value, Icon]) => {
                  const RowIcon = Icon as typeof Wifi;
                  return (
                    <div
                      key={label as string}
                      className="flex items-center justify-between gap-3 border-b border-[#f0eee8] pb-3 last:border-0"
                    >
                      <div className="flex items-center gap-2 text-xs font-medium">
                        <RowIcon size={15} className="text-[#777469]" />
                        {label as string}
                      </div>
                      <span className="text-right text-xs text-[#777469]">
                        {value as string}
                      </span>
                    </div>
                  );
                })}
              </div>

              <div className="mt-5 flex flex-wrap gap-2">
                <button
                  disabled
                  className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-[#239653] px-4 py-3 text-xs font-semibold text-white"
                >
                  <Play size={15} /> Start
                </button>
                <button
                  disabled
                  className="flex flex-1 items-center justify-center gap-2 rounded-xl bg-[#c91f26] px-4 py-3 text-xs font-semibold text-white"
                >
                  <Square size={14} /> Stop
                </button>
                <button
                  disabled
                  className="flex items-center justify-center gap-2 rounded-xl bg-[#eeeae1] px-4 py-3 text-xs font-semibold text-[#55534d]"
                >
                  <RefreshCw size={15} /> Reconectar
                </button>
              </div>
              <p className="mt-3 text-[10px] text-[#999589]">
                Controles serão habilitados após integração com o backend.
              </p>
            </Panel>

            <Panel title="Projeto CSV" icon={FileSpreadsheet}>
              <p className="mb-4 text-xs text-[#777469]">
                Selecione o arquivo CSV que contém os códigos a serem
                processados.
              </p>

              <label className="flex min-h-[190px] cursor-pointer flex-col items-center justify-center rounded-xl border-2 border-dashed border-[#d8d3c7] bg-[#faf9f6] p-5 text-center transition hover:border-[#c91f26]/50 hover:bg-[#c91f26]/[0.02]">
                <Upload size={30} className="mb-3 text-[#c91f26]" />
                <span className="text-sm font-semibold">
                  Arraste ou selecione seu arquivo
                </span>
                <span className="mt-1 text-xs text-[#999589]">
                  Formato CSV
                </span>
                <span className="mt-4 rounded-lg bg-[#c91f26] px-5 py-3 text-xs font-semibold text-white">
                  Selecionar arquivo
                </span>
                <input
                  type="file"
                  accept=".csv,text/csv"
                  className="hidden"
                  onChange={(event) =>
                    setSelectedFile(event.target.files?.[0]?.name ?? "")
                  }
                />
              </label>

              {selectedFile && (
                <p className="mt-3 break-all text-xs text-[#55534d]">
                  Arquivo selecionado: <strong>{selectedFile}</strong>
                </p>
              )}
              <p className="mt-3 text-[10px] text-[#999589]">
                A seleção visual está pronta. O processamento será conectado
                à API Python na próxima etapa.
              </p>
            </Panel>
          </div>

          {/* Câmera e produção */}
          <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
            <Panel title="Câmera / Verificação" icon={Camera}>
              <div className="grid gap-4 sm:grid-cols-[1.1fr_1fr]">
                <div className="flex min-h-[190px] flex-col items-center justify-center rounded-xl bg-[#29292c] p-5 text-center text-white">
                  <Camera size={34} className="mb-3 text-white/50" />
                  <p className="text-sm font-medium">Câmera indisponível</p>
                  <p className="mt-2 text-xs text-white/50">
                    Aguardando inicialização da captura
                  </p>
                </div>

                <div className="flex flex-col justify-center gap-4">
                  <div className="rounded-xl bg-[#f1eee3] p-4">
                    <div className="mb-2 flex items-center gap-2 text-xs font-semibold">
                      <CircleHelp size={17} className="text-[#777469]" />
                      Último código lido
                    </div>
                    <p className="break-all text-sm text-[#777469]">
                      {estado?.lido || "Nenhuma leitura disponível"}
                    </p>
                  </div>

                  <div className="flex items-center gap-2 text-xs text-[#777469]">
                    <CheckCircle2 size={17} />
                    {estado && estado.lidos.length > 0
                      ? `${estado.lidos.length} código(s) lido(s)`
                      : "Verificação aguardando leitura"}
                  </div>
                </div>
              </div>
            </Panel>

            <Panel title="Produção" icon={Activity}>
              <div className="flex min-h-[190px] flex-col items-center justify-center rounded-xl bg-[#faf9f6] p-5 text-center">
                <Activity size={32} className="mb-3 text-[#c91f26]/60" />
                <p className="text-sm font-semibold">Sem dados de produção</p>
                <p className="mt-2 max-w-xs text-xs leading-relaxed text-[#999589]">
                  O gráfico será exibido quando recebermos os dados reais de
                  impressão e leitura do equipamento.
                </p>
              </div>
            </Panel>
          </div>

          <footer className="flex flex-wrap items-center justify-between gap-2 px-1 pb-3 text-[11px] text-[#999589]">
            <span>Aleusa Brasil · Sistema de Controle REA</span>
            <span className="flex items-center gap-1.5">
              <span
                className={`size-2 rounded-full ${
                  apiOnline ? "bg-green-500" : "bg-amber-400"
                }`}
              />
              {apiOnline ? "Backend conectado" : "Backend indisponível"}
            </span>
          </footer>
        </main>
      </div>
    </div>
  );
}
