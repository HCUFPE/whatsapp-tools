-- Template: T03 (confirma_exame) | Fluxo: F02 | Janela: D+7 (7 dias antes)
with parametros_hospital as (
    select
        MAX(case when nome = 'P_HOSPITAL_END_COMPLETO' then valor end) as endereco,
        MAX(case when nome = 'P_HOSPITAL_RAZAO_SOCIAL' then valor end) as razao_social,
        MAX(case when nome = 'P_HOSPITAL_END_FONE' then valor end) as telefone,
        MAX(case when nome = 'P_HOSPITAL_SIGLA' then valor end) as sigla
    from
        (
            select
                nome,
                case
                    when COUNT(distinct nullif(BTRIM(vlr_texto), '')) = 1
                        then MAX(nullif(BTRIM(vlr_texto), ''))
                    end as valor
            from
                agh.agh_parametros
            where
                nome in (
                         'P_HOSPITAL_END_COMPLETO',
                         'P_HOSPITAL_RAZAO_SOCIAL',
                         'P_HOSPITAL_END_FONE',
                         'P_HOSPITAL_SIGLA'
                    )
            group by
                nome) valores),

     instituicoes as (
         select
             ih.seq::text as hospital_seq,
             ih.nome::text as nome,
             row_to_json(ih.*) as cadastro
         from
             agh.agh_instituicoes_hospitalares ih),

     hospital_padrao as (
         select
             coalesce(
                     (select MAX(i.hospital_seq)
                      from instituicoes i
                      where UPPER(coalesce(i.cadastro ->>'ind_local', ''))
                                in ('S', 'TRUE', '1')
                      having COUNT(*) = 1),
                     (select MAX(i.hospital_seq)
                      from instituicoes i
                      having COUNT(*) = 1)
             ) as hospital_seq),

     agendamentos as (
         select
             atd.pac_codigo,
             hed.dthr_agenda::timestamp as data_agendada,
             hed.dthr_agenda::time as hora_agendada,
             see.seqp as sala,
             hed.tme_seq,
             esp.nome_especialidade::text as especialidade,
             unf.descricao::text as unidade_funcional,
             coalesce(ph.razao_social, ih.nome, ph.sigla) as nome_hospital,
             ih.hospital_seq,
             exa.descricao::text as exame_nome,
             recomendacao.descricao::text as recomendacao,
             sis.descricao::text as situacao
         from
             agh.ael_horario_exame_disps hed
                 join agh.ael_grade_agenda_exames gae
                      on
                          gae.unf_seq = hed.gae_unf_seq
                              and gae.seqp = hed.gae_seqp
                 join agh.ael_salas_executoras_exames see
                      on
                          see.seqp = gae.see_seqp
                              and see.unf_seq = gae.see_unf_seq
                 join agh.ael_item_horario_agendados iha
                      on
                          iha.hed_dthr_agenda = hed.dthr_agenda
                              and iha.hed_gae_seqp = hed.gae_seqp
                              and iha.hed_gae_unf_seq = hed.gae_unf_seq
                 join agh.ael_item_solicitacao_exames ise
                      on
                          ise.soe_seq = iha.ise_soe_seq
                              and ise.seqp = iha.ise_seqp
                 join agh.ael_solicitacao_exames soe
                      on
                          soe.seq = ise.soe_seq
                 join agh.agh_atendimentos atd
                      on
                          atd.seq = soe.atd_seq
                 join agh.agh_unidades_funcionais unf
                      on
                          unf.seq = see.unf_seq
                 join agh.ael_exames exa
                      on
                          exa.sigla = ise.ufe_ema_exa_sigla
                 left join agh.agh_especialidades esp
                           on
                               esp.seq = atd.esp_seq
                 left join agh.ael_recomendacoes_exame recomendacao
                           on
                               recomendacao.ema_exa_sigla = ise.ufe_ema_exa_sigla
                                   and recomendacao.ema_man_seq = ise.ufe_ema_man_seq
                 left join agh.ael_sit_item_solicitacoes sis
                           on
                               sis.codigo = ise.sit_codigo
                 cross join parametros_hospital ph
                 cross join hospital_padrao hp
                 left join instituicoes ih
                           on
                               ih.hospital_seq = coalesce(
                                       nullif(row_to_json(unf.*) ->>'ih_seq', ''),
                                       nullif(row_to_json(unf.*) ->>'instituicao_hospitalar_seq', ''),
                                       hp.hospital_seq
                                                 )
         where
             ise.sit_codigo = 'AG'
           and hed.dthr_agenda >= CURRENT_DATE + INTERVAL '7 days'
           and hed.dthr_agenda < CURRENT_DATE + INTERVAL '8 days'),

     lista as (
         select
             ag.nome_hospital,
             ag.hospital_seq,
             ag.pac_codigo,
             ag.data_agendada,
             ag.hora_agendada,
             STRING_AGG(
                 distinct ag.exame_nome, CHR(10) order by ag.exame_nome
             ) as exame_nome,
             STRING_AGG(
                 distinct ag.especialidade, ', ' order by ag.especialidade
             ) as especialidade,
             STRING_AGG(
                 distinct ag.unidade_funcional, ', ' order by ag.unidade_funcional
             ) as unidade_funcional,
             STRING_AGG(
                 distinct ag.sala::text, ', ' order by ag.sala::text
             ) as sala,
             STRING_AGG(
                 distinct ag.tme_seq::text, ', ' order by ag.tme_seq::text
             ) as tme_seq,
             STRING_AGG(
                 distinct ag.recomendacao, CHR(10) order by ag.recomendacao
             ) as recomendacao,
             STRING_AGG(
                 distinct ag.situacao, ', ' order by ag.situacao
             ) as situacao
         from
             agendamentos ag
         group by
             ag.nome_hospital,
             ag.hospital_seq,
             ag.pac_codigo,
             ag.data_agendada,
             ag.hora_agendada),

     pacientes_distintos as (
         select
             distinct pac_codigo
         from
             lista
         where
             pac_codigo is not null),
