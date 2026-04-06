"use client";

import { Navbar } from "@/components/Navbar";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Accordion, AccordionContent, AccordionItem, AccordionTrigger } from "@/components/ui/accordion";
import { ExternalLink } from "lucide-react";

export default function SobrePage() {
  return (
    <div className="flex flex-col min-h-screen">
      <Navbar />
      <main className="flex-grow container mx-auto px-4 py-8">
        <h1 className="text-3xl font-bold mb-8 text-center">Sobre o Dashboard Preditivo da Lotofácil</h1>

        <Card className="max-w-3xl mx-auto mb-8">
          <CardHeader>
            <CardTitle>Objetivo do Projeto</CardTitle>
          </CardHeader>
          <CardContent className="text-muted-foreground space-y-4">
            <p>
              Este dashboard foi desenvolvido como uma ferramenta para auxiliar na análise e exploração dos dados históricos da Lotofácil.
              Ele utiliza técnicas de análise estatística e modelos de machine learning para identificar tendências, calcular probabilidades estimadas
              e sugerir combinações de jogos. 
            </p>
            <p>
              A intenção é fornecer insights baseados em dados, mas é crucial lembrar que a Lotofácil é um jogo de azar.
              Nenhuma previsão ou sugestão garante ganhos.
            </p>
          </CardContent>
        </Card>

        <Card className="max-w-3xl mx-auto mb-8">
          <CardHeader>
            <CardTitle>Metodologia Resumida</CardTitle>
          </CardHeader>
          <CardContent className="text-muted-foreground">
            <Accordion type="single" collapsible className="w-full">
              <AccordionItem value="item-1">
                <AccordionTrigger>1. Coleta e Preparação de Dados</AccordionTrigger>
                <AccordionContent>
                  Os resultados históricos da Lotofácil são coletados e processados para formar a base de dados para todas as análises subsequentes.
                  Isso inclui a identificação de cada dezena sorteada em cada concurso.
                </AccordionContent>
              </AccordionItem>
              <AccordionItem value="item-2">
                <AccordionTrigger>2. Análise Exploratória</AccordionTrigger>
                <AccordionContent>
                  São calculadas diversas estatísticas, como a frequência de cada dezena, identificação de números "quentes" (recentemente sorteados)
                  e "frios" (atrasados), e a análise da distribuição de dezenas pares/ímpares e por quadrantes da cartela.
                </AccordionContent>
              </AccordionItem>
              <AccordionItem value="item-3">
                <AccordionTrigger>3. Modelagem Preditiva</AccordionTrigger>
                <AccordionContent>
                  Modelos de Machine Learning (como XGBoost) são treinados com base em features extraídas dos dados históricos
                  (frequência, atraso, correlações, etc.) para estimar a probabilidade de cada dezena ser sorteada no próximo concurso.
                  Modelos de séries temporais (como ARIMA) também podem ser explorados para identificar tendências.
                </AccordionContent>
              </AccordionItem>
              <AccordionItem value="item-4">
                <AccordionTrigger>4. Geração de Sugestões e Análise de Risco</AccordionTrigger>
                <AccordionContent>
                  Com base nas probabilidades estimadas, são geradas sugestões de jogos. Além disso, simulações de Monte Carlo
                  são utilizadas para estimar as probabilidades de acerto para diferentes faixas de premiação (11, 12, 13, 14, 15 pontos).
                </AccordionContent>
              </AccordionItem>
            </Accordion>
          </CardContent>
        </Card>
        
        <Card className="max-w-3xl mx-auto">
          <CardHeader>
            <CardTitle>Como Utilizar o Dashboard</CardTitle>
          </CardHeader>
          <CardContent className="text-muted-foreground space-y-4">
            <p>
              Navegue pelas seções utilizando o menu superior:
            </p>
            <ul className="list-disc list-inside space-y-2">
              <li><strong>Resumo Geral:</strong> Visão rápida dos principais indicadores e gráfico de probabilidades.</li>
              <li><strong>Análises Estatísticas:</strong> Explore a frequência das dezenas, números quentes/frios e distribuições.</li>
              <li><strong>Previsões e Jogos:</strong> Veja as probabilidades estimadas para cada dezena e as sugestões de jogos.</li>
              <li><strong>Análise de Risco:</strong> Entenda as chances estimadas de acertar diferentes faixas de premiação.</li>
            </ul>
            <p>
              Os dados apresentados são baseados na última atualização informada na página inicial. Para manter a relevância das análises,
              é importante que os dados históricos da Lotofácil sejam atualizados regularmente na fonte de dados desta aplicação.
            </p>
          </CardContent>
        </Card>

        <div className="text-center mt-12">
            <h2 class="text-xl font-semibold mb-2">Aviso Importante</h2>
            <p className="text-amber-600 dark:text-amber-500 max-w-xl mx-auto">
                A Lotofácil é um jogo de azar. Jogue com responsabilidade e apenas com dinheiro que você pode perder.
                Este dashboard é uma ferramenta de análise e não garante nenhum tipo de ganho.
            </p>
        </div>

        <footer className="text-center text-sm text-muted-foreground mt-12 py-6 border-t">
          Desenvolvido como uma ferramenta de exploração de dados e machine learning.
        </footer>
      </main>
    </div>
  );
}

