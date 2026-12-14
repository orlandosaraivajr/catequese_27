from django.conf import settings
from django.db import models
from django.utils import timezone


class Acesso(models.Model):
    """Âncora das permissões de acesso às áreas restritas (não cria tabela).

    As permissões são entregues aos grupos "secretaria" e "coordenacao"
    (ver core/acessos.py e a migração 0008).
    """

    class Meta:
        managed = False
        default_permissions = ()
        permissions = [
            ("acessar_secretaria", "Pode acessar a secretaria (listar, imprimir, assinar e remover fichas)"),
            ("acessar_coordenacao", "Pode acessar a coordenação (turmas, totais e relatório)"),
        ]


class TurmaBase(models.Model):
    """Campos e regras comuns às turmas/horários gerenciáveis pela coordenação.

    Substitui as escolhas fixas que antes viviam em código (comentar/descomentar
    uma tupla para "desativar" um horário). Ativar, desativar, criar uma turma
    nova ou definir o limite de vagas passa a ser um cadastro, não um deploy.

    Cada subclasse concreta deve ser referenciada por uma ForeignKey com
    related_name="inscritos", usado no cálculo das vagas.
    """

    nome = models.CharField(max_length=150)
    ativa = models.BooleanField(default=True)
    vagas_maximas = models.PositiveIntegerField(
        blank=True, null=True,
        help_text="Deixe em branco para não limitar o número de inscritos.",
    )
    # A turma aceita nascidos entre idade_maxima (data mais antiga, alunos mais velhos)
    # e idade_minima (data mais recente, alunos mais novos), inclusive.
    idade_minima = models.DateField(
        blank=True, null=True,
        help_text="Data de nascimento mais recente aceita (alunos mais novos). Deixe em branco para não restringir.",
    )
    idade_maxima = models.DateField(
        blank=True, null=True,
        help_text="Data de nascimento mais antiga aceita (alunos mais velhos). Deixe em branco para não restringir.",
    )
    ordem = models.PositiveIntegerField(default=0)
    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        abstract = True
        ordering = ["ordem", "nome"]

    def __str__(self):
        return self.nome

    @property
    def vagas_ocupadas(self):
        return self.inscritos.count()

    @property
    def vagas_disponiveis(self):
        if self.vagas_maximas is None:
            return None
        return max(self.vagas_maximas - self.vagas_ocupadas, 0)

    @property
    def lotada(self):
        return self.vagas_maximas is not None and self.vagas_ocupadas >= self.vagas_maximas


class TurmaCatequeseInfantil(TurmaBase):
    """Turma/horário da Catequese Infantil."""

    class Meta(TurmaBase.Meta):
        verbose_name = 'Turma Catequese Infantil'
        verbose_name_plural = 'Turmas Catequese Infantil'


class TurmaSementinha(TurmaBase):
    """Turma/horário da Sementinha (crianças menores que as da Catequese Infantil)."""

    class Meta(TurmaBase.Meta):
        verbose_name = 'Turma Sementinha'
        verbose_name_plural = 'Turmas Sementinha'


class TurmaCrisma(TurmaBase):
    """Turma/horário da Crisma."""

    class Meta(TurmaBase.Meta):
        verbose_name = 'Turma Crisma'
        verbose_name_plural = 'Turmas Crisma'


class TurmaCatequeseAdulto(TurmaBase):
    """Turma/horário da Catequese de Adultos."""

    class Meta(TurmaBase.Meta):
        verbose_name = 'Turma Catequese Adulto'
        verbose_name_plural = 'Turmas Catequese Adulto'


class TurmaPerseveranca_MEJ(TurmaBase):
    """Turma/horário da Perseverança / MEJ."""

    class Meta(TurmaBase.Meta):
        verbose_name = 'Turma MEJ'
        verbose_name_plural = 'Turmas MEJ'