-- CONTATOS DOS PACIENTES
     contatos_formatados as (
         select
             cop.pac_codigo,
             cop.codigo,
             cop.tipo_contato,
             cop.ddd,
             cop.nro_fone,
             FORMAT(
                     '%s: (0%s) %s',
                     case cop.tipo_contato
                         when 'CE' then 'CELULAR'
                         when 'RE' then 'RESIDENCIAL'
                         when 'RC' then 'RECADO'
                         when 'CO' then 'COMERCIAL'
                         when 'EM' then 'EMERGENCIAL'
                         else coalesce(cop.tipo_contato::text, 'OUTRO')
                         end,
                     cop.ddd,
                     cop.nro_fone
             ) as contato_formatado,
-- DDD + TELEFONE, SOMENTE NÚMEROS
             REGEXP_REPLACE(
                     CONCAT(
                             coalesce(cop.ddd::text, ''),
                             coalesce(cop.nro_fone::text, '')
                     ),
                     '[^0-9]',
                     '',
                     'g'
             ) as telefone_com_ddd,
-- TELEFONE SEM DDD, PARA VALIDAR O RESIDENCIAL E O RECADO
             REGEXP_REPLACE(
                     BTRIM(coalesce(cop.nro_fone::text, '')),
                     '[^0-9]',
                     '',
                     'g'
             ) as numero_limpo
         from
             agh.aip_contatos_pacientes cop
                 join pacientes_distintos pd
                      on
                          pd.pac_codigo = cop.pac_codigo),
