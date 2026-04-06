"use client";

import { useEffect, useState } from "react";
import { Navbar } from "@/components/Navbar";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Table, TableBody, TableCell, TableHead, TableHeader, TableRow } from "@/components/ui/table";
import { Badge } from "@/components/ui/badge";
import { AlertTriangle, Copy } from "lucide-react";
import { Button } from "@/components/ui/button";
import { useToast } from "@/components/ui/use-toast"; // Assuming you have toast from shadcn/ui

interface ProbabilidadeDezena {
  dezena: number;
  probabilidade: number;
}

interface PrevisoesData {
  probabilidadesDezenasXGBoost: ProbabilidadeDezena[];
  jogosRecomendados: number[][];
  proximoConcurso: number;
}

export default function PrevisoesPage() {
  const [data, setData] = useState<PrevisoesData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const { toast } = useToast();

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
          probabilidadesDezenasXGBoost: jsonData.probabilidadesDezenasXGBoost || [],
          jogosRecomendados: jsonData.jogosRecomendados || [],
          proximoConcurso: jsonData.proximoConcurso || 0,
        });
        setLoading(false);
      })
      .catch((err) => {
        console.error("Erro ao carregar dados para Previsões:", err);
        setError("Não foi possível carregar os dados de previsões. Verifique o console.");
        setLoading(false);
      });
  }, []);

  const copyToClipboard = (text: string, label: string) => {
    navigator.clipboard.writeText(text)
      .then(() => {
        toast({
          title: "Copiado!",
          description: `${label} copiado para a área de transferência.`,
        });
      })
      .catch(err => {
        console.error("Erro ao copiar: ", err);
        toast({
          title: "Erro ao copiar",
          description: "Não foi possível copiar para a área de transferência.",
          variant: "destructive",
        });
      });
  };

  if (loading) {
    return (
      <div className="flex flex-col min-h-screen">
        <Navbar />
        <main className="flex-grow container mx-auto px-4 py-8 flex justify-center items-center">
          <p>Carregando dados de previsões...</p>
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

  if (!data) {
    return (
      <div className="flex flex-col min-h-screen">
        <Navbar />
        <main className="flex-grow container mx-auto px-4 py-8 flex justify-center items-center">
          <p>Nenhum dado de previsão para exibir.</p>
        </main>
      </div>
    );
  }

  return (
    <div className="flex flex-col min-h-screen">
      <Navbar />
      <main className="flex-grow container mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold mb-8 text-center">Previsões e Jogos Recomendados - {data.proximoConcurso ? `Concurso ${data.proximoConcurso}` : ''}</h1>

        {/* Probabilidades das Dezenas (XGBoost) */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Probabilidade Estimada por Dezena (XGBoost)</CardTitle>
            <CardDescription>Dezenas ordenadas pela probabilidade estimada de serem sorteadas no próximo concurso.</CardDescription>
          </CardHeader>
          <CardContent>
            {data.probabilidadesDezenasXGBoost.length > 0 ? (
              <Table>
                <TableHeader>
                  <TableRow>
                    <TableHead className="w-[100px]">Dezena</TableHead>
                    <TableHead>Probabilidade Estimada</TableHead>
                    <TableHead className="text-right">Ranking</TableHead>
                  </TableRow>
                </TableHeader>
                <TableBody>
                  {data.probabilidadesDezenasXGBoost.map((item, index) => (
                    <TableRow key={item.dezena}>
                      <TableCell className="font-medium">{String(item.dezena).padStart(2, '0')}</TableCell>
                      <TableCell>{(item.probabilidade * 100).toFixed(2)}%</TableCell>
                      <TableCell className="text-right">
                        <Badge variant={index < 5 ? "default" : index < 15 ? "secondary" : "outline"}>
                          Top {index + 1}
                        </Badge>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            ) : <p>Dados de probabilidade das dezenas não disponíveis.</p>}
          </CardContent>
        </Card>

        {/* Jogos Recomendados */}
        <Card>
          <CardHeader>
            <CardTitle>Sugestões de Jogos - Concurso {data.proximoConcurso}</CardTitle>
            <CardDescription>Lista de 10 jogos com 15 números cada, gerados com base nas análises e probabilidades. Lembre-se, são apenas sugestões.</CardDescription>
          </CardHeader>
          <CardContent>
            {data.jogosRecomendados.length > 0 ? (
              <div className="space-y-4">
                {data.jogosRecomendados.map((jogo, index) => (
                  <div key={index} className="p-4 border rounded-md flex items-center justify-between">
                    <div>
                        <p className="font-semibold mb-1">Jogo {String(index + 1).padStart(2, '0')}{index === 0 ? " (Top 15 Probabilidades)" : ""}</p>
                        <div className="flex flex-wrap gap-2">
                        {jogo.sort((a,b) => a-b).map(num => (
                            <Badge key={num} variant="secondary" className="text-base px-2.5 py-1">
                            {String(num).padStart(2, '0')}
                            </Badge>
                        ))}
                        </div>
                    </div>
                    <Button 
                        variant="outline" 
                        size="icon" 
                        onClick={() => copyToClipboard(jogo.join(', '), `Jogo ${index + 1}`)}
                        title="Copiar jogo"
                    >
                        <Copy className="h-4 w-4" />
                    </Button>
                  </div>
                ))}
              </div>
            ) : <p>Nenhuma sugestão de jogo disponível.</p>}
          </CardContent>
        </Card>

        <footer className="text-center text-sm text-muted-foreground mt-12 py-6 border-t">
          Lembre-se: A Lotofácil é um jogo de azar. Jogue com responsabilidade.
        </footer>
      </main>
    </div>
  );
}