class CatequeseInfantilModel(models.Model):
    SEXO_CHOICES = (
        ("M", "Masculino"),
        ("F", "Feminino"),
    )

    nome = models.CharField(max_length=150)
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES)
    data_nascimento = models.DateField()
    naturalidade = models.CharField(max_length=100, blank=True, null=True)

    nome_pai = models.CharField(max_length=150, default='')
    nome_mae = models.CharField(max_length=150, default='')

    endereco = models.CharField(max_length=255)
    cidade = models.CharField(max_length=100)
    uf = models.CharField(max_length=2)

    celular_pai = models.CharField(max_length=20, default='')
    celular_mae = models.CharField(max_length=20, default='')

    batizado = models.BooleanField(default=False)
    batizado_data = models.DateField(blank=True, null=True)
    batizado_diocese = models.CharField(max_length=150, blank=True, null=True)
    batizado_paroquia = models.CharField(max_length=150, blank=True, null=True)
    batizado_celebrante = models.CharField(max_length=150, blank=True, null=True)
    
    turma = models.ForeignKey(
        TurmaCatequeseInfantil, on_delete=models.PROTECT, related_name="inscritos",
    )

    possui_deficiencia = models.BooleanField(default=False)
    descricao_deficiencia = models.TextField(blank=True, null=True)

    possui_transtorno = models.BooleanField(default=False)
    descricao_transtorno = models.TextField(blank=True, null=True)

    medicamento_uso_continuo = models.BooleanField(default=False)
    descricao_medicamento = models.TextField(blank=True, null=True)
    medicamento_horario = models.CharField(max_length=100, blank=True, null=True)

    acompanhamento_psicologico = models.BooleanField(default=False)
    descricao_acompanhamento = models.TextField(blank=True, null=True)

    # Termo de uso de Imagem

    nome_responsavel = models.CharField(max_length=150)
    cpf_responsavel = models.CharField(max_length=14)
    endereco_responsavel = models.CharField(max_length=255)

    # Ficha Impressa
    ficha_impressa = models.BooleanField(default=False)
    ficha_assinada = models.BooleanField(default=False)

    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Catequese Infantil'
        verbose_name_plural = 'Catequese Infantil'

    def __str__(self):
        return self.nome


class SementinhaModel(models.Model):
    """Pré-cadastro da Sementinha: mesmos dados da Catequese Infantil."""

    SEXO_CHOICES = (
        ("M", "Masculino"),
        ("F", "Feminino"),
    )

    nome = models.CharField(max_length=150)
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES)
    data_nascimento = models.DateField()
    naturalidade = models.CharField(max_length=100, blank=True, null=True)

    nome_pai = models.CharField(max_length=150, default='')
    nome_mae = models.CharField(max_length=150, default='')

    endereco = models.CharField(max_length=255)
    cidade = models.CharField(max_length=100)
    uf = models.CharField(max_length=2)

    celular_pai = models.CharField(max_length=20, default='')
    celular_mae = models.CharField(max_length=20, default='')

    batizado = models.BooleanField(default=False)
    batizado_data = models.DateField(blank=True, null=True)
    batizado_diocese = models.CharField(max_length=150, blank=True, null=True)
    batizado_paroquia = models.CharField(max_length=150, blank=True, null=True)
    batizado_celebrante = models.CharField(max_length=150, blank=True, null=True)
    
    turma = models.ForeignKey(
        TurmaSementinha, on_delete=models.PROTECT, related_name="inscritos",
    )

    possui_deficiencia = models.BooleanField(default=False)
    descricao_deficiencia = models.TextField(blank=True, null=True)

    possui_transtorno = models.BooleanField(default=False)
    descricao_transtorno = models.TextField(blank=True, null=True)

    medicamento_uso_continuo = models.BooleanField(default=False)
    descricao_medicamento = models.TextField(blank=True, null=True)
    medicamento_horario = models.CharField(max_length=100, blank=True, null=True)

    acompanhamento_psicologico = models.BooleanField(default=False)
    descricao_acompanhamento = models.TextField(blank=True, null=True)

    # Termo de uso de Imagem

    nome_responsavel = models.CharField(max_length=150)
    cpf_responsavel = models.CharField(max_length=14)
    endereco_responsavel = models.CharField(max_length=255)

    # Ficha Impressa
    ficha_impressa = models.BooleanField(default=False)
    ficha_assinada = models.BooleanField(default=False)

    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Sementinha'
        verbose_name_plural = 'Sementinha'

    def __str__(self):
        return self.nome


