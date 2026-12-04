
export async function GET() {
  const backendUrl =
    process.env.FLASK_API_URL || "http://127.0.0.1:5000";

  try {
    const response = await fetch(`${backendUrl}/api/estado`, {
      cache: "no-store",
      signal: AbortSignal.timeout(4000),
    });

    const data = await response.json();

    return Response.json(data, {
      status: response.status,
    });
  } catch {
    return Response.json(
      {
        status: "indisponivel",
        ip: "",
        label_enviado: false,
        enviados: [],
        impressos: [],
        lidos: [],
        lido: null,
      },
      { status: 503 }
    );
  }
}