-- PRIORIDADE:
-- 1. CE = CELULAR
-- 2. RE = RESIDENCIAL, SOMENTE SE COMEÇAR COM 9
-- 3. RC = RECADO, SOMENTE SE COMEÇAR COM 9
-- 4. NULL
     contatos_agregados as (
         select
             pac_codigo,
             STRING_AGG(
                     contato_formatado,
                     CHR(10) order by
                                           case when tipo_contato = 'CE' then 0 else 1 end,
                     tipo_contato,
                     ddd,
                     nro_fone
             ) as contatos,
             coalesce(

                 -- PRIMEIRA OPÇÃO: CELULAR
                     (
                         ARRAY_AGG(
                                 nullif(telefone_com_ddd, '') order by codigo
                         ) filter (
                                                   where tipo_contato = 'CE'
                                                     and nullif(telefone_com_ddd, '') is not null
                                               )
                         )[1],

                                       -- SEGUNDA OPÇÃO: RESIDENCIAL COMEÇANDO COM 9
                                           (
                                               ARRAY_AGG(
                                                   nullif(telefone_com_ddd, '')
                                                   order by codigo
                                               ) filter (
                                                   where tipo_contato = 'RE'
                                                     and numero_limpo like '9%'
                                                     and numero_limpo <> ''
                                                     and nullif(telefone_com_ddd, '') is not null
                                               )
                                           )[1],

                                       -- TERCEIRA OPÇÃO: RECADO COMEÇANDO COM 9
                                           (
                                               ARRAY_AGG(
                                                   nullif(telefone_com_ddd, '')
                                                   order by codigo
                                               ) filter (
                                                   where tipo_contato = 'RC'
                                                     and numero_limpo like '9%'
                                                     and numero_limpo <> ''
                                                     and nullif(telefone_com_ddd, '') is not null
                                               )
                                           )[1]

                                   ) as num_telefone
         from
             contatos_formatados
         group by
             pac_codigo),

     dados as (
         select
             li.nome_hospital,
             li.hospital_seq,
             li.pac_codigo as codigo_paciente,
             pac.prontuario,
             coalesce(
                     nullif(BTRIM(pac.nome_social), ''),
                     pac.nome
             ) as paciente,
             ct.contatos,
             ct.num_telefone,
             li.data_agendada,
             li.hora_agendada,
             li.exame_nome,
             li.especialidade,
             li.unidade_funcional,
             li.sala,
             li.tme_seq,
             li.recomendacao,
             li.situacao
         from
             lista li
                 join agh.aip_pacientes pac
                      on
                          pac.codigo = li.pac_codigo
                 left join contatos_agregados ct
                           on
                               ct.pac_codigo = li.pac_codigo),

     hospital_endereco as (
         select
             i.hospital_seq,
             i.nome,
             case
                 when LENGTH(
                         REGEXP_REPLACE(
                                 i.cadastro ->>'cep',
                                 '[^0-9]',
                                 '',
                                 'g'
                         )
                      ) between 1 and 8
                     then LPAD(
                         REGEXP_REPLACE(
                                 i.cadastro ->>'cep',
                                 '[^0-9]',
                                 '',
                                 'g'
                         ),
                         8,
                         '0'
                          )
                 end as cep
         from
             instituicoes i
         where
             i.hospital_seq in (
                 select
                     distinct hospital_seq
                 from
                     dados)),

     enderecos_hospitais as (
         select
             h.hospital_seq,
             v.endereco
         from
             hospital_endereco h
                 left join lateral (
                 select
                     case
                         when COUNT(distinct e.endereco) = 1
                             then MIN(e.endereco)
                         end as endereco
                 from
                     (
                         select
                             nullif(
                                     CONCAT_WS(
                                             ', ',
                                             nullif(TRIM(c.logradouro::text), ''),
                                             nullif(TRIM(c.bairro::text), '')
                                     ),
                                     ''
                             ) as endereco
                         from
                             agh.v_aip_ceps c
                         where
                             (
                                 h.cep is not null
                                     and LPAD(
                                                 REGEXP_REPLACE(
                                                         c.cep::text,
                                                         '[^0-9]',
                                                         '',
                                                         'g'
                                                 ),
                                                 8,
                                                 '0'
                                         ) = h.cep
                                 )
                            or (
                             h.cep is null
                                 and UPPER(BTRIM(c.nome::text)) =
                                     UPPER(BTRIM(h.nome))
                             )) e
                     ) v on
                 true)

SELECT d.data_agendada::date as "DATA_REFERENCIA",
-- PREFIXO 55 SOMENTE QUANDO EXISTIR TELEFONE
case
    when nullif(
            REGEXP_REPLACE(
                    d.num_telefone,
                    '[^0-9]',
                    '',
                    'g'
            ),
            ''
         ) is not null
        then '55' || REGEXP_REPLACE(
            d.num_telefone,
            '[^0-9]',
            '',
            'g'
                     )
    else null
    end as "num_telefone",
d.nome_hospital as "HOSPITAL_NOME",
d.prontuario as "PRONTUARIO",
d.paciente as "PACIENTE_NOME",
d.exame_nome as "EXAME_NOME",
TO_CHAR(
        d.data_agendada,
        'DD/MM/YYYY'
) as "DATA",
TO_CHAR(
        d.hora_agendada,
        'HH24:MI'
) as "HORA",
coalesce(
        ph.endereco,
        eh.endereco
) as "ENDERECO",
d.unidade_funcional as "LOCAL",
coalesce(nullif(BTRIM(d.recomendacao), ''), '-') as "ORIENTACOES",
ph.telefone as "TELEFONE_CONTATO"
from
    dados d
        cross join parametros_hospital ph
        left join enderecos_hospitais eh
                  on
                      eh.hospital_seq = d.hospital_seq
order by
    d.codigo_paciente,
    d.nome_hospital,
    d.data_agendada,
    d.hora_agendada;