class CrismaModel(models.Model):
    SEXO_CHOICES = (
        ("M", "Masculino"),
        ("F", "Feminino"),
    )
    
    nome = models.CharField(max_length=150)
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES)
    data_nascimento = models.DateField()
    naturalidade = models.CharField(max_length=100, blank=True, null=True)

    nome_pai = models.CharField(max_length=150, default='')
    nome_mae = models.CharField(max_length=150, default='')

    endereco = models.CharField(max_length=255)
    cidade = models.CharField(max_length=100)
    uf = models.CharField(max_length=2)

    celular_pai = models.CharField(max_length=20, default='')
    celular_mae = models.CharField(max_length=20, default='')

    batizado = models.BooleanField(default=False)
    batizado_data = models.DateField(blank=True, null=True)
    batizado_diocese = models.CharField(max_length=150, blank=True, null=True)
    batizado_paroquia = models.CharField(max_length=150, blank=True, null=True)
    batizado_celebrante = models.CharField(max_length=150, blank=True, null=True)
    
    primeira_eucaristia = models.BooleanField(default=False)
    primeira_eucaristia_data = models.DateField(blank=True, null=True)
    primeira_eucaristia_diocese = models.CharField(max_length=150, blank=True, null=True)
    primeira_eucaristia_paroquia = models.CharField(max_length=150, blank=True, null=True)
    primeira_eucaristia_celebrante = models.CharField(max_length=150, blank=True, null=True)
   
    turma = models.ForeignKey(
        TurmaCrisma, on_delete=models.PROTECT, related_name="inscritos",
    )

    padrinho_nome = models.CharField(max_length=150, blank=True, null=True, default='')    
    padrinho_celular = models.CharField(max_length=20, blank=True, null=True, default='')

    # Apoio Especial

    possui_deficiencia = models.BooleanField(default=False)
    descricao_deficiencia = models.TextField(blank=True, null=True)
    
    possui_transtorno = models.BooleanField(default=False)
    descricao_transtorno = models.TextField(blank=True, null=True)
    
    medicamento_uso_continuo = models.BooleanField(default=False)
    descricao_medicamento = models.TextField(blank=True, null=True)
    medicamento_horario = models.CharField(max_length=100, blank=True, null=True)
    
    acompanhamento_psicologico = models.BooleanField(default=False)
    descricao_acompanhamento = models.TextField(blank=True, null=True)

    # Termo de uso de Imagem
    
    nome_responsavel = models.CharField(max_length=150,default='')
    cpf_responsavel = models.CharField(max_length=14,default='')
    endereco_responsavel = models.CharField(max_length=255,default='')
    
    # Ficha Impressa
    ficha_impressa = models.BooleanField(default=False)
    ficha_assinada = models.BooleanField(default=False)
    
    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Crisma'
        verbose_name_plural = 'Crisma'

    def __str__(self):
        return self.nome


class Perseveranca_MEJ_Model(models.Model):
    SEXO_CHOICES = (
        ("M", "Masculino"),
        ("F", "Feminino"),
    )
    
    nome = models.CharField(max_length=150)
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES)
    data_nascimento = models.DateField()
    naturalidade = models.CharField(max_length=100, blank=True, null=True)

    nome_pai = models.CharField(max_length=150, default='')
    nome_mae = models.CharField(max_length=150, default='')

    endereco = models.CharField(max_length=255)
    cidade = models.CharField(max_length=100)
    uf = models.CharField(max_length=2)

    celular_pai = models.CharField(max_length=20, default='')
    celular_mae = models.CharField(max_length=20, default='')

    batizado = models.BooleanField(default=False)
    batizado_data = models.DateField(blank=True, null=True)
    batizado_diocese = models.CharField(max_length=150, blank=True, null=True)
    batizado_paroquia = models.CharField(max_length=150, blank=True, null=True)
    batizado_celebrante = models.CharField(max_length=150, blank=True, null=True)

    primeira_eucaristia = models.BooleanField(default=False)
    primeira_eucaristia_data = models.DateField(blank=True, null=True)
    primeira_eucaristia_diocese = models.CharField(max_length=150, blank=True, null=True)
    primeira_eucaristia_paroquia = models.CharField(max_length=150, blank=True, null=True)
    primeira_eucaristia_celebrante = models.CharField(max_length=150, blank=True, null=True)

    turma = models.ForeignKey(
        TurmaPerseveranca_MEJ, on_delete=models.PROTECT, related_name="inscritos",
    )
    
    possui_deficiencia = models.BooleanField(default=False)
    descricao_deficiencia = models.TextField(blank=True, null=True)
    
    possui_transtorno = models.BooleanField(default=False)
    descricao_transtorno = models.TextField(blank=True, null=True)
    
    medicamento_uso_continuo = models.BooleanField(default=False)
    descricao_medicamento = models.TextField(blank=True, null=True)
    medicamento_horario = models.CharField(max_length=100, blank=True, null=True)
    
    acompanhamento_psicologico = models.BooleanField(default=False)
    descricao_acompanhamento = models.TextField(blank=True, null=True)
    
    # Termo de uso de Imagem
    
    nome_responsavel = models.CharField(max_length=150)
    cpf_responsavel = models.CharField(max_length=14)
    endereco_responsavel = models.CharField(max_length=255)
    
    # Ficha Impressa
    ficha_impressa = models.BooleanField(default=False)
    ficha_assinada = models.BooleanField(default=False)

    criado_em = models.DateTimeField(default=timezone.now)
    
    class Meta:
        verbose_name = 'MEJ'
        verbose_name_plural = 'MEJ'

    def __str__(self):
        return self.nome


