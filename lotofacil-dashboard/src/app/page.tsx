"use client";

import { useEffect, useState } from "react";
import Image from "next/image";
import { Navbar } from "@/components/Navbar";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Button } from "@/components/ui/button";
import Link from "next/link";
import { ArrowRight, TrendingUp, Zap, AlertTriangle, ListChecks } from "lucide-react";

interface DashboardData {
  dataAtualizacao: string;
  frequenciaNumeros: { numero: number; contagem: number }[];
  numerosQuentes: number[];
  numerosFrios: { numero: number; atraso: number }[];
  probabilidadesDezenasXGBoost: { dezena: number; probabilidade: number }[];
  imagemProbabilidadesPath: string;
  proximoConcurso: number;
  // Add other fields as needed from your dashboard_data.json structure
}

export default function HomePage() {
  const [data, setData] = useState<DashboardData | null>(null);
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
        setData(jsonData);
        setLoading(false);
      })
      .catch((err) => {
        console.error("Erro ao carregar dados do dashboard:", err);
        setError("Não foi possível carregar os dados do dashboard. Verifique o console para mais detalhes.");
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="flex flex-col min-h-screen">
        <Navbar />
        <main className="flex-grow container mx-auto px-4 py-8 flex justify-center items-center">
          <p>Carregando dados...</p>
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
          <p>Nenhum dado para exibir.</p>
        </main>
      </div>
    );
  }

  const maisFrequente = data.frequenciaNumeros.length > 0 ? data.frequenciaNumeros.reduce((max, current) => (current.contagem > max.contagem ? current : max)) : null;
  const maisAtrasado = data.numerosFrios.length > 0 ? data.numerosFrios[0] : null; // Assumes numerosFrios is sorted by delay

  return (
    <div className="flex flex-col min-h-screen">
      <Navbar />
      <main className="flex-grow container mx-auto px-4 py-8">
        <section className="mb-12 text-center">
          <h1 className="text-4xl font-bold mb-4">Bem-vindo ao Dashboard Preditivo da Lotofácil</h1>
          <p className="text-lg text-muted-foreground">
            Explore análises estatísticas, previsões e sugestões de jogos para a Lotofácil.
            <br />
            Última atualização dos dados: {new Date(data.dataAtualizacao).toLocaleString("pt-BR")}
          </p>
        </section>

        <section className="grid gap-6 md:grid-cols-2 lg:grid-cols-3 mb-12">
          {maisFrequente && (
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Mais Frequente</CardTitle>
                <TrendingUp className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">Dezena {String(maisFrequente.numero).padStart(2, '0')}</div>
                <p className="text-xs text-muted-foreground">
                  Sorteado {maisFrequente.contagem} vezes historicamente.
                </p>
              </CardContent>
            </Card>
          )}
          {maisAtrasado && (
            <Card>
              <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                <CardTitle className="text-sm font-medium">Mais Atrasado</CardTitle>
                <Zap className="h-4 w-4 text-muted-foreground" />
              </CardHeader>
              <CardContent>
                <div className="text-2xl font-bold">Dezena {String(maisAtrasado.numero).padStart(2, '0')}</div>
                <p className="text-xs text-muted-foreground">
                  Atrasado há {maisAtrasado.atraso} concursos.
                </p>
              </CardContent>
            </Card>
          )}
          <Card className="md:col-span-2 lg:col-span-1">
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Jogos Recomendados - Concurso {data.proximoConcurso}</CardTitle>
              <ListChecks className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">Ver Sugestões</div>
              <p className="text-xs text-muted-foreground mb-3">
                Confira as combinações com maior probabilidade estimada.
              </p>
              <Button asChild size="sm">
                <Link href="/previsoes">Ver Jogos <ArrowRight className="ml-2 h-4 w-4" /></Link>
              </Button>
            </CardContent>
          </Card>
        </section>

        <section className="mb-12">
          <Card>
            <CardHeader>
              <CardTitle>Probabilidade Estimada por Dezena (XGBoost)</CardTitle>
              <CardDescription>
                Gráfico mostrando a probabilidade estimada para cada dezena ser sorteada no próximo concurso.
              </CardDescription>
            </CardHeader>
            <CardContent className="flex justify-center">
              {data.imagemProbabilidadesPath ? (
                <Image 
                  src={data.imagemProbabilidadesPath} 
                  alt="Gráfico de Probabilidades das Dezenas" 
                  width={800} 
                  height={450} 
                  className="rounded-md border" 
                  priority
                />
              ) : (
                <p>Gráfico de probabilidades não disponível.</p>
              )}
            </CardContent>
          </Card>
        </section>
        
        <footer className="text-center text-sm text-muted-foreground mt-12 py-6 border-t">
          Lembre-se: A Lotofácil é um jogo de azar. Jogue com responsabilidade.
        </footer>
      </main>
    </div>
  );
}

