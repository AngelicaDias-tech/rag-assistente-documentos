"""Gera 3 PDFs de exemplo (empresa FICTÍCIA) para demonstrar e avaliar o assistente.

Uso:  python scripts/gerar_exemplos.py
Saída: data/exemplos/manual_do_colaborador.pdf, guia_de_ti.pdf e politica_de_viagens.pdf

Os textos têm assuntos parecidos de propósito (ex.: reembolso de despesa x reembolso de viagem,
férias de CLT x recesso de estagiário), para a avaliação da busca não ficar fácil demais.
"""
from pathlib import Path

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import PageBreak, Paragraph, SimpleDocTemplate, Spacer

OUT = Path(__file__).resolve().parent.parent / "data" / "exemplos"
AVISO = "Documento fictício, criado apenas para demonstrar o Assistente de Documentos (RAG)."

MANUAL = {
    "arquivo": "manual_do_colaborador.pdf",
    "titulo": "Manual do Colaborador — Empresa Exemplo Ltda.",
    "paginas": [
        [  # página 1
            ("1. Boas-vindas", "Este manual reúne as principais regras, rotinas e benefícios da Empresa Exemplo Ltda. Ele vale para todos os colaboradores contratados pelo regime CLT. Estagiários e prestadores de serviço têm regras próprias, descritas no capítulo 12. Em caso de dúvida, procure o time de Pessoas pelo e-mail pessoas@empresaexemplo.com.br ou pelo canal #pessoas no chat interno. Este documento é revisado uma vez por ano e a versão mais recente fica sempre publicada na intranet."),
            ("2. Nossos valores", "Trabalhamos com quatro valores: cliente no centro, transparência, aprender sempre e cuidar das pessoas. Eles orientam as decisões do dia a dia, os processos de contratação e as avaliações de desempenho. Comportamentos que contrariem esses valores, como desrespeito a colegas ou omissão de informações importantes, são tratados pelo time de Pessoas junto com a liderança."),
            ("3. Jornada de trabalho", "A jornada padrão é de 40 horas semanais, de segunda a sexta-feira. O horário principal é das 9h às 18h, com 1 hora de intervalo para almoço. Existe flexibilidade de entrada entre 8h e 10h, desde que a jornada diária de 8 horas seja cumprida. Reuniões internas devem ser marcadas preferencialmente entre 10h e 17h, respeitando o horário flexível de todos."),
        ],
        [  # página 2
            ("4. Registro de ponto", "O ponto é registrado pelo aplicativo Ponto Fácil, no celular ou no computador, na entrada, na saída para o almoço, na volta e na saída final. Esquecimentos devem ser ajustados no próprio aplicativo em até 2 dias úteis, com uma justificativa curta. Ajustes feitos depois desse prazo precisam ser aprovados pelo gestor e pelo time de Pessoas."),
            ("5. Horas extras e banco de horas", "Horas extras só podem ser feitas com aprovação prévia do gestor, registrada no aplicativo de ponto. Elas vão para o banco de horas e devem ser compensadas em até 6 meses, com folgas combinadas com o gestor. Horas não compensadas nesse prazo são pagas na folha seguinte, com o adicional previsto em lei. Trabalho em domingos e feriados só acontece em situações excepcionais e também precisa de aprovação."),
            ("6. Faltas e atestados", "Faltas por motivo de saúde devem ser justificadas com atestado médico enviado pelo portal de RH em até 48 horas. Consultas e exames de rotina podem ser feitos durante o expediente, avisando o gestor com antecedência. Licenças como casamento, nascimento de filho e falecimento de familiar seguem os prazos da legislação, e a licença-paternidade na empresa é estendida para 20 dias."),
        ],
        [  # página 3
            ("7. Férias", "Cada colaborador CLT tem direito a 30 dias de férias por ano, depois de completar 12 meses de trabalho. As férias podem ser divididas em até 3 períodos: um deles precisa ter pelo menos 14 dias corridos e os demais pelo menos 5 dias cada. O pedido deve ser feito no portal de RH com no mínimo 45 dias de antecedência e aprovado pelo gestor. É possível vender até 10 dias de férias, o chamado abono pecuniário, informando isso no mesmo pedido. O pagamento das férias é feito até 2 dias antes do início do descanso."),
            ("8. Day off de aniversário", "No mês do seu aniversário você ganha 1 dia de folga remunerada, para usar em qualquer dia útil daquele mês, combinando a data com o gestor. A folga não é acumulativa: se não for usada no mês do aniversário, ela é perdida. Para registrar, basta lançar 'day off aniversário' no aplicativo de ponto."),
            ("9. Recesso de fim de ano", "Entre o Natal e o Ano-Novo a empresa concede recesso coletivo, normalmente de 5 dias úteis. As datas exatas são divulgadas pelo time de Pessoas até o fim de outubro. Times que atendem clientes nesse período organizam um rodízio, e quem trabalhar no recesso recebe as folgas em outra data."),
        ],
        [  # página 4
            ("10. Benefícios", "A empresa oferece vale-refeição de R$ 45,00 por dia útil, carregado no cartão até o último dia útil do mês anterior. Também oferece plano de saúde e plano odontológico sem custo para o colaborador; dependentes podem ser incluídos com 50% de desconto. Há ainda seguro de vida, auxílio home office de R$ 150,00 por mês e parceria com academias pelo programa Mexa-se, com mensalidade subsidiada. O vale-transporte é opcional e pode ser trocado por um valor maior de vale-refeição."),
            ("11. Auxílio educação", "Cursos ligados à função, como graduação, pós-graduação, idiomas e certificações, podem ser reembolsados em até 70% do valor, com limite de R$ 6.000,00 por ano. É preciso aprovação do gestor antes da matrícula. O reembolso é feito por semestre, mediante comprovante de pagamento e de aproveitamento (nota ou certificado). Quem pedir demissão em até 12 meses após o último reembolso devolve o valor proporcional."),
        ],
        [  # página 5
            ("12. Estagiários", "Estagiários têm jornada de 6 horas por dia, conforme a Lei do Estágio, e não fazem horas extras. Eles têm direito a 30 dias de recesso remunerado por ano, que podem ser divididos em até 2 períodos e são planejados junto com o calendário da faculdade. Estagiários recebem bolsa-auxílio, auxílio-transporte e vale-refeição, mas não têm direito ao auxílio educação nem ao day off de aniversário."),
            ("13. Trabalho híbrido", "O modelo de trabalho é híbrido: são 2 dias por semana no escritório, definidos por cada time, e os demais em home office. Quem mora a mais de 100 km do escritório pode solicitar trabalho 100% remoto ao time de Pessoas. Os dias presenciais servem para reuniões de planejamento, integração e trabalho em grupo, então evite marcar só reuniões online nesses dias."),
        ],
        [  # página 6
            ("14. Reembolso de despesas do dia a dia", "Despesas de trabalho feitas na cidade, como transporte por aplicativo em horário de serviço, estacionamento em visita a cliente e materiais pequenos, são reembolsadas pelo sistema Despesas Online. Envie a foto da nota fiscal em até 30 dias após o gasto. O valor é pago junto com o próximo salário. Gastos acima de R$ 500,00 precisam de aprovação prévia do gestor. Despesas de viagem seguem a Política de Viagens, que é um documento separado."),
            ("15. Avaliação de desempenho", "A avaliação de desempenho acontece duas vezes por ano, em março e em setembro. Ela tem autoavaliação, avaliação do gestor e feedback de colegas. O resultado é usado para planos de desenvolvimento, promoções e para a participação nos lucros."),
            ("16. Desligamento", "Em caso de pedido de demissão, comunique o gestor e o time de Pessoas por escrito. O aviso prévio segue a legislação trabalhista. No último dia, devolva o notebook e o crachá ao time de TI e de Facilities."),
        ],
    ],
}