class CatequeseAdultoModel(models.Model):
    SEXO_CHOICES = (
        ("M", "Masculino"),
        ("F", "Feminino"),
    )
    nome = models.CharField(max_length=150)
    cpf = models.CharField(max_length=14,default='')
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES)
    celular = models.CharField(max_length=20, default='')
    data_nascimento = models.DateField()
    naturalidade = models.CharField(max_length=100, blank=True, null=True)

    nome_pai = models.CharField(max_length=150, default='')
    nome_mae = models.CharField(max_length=150, default='')

    endereco = models.CharField(max_length=255)
    cidade = models.CharField(max_length=100)
    uf = models.CharField(max_length=2)
    estado_civil = models.CharField(max_length=50)

    batizado = models.BooleanField(default=False)
    batizado_data = models.DateField(blank=True, null=True)
    batizado_diocese = models.CharField(max_length=150, blank=True, null=True)
    batizado_paroquia = models.CharField(max_length=150, blank=True, null=True)
    batizado_celebrante = models.CharField(max_length=150, blank=True, null=True)
    
    primeira_eucaristia = models.BooleanField(default=False)
    primeira_eucaristia_data = models.DateField(blank=True, null=True)
    primeira_eucaristia_diocese = models.CharField(max_length=150, blank=True, null=True)
    primeira_eucaristia_paroquia = models.CharField(max_length=150, blank=True, null=True)
    primeira_eucaristia_celebrante = models.CharField(max_length=150, blank=True, null=True)

    casado_igreja = models.BooleanField(default=False)
    casado_igreja_data = models.DateField(blank=True, null=True)
    casado_igreja_diocese = models.CharField(max_length=150, blank=True, null=True)
    casado_igreja_paroquia = models.CharField(max_length=150, blank=True, null=True)
    casado_igreja_celebrante = models.CharField(max_length=150, blank=True, null=True)

    turma = models.ForeignKey(
        TurmaCatequeseAdulto, on_delete=models.PROTECT, related_name="inscritos",
    )

    padrinho_nome = models.CharField(max_length=150, blank=True, null=True, default='')    
    padrinho_celular = models.CharField(max_length=20, blank=True, null=True, default='')
    
    # Ficha Impressa
    ficha_impressa = models.BooleanField(default=False)
    ficha_assinada = models.BooleanField(default=False)

    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Catequese Adulto'
        verbose_name_plural = 'Catequese Adulto'

    def __str__(self):
        return self.nome
    
class NoivoModel(models.Model):
    nome_noivo = models.CharField(max_length=150)
    endereco_noivo = models.CharField(max_length=255)
    celular_noivo = models.CharField(max_length=20, default='')
    data_nascimento_noivo = models.DateField()
    profissao_noivo = models.CharField(max_length=100)
    local_trabalho_noivo = models.CharField(max_length=100)
    religiao_noivo = models.CharField(max_length=100)
    restricao_alimentar_noivo = models.CharField(max_length=100)
    nome_pai_noivo = models.CharField(max_length=150, default='')
    nome_mae_noivo = models.CharField(max_length=150, default='')
    endereco_pais_noivo = models.CharField(max_length=255)
    celular_pais_noivo = models.CharField(max_length=20, default='')
    religiao_pais_noivo = models.CharField(max_length=100)

    nome_noiva = models.CharField(max_length=150)
    endereco_noiva = models.CharField(max_length=255)
    celular_noiva = models.CharField(max_length=20, default='')
    data_nascimento_noiva = models.DateField()
    profissao_noiva = models.CharField(max_length=100)
    local_trabalho_noiva = models.CharField(max_length=100)
    religiao_noiva = models.CharField(max_length=100)
    restricao_alimentar_noiva = models.CharField(max_length=100)
    nome_pai_noiva = models.CharField(max_length=150, default='')
    nome_mae_noiva = models.CharField(max_length=150, default='')
    endereco_pais_noiva = models.CharField(max_length=255)
    celular_pais_noiva = models.CharField(max_length=20, default='')
    religiao_pais_noiva = models.CharField(max_length=100)      
    
    data_provavel_casamento = models.DateField()
    paroquia_casamento = models.CharField(max_length=100)      

    # Ficha Impressa
    ficha_impressa = models.BooleanField(default=False)
    ficha_assinada = models.BooleanField(default=False)

    criado_em = models.DateTimeField(default=timezone.now)
    
    class Meta:
        verbose_name = 'Noivos'
        verbose_name_plural = 'Noivos'

    def __str__(self):
        return self.nome_noivo + " e " + self.nome_noiva


