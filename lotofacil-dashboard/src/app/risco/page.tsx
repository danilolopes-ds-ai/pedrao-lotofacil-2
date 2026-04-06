"use client";

import { useEffect, useState } from "react";
import { Navbar } from "@/components/Navbar";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { AlertTriangle, ShieldCheck } from "lucide-react";
import { Badge } from "@/components/ui/badge";

interface ProbabilidadeAcerto {
  pontos: number;
  probabilidadePercentual: number;
  mensagem?: string;
}

interface AnaliseRiscoData {
  jogoAnalisado: number[] | string;
  probabilidadesAcerto: ProbabilidadeAcerto[];
  nota: string;
}

interface RiscoPageData {
  analiseRisco: AnaliseRiscoData;
}

export default function RiscoPage() {
  const [data, setData] = useState<RiscoPageData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch("/data/dashboard_data.json")
      .then((res) => {
        if (!res.ok) {
          throw new Error(`HTTP error! status: ${res.status}`);
        }
        return res.json();
      })
      .then((jsonData) => {
        setData({
          analiseRisco: jsonData.analiseRisco || 
            { jogoAnalisado: [], probabilidadesAcerto: [], nota: "Dados não disponíveis." }
        });
        setLoading(false);
      })
      .catch((err) => {
        console.error("Erro ao carregar dados para Análise de Risco:", err);
        setError("Não foi possível carregar os dados de análise de risco. Verifique o console.");
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="flex flex-col min-h-screen">
        <Navbar />
        <main className="flex-grow container mx-auto px-4 py-8 flex justify-center items-center">
          <p>Carregando dados de análise de risco...</p>
        </main>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col min-h-screen">
        <Navbar />
        <main className="flex-grow container mx-auto px-4 py-8 flex flex-col justify-center items-center">
          <AlertTriangle className="w-12 h-12 text-red-500 mb-4" />
          <p className="text-red-500 text-center">{error}</p>
        </main>
      </div>
    );
  }

  if (!data || !data.analiseRisco) {
    return (
      <div className="flex flex-col min-h-screen">
        <Navbar />
        <main className="flex-grow container mx-auto px-4 py-8 flex justify-center items-center">
          <p>Nenhum dado de análise de risco para exibir.</p>
        </main>
      </div>
    );
  }

  const { jogoAnalisado, probabilidadesAcerto, nota } = data.analiseRisco;

  return (
    <div className="flex flex-col min-h-screen">
      <Navbar />
      <main className="flex-grow container mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold mb-8 text-center">Análise de Risco Estimada</h1>

        <Card className="max-w-2xl mx-auto">
          <CardHeader>
            <CardTitle className="flex items-center">
              <ShieldCheck className="mr-2 h-6 w-6 text-blue-500" />
              Probabilidades de Acerto (Simulação Monte Carlo)
            </CardTitle>
            <CardDescription>
              Estimativas baseadas na simulação de Monte Carlo para um jogo específico.
              Lembre-se que estes são valores estimados e a Lotofácil é um jogo de azar.
            </CardDescription>
          </CardHeader>
          <CardContent className="space-y-6">
            <div>
              <h3 className="text-lg font-semibold mb-2">Jogo Analisado na Simulação:</h3>
              {Array.isArray(jogoAnalisado) && jogoAnalisado.length > 0 ? (
                <div className="flex flex-wrap gap-2 mb-4">
                  {jogoAnalisado.sort((a,b) => a-b).map(num => (
                    <Badge key={num} variant="outline" className="text-base px-3 py-1">
                      {String(num).padStart(2, '0')}
                    </Badge>
                  ))}
                </div>
              ) : typeof jogoAnalisado === 'string' && jogoAnalisado ? (
                 <p className="text-sm text-muted-foreground">{jogoAnalisado}</p>
              ) : (
                <p className="text-sm text-muted-foreground">Não especificado ou não disponível.</p>
              )}
            </div>

            <div>
              <h3 className="text-lg font-semibold mb-2">Probabilidades de Acerto:</h3>
              {probabilidadesAcerto && probabilidadesAcerto.length > 0 && !probabilidadesAcerto[0].mensagem ? (
                <ul className="space-y-2">
                  {probabilidadesAcerto.map(item => (
                    <li key={item.pontos} className="flex justify-between items-center p-3 bg-muted/50 rounded-md">
                      <span className="font-medium">Acertar {item.pontos} pontos:</span>
                      <Badge variant={item.pontos >= 11 ? "default" : "secondary"} className="text-sm">
                        {item.probabilidadePercentual.toFixed(2)}%
                      </Badge>
                    </li>
                  ))}
                </ul>
              ) : (
                <p className="text-sm text-muted-foreground">
                  {probabilidadesAcerto[0]?.mensagem || "Nenhuma probabilidade de acerto para exibir."}
                </p>
              )}
            </div>
            
            {nota && (
                <div>
                    <h3 className="text-lg font-semibold mb-2">Observações da Simulação:</h3>
                    <p className="text-sm text-muted-foreground whitespace-pre-line">
                        {nota}
                    </p>
                </div>
            )}

          </CardContent>
        </Card>

        <footer className="text-center text-sm text-muted-foreground mt-12 py-6 border-t">
          Lembre-se: A Lotofácil é um jogo de azar. Jogue com responsabilidade.
        </footer>
      </main>
    </div>
  );
}