GUIA_TI = {
    "arquivo": "guia_de_ti.pdf",
    "titulo": "Guia de Tecnologia — Empresa Exemplo Ltda.",
    "paginas": [
        [  # página 1
            ("1. Primeiro acesso", "No primeiro dia você recebe, no e-mail pessoal informado na contratação, o seu usuário corporativo e uma senha temporária. Faça o primeiro login no notebook da empresa e troque a senha imediatamente. Em seguida, configure o e-mail corporativo, o chat interno e o autenticador no celular. Se algo não funcionar, o time de TI faz uma sessão de integração todas as segundas-feiras às 10h."),
            ("2. Regras de senha", "A senha precisa ter no mínimo 12 caracteres, com letras maiúsculas, minúsculas, números e símbolos. Ela deve ser trocada a cada 90 dias e não pode repetir as últimas 5 senhas. Nunca compartilhe sua senha, nem com o time de TI: nós nunca vamos pedi-la. Depois de 5 tentativas erradas, o usuário é bloqueado por 15 minutos."),
            ("3. Autenticação em dois fatores", "O uso do autenticador no celular (2FA) é obrigatório para e-mail, VPN e sistemas internos. Em caso de troca ou perda do celular, abra um chamado no portal Ajuda TI para reconfigurar o 2FA; por segurança, a reconfiguração é feita por videochamada com confirmação de identidade."),
        ],
        [  # página 2
            ("4. VPN", "Para acessar os sistemas internos fora do escritório, use a VPN GlobalConnect. Instale pelo Portal de Software, entre com o usuário corporativo e confirme no autenticador. A VPN desconecta sozinha depois de 10 horas. Em redes públicas, como aeroportos e cafés, a VPN deve ficar ligada o tempo todo."),
            ("5. Suporte de TI", "Problemas técnicos devem ser abertos como chamado no portal Ajuda TI ou pelo ramal 4000. O atendimento funciona de segunda a sexta, das 8h às 20h. Chamados críticos, como sistema fora do ar para um time inteiro, têm prazo de resposta de 1 hora; os demais, de 1 dia útil. Fora do horário, emergências podem ser informadas pelo telefone de plantão (11) 4000-9999."),
            ("6. Instalação de programas", "Só é permitido instalar programas disponíveis no Portal de Software. Para pedir um programa novo, abra um chamado explicando para que ele será usado; o time de Segurança analisa em até 5 dias úteis. Programas piratas ou extensões de navegador desconhecidas são proibidos."),
        ],
        [  # página 3
            ("7. Equipamentos", "Cada colaborador recebe um notebook e um headset. Para o home office, é possível pedir um monitor extra, teclado e mouse pelo portal Ajuda TI. Equipamentos com defeito são trocados em até 3 dias úteis; leve o equipamento ao escritório ou peça a coleta em casa. Em caso de perda ou roubo, abra um chamado imediatamente e registre um boletim de ocorrência, para que o acesso seja bloqueado."),
            ("8. Uso de dados e segurança", "Não é permitido salvar documentos da empresa em contas pessoais, como e-mail pessoal, pen drive ou serviços de nuvem pessoais (por exemplo, Google Drive ou Dropbox particulares). Use sempre o drive corporativo, que tem backup diário. E-mails suspeitos devem ser encaminhados para seguranca@empresaexemplo.com.br, sem clicar em links nem abrir anexos."),
            ("9. Inteligência artificial", "Ferramentas de IA generativa só podem ser usadas nas versões corporativas aprovadas pela empresa. Não cole dados de clientes, senhas ou informações confidenciais em ferramentas públicas de IA."),
        ],
    ],
}

