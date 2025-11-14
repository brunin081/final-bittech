import os
from flask import Flask, render_template, request, jsonify
from dotenv import load_dotenv
import google.generativeai as genai

# Configuração do Gemini
load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

app = Flask(__name__)

# Rota principal (HTML)
@app.route("/")
def index():
    return render_template("index.html")

# Rota para gerar conteúdo com a IA
@app.route("/gerar", methods=["POST"])
def gerar():
    data = request.get_json()

    # Monta as respostas do professor
    respostas = f"""
Disciplina/Unidade Curricular: {data.get('disciplina')}
Tema: {data.get('tema')}
Descrição: {data.get('descricao')}
Duração: {data.get('duracao')}
Nível da turma: {data.get('nivel')}
Perfil dos alunos: {data.get('perfil')}

Objetivos de aprendizagem: {data.get('objetivos')}
Produto final esperado: {data.get('produto')}

METODOLOGIA DE ENSINO:
Metodologia principal: {data.get('metodologia_ensino')}
Estratégias de engajamento: {data.get('estrategias_engajamento')}
Método de avaliação: {data.get('metodo_avaliacao')}

Conteúdos necessários: {data.get('conteudos')}
Metodologia desejada (adicional): {data.get('metodologia')}
Recursos disponíveis: {data.get('recursos')}

Sugerir metodologias ativas: {'Sim' if data.get('suggestActiveMethods') else 'Não'}
Sugerir materiais externos: {'Sim' if data.get('suggestExternalMaterials') else 'Não'}
Incluir bibliografia: {'Sim' if data.get('includeBibliography') else 'Não'}

Incluir estratégias para neurodivergentes: {'Sim' if data.get('hasNeurodivergent') else 'Não'}
Estratégias inclusivas específicas: {data.get('specificInclusiveStrategies', 'Não especificadas')}

SAÍDAS DESEJADAS:
- Plano de Aula: {'Sim' if data.get('generateLessonPlan') else 'Não'}
- Slides: {'Sim' if data.get('generateSlides') else 'Não'}
- Situação-Problema Teórica: {'Sim' if data.get('generateTheoreticalProblem') else 'Não'}
- Situação-Problema Prática: {'Sim' if data.get('generatePracticalProblem') else 'Não'}
- Lista de Exercícios: {'Sim' if data.get('generateExercises') else 'Não'}
- Instrumentos de Avaliação: {'Sim' if data.get('generateAssessment') else 'Não'}
- Recursos Complementares: {'Sim' if data.get('generateResources') else 'Não'}
"""

    # Lê o Prompt Mestre do arquivo externo
    with open("prompt.txt", "r", encoding="utf-8") as f:
        prompt_mestre = f.read()

    # Adiciona instruções específicas sobre neurodivergência se solicitado
    if data.get('hasNeurodivergent'):
        prompt_mestre += f"""

ATENÇÃO ESPECIAL: O professor solicitou estratégias para alunos neurodivergentes. 
OBRIGATORIAMENTE inclua em TODOS os componentes gerados (Plano de Aula, Slides, Situações-Problema) estratégias específicas para:
- TDAH e Déficit de Atenção
- Hiperatividade  
- Autismo
- Estratégias universais de inclusão

{f"Estratégias específicas solicitadas pelo professor: {data.get('specificInclusiveStrategies')}" if data.get('specificInclusiveStrategies') else ""}
"""

    # Adiciona instruções específicas sobre metodologia
    prompt_mestre += f"""

METODOLOGIA DETALHADA:
Use as seguintes informações metodológicas fornecidas pelo professor para criar um plano mais personalizado:
- Metodologia principal: {data.get('metodologia_ensino')}
- Estratégias de engajamento: {data.get('estrategias_engajamento')}
- Método de avaliação: {data.get('metodo_avaliacao')}

Integre essas informações em todos os componentes gerados, especialmente no plano de aula.
"""

    # Monta a entrada final para o Gemini
    entrada = f"{prompt_mestre}\n\nDADOS DO PROFESSOR:\n{respostas}"

    try:
        # Configuração do modelo Gemini
        model = genai.GenerativeModel('gemini-1.5-pro')
        
        # Chamada ao Gemini
        response = model.generate_content(entrada)
        
        resultado = response.text
        return jsonify({"resultado": resultado})
        
    except Exception as e:
        print(f"Erro ao chamar a API do Gemini: {e}")
        return jsonify({"erro": "Erro interno do servidor"}), 500

if __name__ == "__main__":
    app.run(debug=True, host='0.0.0.0')
