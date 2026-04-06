"use client";

import { useEffect, useState } from "react";
import { Navbar } from "@/components/Navbar";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, Legend, ResponsiveContainer, PieChart, Pie, Cell } from "recharts";
import { AlertTriangle } from "lucide-react";

interface FrequenciaNumero {
  numero: number;
  contagem: number;
}

interface NumeroFrio {
  numero: number;
  atraso: number;
}

interface DistribuicaoParImpar {
  combinacao: string;
  contagem: number;
  percentual: number;
}

interface DistribuicaoQuadrantes {
  legenda: string;
  frequenciaCombinacao: any[]; // Definir melhor se for usar
  frequenciaIndividual: any; // Definir melhor se for usar
}

interface AnalisesData {
  frequenciaNumeros: FrequenciaNumero[];
  numerosQuentes: number[];
  numerosFrios: NumeroFrio[];
  distribuicaoParImpar: DistribuicaoParImpar[];
  distribuicaoQuadrantes: DistribuicaoQuadrantes;
}

const COLORS_PIE = ['#0088FE', '#00C49F', '#FFBB28', '#FF8042', '#8884D8', '#82ca9d'];

export default function AnalisesPage() {
  const [data, setData] = useState<AnalisesData | null>(null);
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
          frequenciaNumeros: jsonData.frequenciaNumeros || [],
          numerosQuentes: jsonData.numerosQuentes || [],
          numerosFrios: jsonData.numerosFrios || [],
          distribuicaoParImpar: jsonData.distribuicaoParImpar || [],
          distribuicaoQuadrantes: jsonData.distribuicaoQuadrantes || { legenda: '', frequenciaCombinacao: [], frequenciaIndividual: {} },
        });
        setLoading(false);
      })
      .catch((err) => {
        console.error("Erro ao carregar dados para Análises:", err);
        setError("Não foi possível carregar os dados de análises. Verifique o console.");
        setLoading(false);
      });
  }, []);

  if (loading) {
    return (
      <div className="flex flex-col min-h-screen">
        <Navbar />
        <main className="flex-grow container mx-auto px-4 py-8 flex justify-center items-center">
          <p>Carregando dados de análises...</p>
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
          <p>Nenhum dado de análise para exibir.</p>
        </main>
      </div>
    );
  }

  return (
    <div className="flex flex-col min-h-screen">
      <Navbar />
      <main className="flex-grow container mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold mb-8 text-center">Análises Estatísticas Detalhadas</h1>

        {/* Frequência dos Números */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Frequência de Cada Dezena</CardTitle>
            <CardDescription>Quantas vezes cada dezena (1 a 25) foi sorteada historicamente.</CardDescription>
          </CardHeader>
          <CardContent>
            {data.frequenciaNumeros.length > 0 ? (
              <ResponsiveContainer width="100%" height={400}>
                <BarChart data={data.frequenciaNumeros} margin={{ top: 5, right: 20, left: 0, bottom: 5 }}>
                  <CartesianGrid strokeDasharray="3 3" />
                  <XAxis dataKey="numero" />
                  <YAxis allowDecimals={false} />
                  <Tooltip />
                  <Legend />
                  <Bar dataKey="contagem" fill="#8884d8" name="Frequência" />
                </BarChart>
              </ResponsiveContainer>
            ) : <p>Dados de frequência não disponíveis.</p>}
          </CardContent>
        </Card>

        {/* Números Quentes e Frios */}
        <div className="grid md:grid-cols-2 gap-8 mb-8">
          <Card>
            <CardHeader>
              <CardTitle>Números Quentes</CardTitle>
              <CardDescription>Dezenas sorteadas nos últimos 5 concursos (exemplo, verificar lógica no script Python).</CardDescription>
            </CardHeader>
            <CardContent>
              {data.numerosQuentes.length > 0 ? (
                <div className="flex flex-wrap gap-2">
                  {data.numerosQuentes.map(num => (
                    <span key={num} className="bg-red-500 text-white text-sm font-semibold px-3 py-1 rounded-full">{String(num).padStart(2, '0')}</span>
                  ))}
                </div>
              ) : <p>Nenhum número quente identificado.</p>}
            </CardContent>
          </Card>
          <Card>
            <CardHeader>
              <CardTitle>Números Frios (Mais Atrasados)</CardTitle>
              <CardDescription>Dezenas que não são sorteadas há mais tempo.</CardDescription>
            </CardHeader>
            <CardContent>
              {data.numerosFrios.length > 0 ? (
                <ul className="space-y-2">
                  {data.numerosFrios.slice(0, 10).map(item => ( // Mostrar top 10 frios
                    <li key={item.numero} className="flex justify-between text-sm">
                      <span>Dezena <span className="font-semibold">{String(item.numero).padStart(2, '0')}</span></span>
                      <span className="text-muted-foreground">Atrasado há {item.atraso} concursos</span>
                    </li>
                  ))}
                </ul>
              ) : <p>Nenhum número frio identificado.</p>}
            </CardContent>
          </Card>
        </div>

        {/* Distribuição Par/Ímpar */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Distribuição de Dezenas Pares e Ímpares</CardTitle>
            <CardDescription>Proporção das combinações mais comuns de dezenas pares e ímpares nos sorteios.</CardDescription>
          </CardHeader>
          <CardContent>
            {data.distribuicaoParImpar.length > 0 ? (
              <ResponsiveContainer width="100%" height={400}>
                <PieChart>
                  <Pie
                    data={data.distribuicaoParImpar}
                    cx="50%"
                    cy="50%"
                    labelLine={false}
                    label={({ combinacao, percentual }) => `${combinacao} (${percentual.toFixed(2)}%)`}
                    outerRadius={120}
                    fill="#8884d8"
                    dataKey="contagem"
                    nameKey="combinacao"
                  >
                    {data.distribuicaoParImpar.map((entry, index) => (
                      <Cell key={`cell-${index}`} fill={COLORS_PIE[index % COLORS_PIE.length]} />
                    ))}
                  </Pie>
                  <Tooltip formatter={(value, name, props) => [`${props.payload.contagem} vezes (${props.payload.percentual.toFixed(2)}%)`, name]} />
                  <Legend />
                </PieChart>
              </ResponsiveContainer>
            ) : <p>Dados de distribuição par/ímpar não disponíveis.</p>}
          </CardContent>
        </Card>

        {/* Distribuição por Quadrantes (Placeholder) */}
        <Card className="mb-8">
          <CardHeader>
            <CardTitle>Distribuição por Quadrantes</CardTitle>
            <CardDescription>
              {data.distribuicaoQuadrantes.legenda || "Análise da frequência de dezenas por quadrantes da cartela."}
            </CardDescription>
          </CardHeader>
          <CardContent>
            <p className="text-muted-foreground">Visualização da distribuição por quadrantes será implementada aqui.</p>
            {/* TODO: Implementar visualização de quadrantes. 
                Pode ser uma tabela ou uma representação visual da grade 5x5.
                Exemplo de dados em data.distribuicaoQuadrantes.frequenciaCombinacao e data.distribuicaoQuadrantes.frequenciaIndividual
            */}
            {data.distribuicaoQuadrantes.frequenciaIndividual && Object.keys(data.distribuicaoQuadrantes.frequenciaIndividual).length > 0 && (
              <div className="mt-4">
                <h4 className="font-semibold mb-2">Frequência Individual por Quadrante:</h4>
                {Object.entries(data.distribuicaoQuadrantes.frequenciaIndividual).map(([quadrante, stats]) => (
                  <div key={quadrante} className="mb-2 p-2 border rounded-md">
                    <p className="font-medium">{quadrante}:</p>
                    {(stats as any[]).map((s: any, i: number) => (
                       <p key={i} className="text-xs">- {s.dezenasSorteadas} dezenas: {s.contagem} vezes ({s.percentual.toFixed(2)}%)</p>
                    ))}
                  </div>
                ))}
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