VIAGENS = {
    "arquivo": "politica_de_viagens.pdf",
    "titulo": "Política de Viagens a Trabalho — Empresa Exemplo Ltda.",
    "paginas": [
        [  # página 1
            ("1. Quando se aplica", "Esta política vale para viagens a trabalho para fora da cidade de origem do colaborador, nacionais ou internacionais. Despesas feitas na própria cidade seguem a regra de reembolso do Manual do Colaborador."),
            ("2. Solicitação da viagem", "A viagem deve ser solicitada no sistema Viaja Fácil com pelo menos 15 dias de antecedência para viagens nacionais e 30 dias para internacionais, com aprovação do gestor. Passagens e hotel são comprados pela agência de viagens da empresa; não compre por conta própria."),
            ("3. Passagens aéreas", "Voos de até 4 horas são em classe econômica. Para voos acima de 8 horas é permitida a classe executiva, com aprovação da diretoria. Bagagem despachada é paga pela empresa quando a viagem dura mais de 3 dias."),
        ],
        [  # página 2
            ("4. Hospedagem", "O hotel é escolhido pela agência dentro do limite de R$ 450,00 por noite nas capitais e R$ 350,00 nas demais cidades. Quando houver hotel parceiro perto do cliente, ele tem preferência."),
            ("5. Diárias de alimentação", "Em viagens nacionais, a empresa paga diária de alimentação de R$ 120,00 por dia, depositada antes da viagem; não é preciso apresentar notas. Em viagens internacionais, a diária é de US$ 60,00. Bebidas alcoólicas não são reembolsadas."),
            ("6. Prestação de contas da viagem", "Gastos de viagem que não estão cobertos pela diária, como táxi do aeroporto e transporte entre compromissos, devem ser lançados no Viaja Fácil em até 10 dias após a volta, com as notas fiscais. Valores sem nota não são reembolsados. O pagamento é feito em até 5 dias úteis depois da aprovação."),
        ],
    ],
}


def build(doc: dict) -> None:
    styles = getSampleStyleSheet()
    h1 = ParagraphStyle("h1", parent=styles["Title"], fontSize=20, spaceAfter=6)
    note = ParagraphStyle("note", parent=styles["Italic"], fontSize=9, textColor="#777777", spaceAfter=18)
    h2 = ParagraphStyle("h2", parent=styles["Heading2"], fontSize=14, spaceBefore=12)
    body = ParagraphStyle("body", parent=styles["BodyText"], fontSize=11, leading=16)
    story = [Paragraph(doc["titulo"], h1), Paragraph(AVISO, note)]
    for i, page in enumerate(doc["paginas"]):
        if i:
            story.append(PageBreak())
        for title, text in page:
            story += [Paragraph(title, h2), Paragraph(text, body), Spacer(1, 6)]
    SimpleDocTemplate(str(OUT / doc["arquivo"]), pagesize=A4, leftMargin=2.2 * cm, rightMargin=2.2 * cm,
                      topMargin=2 * cm, title=doc["titulo"], author="Empresa Exemplo (fictícia)").build(story)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for doc in (MANUAL, GUIA_TI, VIAGENS):
        build(doc)
    print(f"PDFs gerados em {OUT}")
