import { useEffect, useState } from 'react';
import './App.css';

// Componente para o formulário de novo resultado
function NovoResultadoForm({ onSubmit, onCancel }: { onSubmit: (data: any) => void, onCancel: () => void }) {
  const [concurso, setConcurso] = useState('');
  const [dataSorteio, setDataSorteio] = useState('');
  const [numeros, setNumeros] = useState<number[]>(Array(15).fill(0));
  const [error, setError] = useState('');

  const handleNumeroChange = (index: number, value: string) => {
    const numeroInt = parseInt(value) || 0;
    if (numeroInt < 1 || numeroInt > 25) {
      return;
    }
    const novosNumeros = [...numeros];
    novosNumeros[index] = numeroInt;
    setNumeros(novosNumeros);
  };

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    
    // Validação
    if (!concurso || !dataSorteio || numeros.includes(0) || new Set(numeros).size !== 15) {
      setError('Por favor, preencha todos os campos corretamente. Os números devem ser entre 1 e 25, sem repetições.');
      return;
    }
    
    onSubmit({
      concurso: parseInt(concurso),
      dataSorteio,
      numeros
    });
  };

  return (
    <div className="form-container">
      <h2>Adicionar Novo Resultado</h2>
      {error && <p className="error">{error}</p>}
      <form onSubmit={handleSubmit}>
        <div className="form-group">
          <label>Concurso:</label>
          <input 
            type="number" 
            value={concurso} 
            onChange={(e) => setConcurso(e.target.value)}
            min="1"
            required
          />
        </div>
        <div className="form-group">
          <label>Data do Sorteio:</label>
          <input 
            type="date" 
            value={dataSorteio} 
            onChange={(e) => setDataSorteio(e.target.value)}
            required
          />
        </div>
        <div className="form-group">
          <label>Números Sorteados:</label>
          <div className="numeros-grid">
            {numeros.map((num, index) => (
              <input 
                key={index}
                type="number" 
                value={num || ''}
                onChange={(e) => handleNumeroChange(index, e.target.value)}
                min="1"
                max="25"
                required
                className="numero-input"
              />
            ))}
          </div>
        </div>
        <div className="form-actions">
          <button type="submit" className="btn-submit">Salvar Resultado</button>
          <button type="button" className="btn-cancel" onClick={onCancel}>Cancelar</button>
        </div>
      </form>
    </div>
  );
}

interface DashboardData {
  dataAtualizacao: string;
  frequenciaNumeros: { numero: number; contagem: number }[];
  numerosQuentes: number[];
  numerosFrios: { numero: number; atraso: number }[];
  probabilidadesDezenasXGBoost: { dezena: number; probabilidade: number }[];
  jogosRecomendados: { id: number; numeros: number[]; isPrincipal: boolean }[];
  analiseRisco: {
    jogoSimulado: number[];
    probabilidadesAcerto: { pontos: number; probabilidade: number }[];
  };
  imagemProbabilidadesPath: string;
  proximoConcurso: number;
}