class CoroinhaModel(models.Model):
    SEXO_CHOICES = (
        ("M", "Masculino"),
        ("F", "Feminino"),
    )
    nome = models.CharField(max_length=150)
    sexo = models.CharField(max_length=1, choices=SEXO_CHOICES)
    data_nascimento = models.DateField()
    endereco = models.CharField(max_length=255)
    cidade = models.CharField(max_length=100)
    uf = models.CharField(max_length=2)

    nome_pai = models.CharField(max_length=150, default='')
    celular_pai = models.CharField(max_length=20, default='')
    nome_mae = models.CharField(max_length=150, default='')
    celular_mae = models.CharField(max_length=20, default='')

    # Termo de uso de Imagem

    nome_responsavel = models.CharField(max_length=150)
    cpf_responsavel = models.CharField(max_length=14)
    endereco_responsavel = models.CharField(max_length=255)

    # Ficha Impressa
    ficha_impressa = models.BooleanField(default=False)
    ficha_assinada = models.BooleanField(default=False)

    criado_em = models.DateTimeField(default=timezone.now)

    class Meta:
        verbose_name = 'Coroinha'
        verbose_name_plural = 'Coroinhas'

    def __str__(self):
        return self.nome


class LogFicha(models.Model):
    """Histórico das ações sobre as fichas (pré-cadastro, impressão, assinatura...).

    Não usa ForeignKey para a ficha: o log precisa sobreviver à remoção ou à
    transferência dela. Por isso guarda a pastoral, o id e uma cópia do nome.
    O nome do usuário também é copiado, para o histórico continuar legível
    mesmo que o usuário seja apagado.
    """

    CADASTRO = 'cadastro'
    IMPRESSAO = 'impressao'
    REIMPRESSAO = 'reimpressao'
    ASSINATURA = 'assinatura'
    REMOCAO = 'remocao'
    TRANSFERENCIA = 'transferencia'
    TROCA_TURMA = 'troca_turma'
    ACOES = [
        (CADASTRO, 'Pré-cadastro enviado'),
        (IMPRESSAO, 'Impressão'),
        (REIMPRESSAO, 'Reimpressão'),
        (ASSINATURA, 'Marcada como assinada'),
        (REMOCAO, 'Remoção'),
        (TRANSFERENCIA, 'Transferência entre pastorais'),
        (TROCA_TURMA, 'Troca de turma'),
    ]

    PASTORAIS = [
        ('catequese_infantil', 'Catequese Infantil'),
        ('sementinha', 'Sementinha'),
        ('crisma', 'Crisma'),
        ('mej', 'MEJ'),
        ('catequese_adulto', 'Catequese Adulto'),
        ('noivos', 'Noivos'),
        ('coroinhas', 'Coroinhas'),
    ]

    SEM_AUTENTICACAO = 'sem autenticação'

    acao = models.CharField('ação', max_length=20, choices=ACOES)
    pastoral = models.CharField(max_length=30, choices=PASTORAIS)
    ficha_id = models.PositiveIntegerField('nº da ficha')
    nome_ficha = models.CharField('nome', max_length=310)
    detalhe = models.CharField(max_length=255, blank=True, default='')
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL,
        related_name='logs_fichas', verbose_name='usuário',
    )
    usuario_nome = models.CharField('usuário', max_length=150, default=SEM_AUTENTICACAO)
    criado_em = models.DateTimeField('data e hora', auto_now_add=True, db_index=True)

    class Meta:
        ordering = ['-criado_em', '-id']
        verbose_name = 'log de ficha'
        verbose_name_plural = 'logs de fichas'

    def __str__(self):
        return f"{self.get_acao_display()} · {self.nome_ficha} · {self.usuario_nome}"