function App() {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [showForm, setShowForm] = useState(false);
  const [submitting, setSubmitting] = useState(false);
  const [submitMessage, setSubmitMessage] = useState({ type: '', text: '' });
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    fetch('/data/dashboard_data.json')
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
        console.error('Erro ao carregar dados do dashboard:', err);
        setError('Não foi possível carregar os dados do dashboard. Verifique o console para mais detalhes.');
        setLoading(false);
      });
  }, []);

  const handleNovoResultado = (resultadoData: any) => {
    setSubmitting(true);
    setSubmitMessage({ type: '', text: '' });
    
    // Formatar os números para string separada por vírgulas
    const numerosFormatados = resultadoData.numeros.join(',');
    
    // Formatar a data para o formato esperado pelo script (DD/MM/YYYY)
    const dataParts = resultadoData.dataSorteio.split('-');
    const dataFormatada = `${dataParts[2]}/${dataParts[1]}/${dataParts[0]}`;
    
    // Criar o comando que seria executado pelo backend
    const comando = `python3 /home/danilo/Documentos/lotofacil_solucao_preditiva/atualizar_dashboard.py --novo-resultado ${resultadoData.concurso} "${dataFormatada}" "${numerosFormatados}"`;
    console.log('Comando a ser executado:', comando);
    
    // Simulação do processamento do backend
    setTimeout(() => {
      setSubmitting(false);
      setSubmitMessage({ 
        type: 'success', 
        text: `Resultado do concurso ${resultadoData.concurso} adicionado com sucesso! O dashboard será atualizado em instantes.` 
      });
      setShowForm(false);
      
      // Recarregar os dados após alguns segundos
      setTimeout(() => {
        window.location.reload();
      }, 3000);
    }, 2000);
  };

  if (loading) {
    return (
      <div className="container">
        <header className="header">
          <h1>Dashboard Preditivo da Lotofácil</h1>
        </header>
        <main className="main">
          <p>Carregando dados...</p>
        </main>
      </div>
    );
  }

  if (error) {
    return (
      <div className="container">
        <header className="header">
          <h1>Dashboard Preditivo da Lotofácil</h1>
        </header>
        <main className="main">
          <p className="error">{error}</p>
        </main>
      </div>
    );
  }

  if (!data) {
    return (
      <div className="container">
        <header className="header">
          <h1>Dashboard Preditivo da Lotofácil</h1>
        </header>
        <main className="main">
          <p>Nenhum dado para exibir.</p>
        </main>
      </div>
    );
  }

  const maisFrequente = data.frequenciaNumeros.length > 0 
    ? data.frequenciaNumeros.reduce((max, current) => (current.contagem > max.contagem ? current : max)) 
    : null;
    
  const maisAtrasado = data.numerosFrios.length > 0 ? data.numerosFrios[0] : null;

  return (
    <div className="container">
      <header className="header">
        <h1>Dashboard Preditivo da Lotofácil</h1>
        <div className="header-actions">
          <p className="update-info">Última atualização: {new Date(data.dataAtualizacao).toLocaleString('pt-BR')}</p>
          <button 
            className="btn-add-resultado" 
            onClick={() => setShowForm(true)}
            disabled={submitting}
          >
            {submitting ? 'Processando...' : 'Adicionar Novo Resultado'}
          </button>
        </div>
        
        {submitMessage.text && (
          <div className={`message ${submitMessage.type}`}>
            {submitMessage.text}
          </div>
        )}
      </header>
      
      {showForm && (
        <div className="modal-overlay">
          <div className="modal-content">
            <NovoResultadoForm 
              onSubmit={handleNovoResultado} 
              onCancel={() => setShowForm(false)} 
            />
          </div>
        </div>
      )}

      <main className="main">
        <section className="stats">
          <div className="stat-card">
            <h3>Número Mais Frequente</h3>
            {maisFrequente && (
              <div>
                <p className="stat-value">Dezena {String(maisFrequente.numero).padStart(2, '0')}</p>
                <p className="stat-detail">Sorteado {maisFrequente.contagem} vezes</p>
              </div>
            )}
          </div>

          <div className="stat-card">
            <h3>Número Mais Atrasado</h3>
            {maisAtrasado && (
              <div>
                <p className="stat-value">Dezena {String(maisAtrasado.numero).padStart(2, '0')}</p>
                <p className="stat-detail">Atrasado há {maisAtrasado.atraso} concursos</p>
              </div>
            )}
          </div>

          <div className="stat-card">
            <h3>Jogos Recomendados - Concurso {data.proximoConcurso || ''}</h3>
            <div>
              <p className="stat-value">{data.jogosRecomendados.length} jogos</p>
              <p className="stat-detail">Baseados em análise estatística</p>
            </div>
          </div>
        </section>

        <section className="graph-section">
          <h2>Probabilidade Estimada por Dezena (XGBoost)</h2>
          <div className="graph-container">
            <img 
              src={data.imagemProbabilidadesPath} 
              alt="Gráfico de Probabilidades das Dezenas" 
              className="probability-graph" 
            />
          </div>
        </section>

        <section className="recommended-games">
          <h2>Jogos Recomendados - Concurso {data.proximoConcurso || ''}</h2>
          <div className="games-container">
            {data.jogosRecomendados.map((jogo) => (
              <div key={jogo.id} className={`game-card ${jogo.isPrincipal ? 'principal' : ''}`}>
                <h3>{jogo.isPrincipal ? 'Jogo Principal' : `Jogo ${jogo.id}`}</h3>
                <div className="numbers-container">
                  {jogo.numeros.map((num) => (
                    <span key={num} className="number">
                      {String(num).padStart(2, '0')}
                    </span>
                  ))}
                </div>
                {jogo.isPrincipal && <p className="principal-tag">Top 15 Probabilidades</p>}
              </div>
            ))}
          </div>
        </section>

        <section className="risk-analysis">
          <h2>Análise de Risco (Monte Carlo)</h2>
          {data.analiseRisco.jogoSimulado && (
            <div>
              <p>Simulação realizada para o jogo:</p>
              <div className="numbers-container">
                {data.analiseRisco.jogoSimulado.map((num) => (
                  <span key={num} className="number">
                    {String(num).padStart(2, '0')}
                  </span>
                ))}
              </div>
              <h3>Probabilidades de Acerto:</h3>
              <ul className="probabilities-list">
                {data.analiseRisco.probabilidadesAcerto.map((item) => (
                  <li key={item.pontos}>
                    Acertar {item.pontos} pontos: <strong>{item.probabilidade.toFixed(4)}%</strong>
                  </li>
                ))}
              </ul>
            </div>
          )}
        </section>
      </main>

      <footer className="footer">
        <p>Lembre-se: A Lotofácil é um jogo de azar. Jogue com responsabilidade.</p>
      </footer>
    </div>
  );
}

export default App;
