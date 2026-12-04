-- Template: T05 (confirma_disponibilidade_cirurgica) | Fluxo: F04 | Janela: D+7 (7 dias antes)
WITH parametros_hospital AS (SELECT MAX(CASE WHEN nome = 'P_HOSPITAL_END_COMPLETO' THEN valor END) AS endereco,
                                    MAX(CASE WHEN nome = 'P_HOSPITAL_RAZAO_SOCIAL' THEN valor END) AS razao_social,
                                    MAX(CASE WHEN nome = 'P_HOSPITAL_SIGLA' THEN valor END)        AS sigla,
                                    MAX(CASE WHEN nome = 'P_HOSPITAL_END_FONE' THEN valor END)     AS telefone
                             FROM (SELECT nome,
                                          CASE
                                              WHEN COUNT(DISTINCT NULLIF(BTRIM(vlr_texto), '')) = 1
                                                  THEN MAX(NULLIF(BTRIM(vlr_texto), ''))
                                              END AS valor
                                   FROM agh.agh_parametros
                                   WHERE nome IN (
                                                  'P_HOSPITAL_END_COMPLETO',
                                                  'P_HOSPITAL_RAZAO_SOCIAL',
                                                  'P_HOSPITAL_SIGLA',
                                                  'P_HOSPITAL_END_FONE'
                                       )
                                   GROUP BY nome) p),

-- CIRURGIAS: HOJE ATÉ OS PRÓXIMOS 3 DIAS
     cirurgias_filtradas AS (SELECT crg.seq,
                                    crg.pac_codigo,
                                    crg.esp_seq,
                                    crg.unf_seq,
                                    crg."data",
                                    crg.dthr_prev_inicio,
                                    vlmc.situacao
                             FROM agh.mbc_cirurgias crg
                                      JOIN agh.v_lista_mbc_cirurgias vlmc
                                           ON vlmc.seq = crg.seq
                             WHERE crg."data" >= CURRENT_DATE + INTERVAL '7 days'
                               AND crg."data" < CURRENT_DATE + INTERVAL '8 days'
                               AND vlmc.situacao = 'AGND'),
     pacientes_distintos AS (SELECT DISTINCT pac_codigo
                             FROM cirurgias_filtradas
                             WHERE pac_codigo IS NOT NULL),

-- CONTATOS DOS PACIENTES
     contatos_formatados AS (SELECT cop.pac_codigo,
                                    cop.codigo,
                                    cop.tipo_contato,

                                    FORMAT(
                                            '%s: (0%s) %s',
                                            CASE cop.tipo_contato
                                                WHEN 'CE' THEN 'CELULAR'
                                                WHEN 'RE' THEN 'RESIDENCIAL'
                                                WHEN 'RC' THEN 'RECADO'
                                                WHEN 'CO' THEN 'COMERCIAL'
                                                WHEN 'EM' THEN 'EMERGENCIAL'
                                                ELSE COALESCE(cop.tipo_contato::text, 'OUTRO')
                                                END,
                                            cop.ddd,
                                            cop.nro_fone
                                    )                             AS contato_formatado,

                                    CONCAT(cop.ddd, cop.nro_fone) AS celular,

                                    REGEXP_REPLACE(
                                            BTRIM(COALESCE(cop.nro_fone::text, '')),
                                            '[^0-9]',
                                            '',
                                            'g'
                                    )                             AS numero_limpo

                             FROM agh.aip_contatos_pacientes cop
                                      JOIN pacientes_distintos pd
                                           ON pd.pac_codigo = cop.pac_codigo),

-- PRIORIDADE:
-- 1. CELULAR (CE)
-- 2. RESIDENCIAL (RE), SOMENTE SE COMEÇAR COM 9
-- 3. RECADO (RC), SOMENTE SE COMEÇAR COM 9
-- 4. NULL
     contatos_agregados AS (SELECT pac_codigo,

                                   COALESCE(
                                           STRING_AGG(
                                               DISTINCT contato_formatado, CHR(10)
                                           ),
                                           ''
                                   )                      AS contatos,

                                   COALESCE(

                                       -- PRIMEIRA OPÇÃO: CELULAR
                                           (
                                               ARRAY_AGG(
                                                       NULLIF(
                                                               REGEXP_REPLACE(
                                                                       BTRIM(COALESCE(celular, '')),
                                                                       '[^0-9]',
                                                                       '',
                                                                       'g'
                                                               ),
                                                               ''
                                                       ) ORDER BY codigo
                                               ) FILTER (
                                                   WHERE tipo_contato = 'CE'
                                                     AND NULLIF(
                                                         REGEXP_REPLACE(
                                                             BTRIM(COALESCE(celular, '')),
                                                             '[^0-9]',
                                                             '',
                                                             'g'
                                                         ),
                                                         ''
                                                     ) IS NOT NULL
                                               )
                                           )[1],

                                       -- SEGUNDA OPÇÃO: RESIDENCIAL COMEÇANDO COM 9
                                           (
                                               ARRAY_AGG(
                                                   NULLIF(
                                                       REGEXP_REPLACE(
                                                           BTRIM(COALESCE(celular, '')),
                                                           '[^0-9]',
                                                           '',
                                                           'g'
                                                       ),
                                                       ''
                                                   )
                                                   ORDER BY codigo
                                               ) FILTER (
                                                   WHERE tipo_contato = 'RE'
                                                     AND numero_limpo LIKE '9%'
                                                     AND numero_limpo <> ''
                                                     AND NULLIF(
                                                         REGEXP_REPLACE(
                                                             BTRIM(COALESCE(celular, '')),
                                                             '[^0-9]',
                                                             '',
                                                             'g'
                                                         ),
                                                         ''
                                                     ) IS NOT NULL
                                               )
                                           )[1],

                                       -- TERCEIRA OPÇÃO: RECADO COMEÇANDO COM 9
                                           (
                                               ARRAY_AGG(
                                                   NULLIF(
                                                       REGEXP_REPLACE(
                                                           BTRIM(COALESCE(celular, '')),
                                                           '[^0-9]',
                                                           '',
                                                           'g'
                                                       ),
                                                       ''
                                                   )
                                                   ORDER BY codigo
                                               ) FILTER (
                                                   WHERE tipo_contato = 'RC'
                                                     AND numero_limpo LIKE '9%'
                                                     AND numero_limpo <> ''
                                                     AND NULLIF(
                                                         REGEXP_REPLACE(
                                                             BTRIM(COALESCE(celular, '')),
                                                             '[^0-9]',
                                                             '',
                                                             'g'
                                                         ),
                                                         ''
                                                     ) IS NOT NULL
                                               )
                                           )[1]

                                   ) AS num_telefone

                            FROM contatos_formatados
                            GROUP BY pac_codigo),

     hospitais_referencia AS (SELECT CASE
                                         WHEN COUNT(*) FILTER (
                                             WHERE UPPER(COALESCE(row_to_json(ih.*)->>'ind_local', ''))
                                                 IN ('S', 'TRUE', '1')
                                         ) = 1
                                             THEN MAX(ih.seq::text) FILTER (
                                                 WHERE UPPER(COALESCE(row_to_json(ih.*)->>'ind_local', ''))
                                                     IN ('S', 'TRUE', '1')
                                             )
                                         END AS hospital_local_seq,

                                     CASE
                                         WHEN COUNT(*) FILTER (
                                             WHERE UPPER(COALESCE(row_to_json(ih.*)->>'ind_local', ''))
                                                 IN ('S', 'TRUE', '1')
                                         ) = 1
                                             THEN MAX(ih.nome::text) FILTER (
                                                 WHERE UPPER(COALESCE(row_to_json(ih.*)->>'ind_local', ''))
                                                     IN ('S', 'TRUE', '1')
                                             )
                                         END AS hospital_local_nome,

                                     CASE
                                         WHEN COUNT(*) = 1
                                             THEN MAX(ih.seq::text)
                                         END AS hospital_unico_seq,

                                     CASE
                                         WHEN COUNT(*) = 1
                                             THEN MAX(ih.nome::text)
                                         END AS hospital_unico_nome

                              FROM agh.agh_instituicoes_hospitalares ih),

-- DADOS DAS CIRURGIAS
     dados AS (SELECT DISTINCT COALESCE(
                                       ph.razao_social,
                                       ih.nome::text,
                                       CASE
                                           WHEN vinculo.hospital_vinculado IS NULL
                                               THEN COALESCE(
                                                   hr.hospital_local_nome,
                                                   hr.hospital_unico_nome
                                                    )
                                           END,
                                       ph.sigla
                               )                                 AS nome_hospital,

                               COALESCE(
                                       ih.seq::text,
                                       CASE
                                           WHEN vinculo.hospital_vinculado IS NULL
                                               THEN COALESCE(
                                                   hr.hospital_local_seq,
                                                   hr.hospital_unico_seq
                                                    )
                                           END
                               )                                 AS hospital_seq,

                               crg."data"::date                  AS data_referencia,
                               pac.codigo                        AS paciente_codigo,
                               pac.prontuario                    AS prontuario,
                               crg.seq                           AS cirurgia_seq,

                               COALESCE(
                                       NULLIF(BTRIM(pac.nome_social), ''),
                                       pac.nome
                               )                                 AS nome,

                               COALESCE(ca.contatos, '')         AS contatos,
                               ca.num_telefone,

                               TO_CHAR(crg."data", 'DD/MM/YYYY') AS data_cirurgia,

                               TO_CHAR(
                                       COALESCE(
                                               NULLIF(
                                                       row_to_json(crg.*)->>'dthr_prev_inicio',
                                                       ''
                                               )::timestamp::time,
                                               CASE
                                                   WHEN crg."data"::time <> TIME '00:00:00'
                                                       THEN crg."data"::time
                                                   END
                                       ),
                                       'HH24:MI'
                               )                                 AS hora_cirurgia,

                               unf.descricao                     AS unidade_funcional,
                               esp.nome_especialidade,
                               pci.descricao                     AS procedimento,
                               crg.situacao                      AS situacao

               FROM cirurgias_filtradas crg

                        JOIN agh.aip_pacientes pac
                             ON pac.codigo = crg.pac_codigo

                        JOIN agh.mbc_prof_cirurgias pcg
                             ON pcg.crg_seq = crg.seq
                                 AND pcg.ind_responsavel = 'S'

                        JOIN agh.rap_servidores ser
                             ON ser.matricula = pcg.puc_ser_matricula
                                 AND ser.vin_codigo = pcg.puc_ser_vin_codigo

                        JOIN agh.rap_pessoas_fisicas pes
                             ON pes.codigo = ser.pes_codigo

                        JOIN agh.agh_especialidades esp
                             ON esp.seq = crg.esp_seq

                        JOIN agh.mbc_proc_esp_por_cirurgias ppc
                             ON ppc.crg_seq = crg.seq

                        JOIN agh.mbc_procedimento_cirurgicos pci
                             ON pci.seq = ppc.epr_pci_seq

                        LEFT JOIN agh.agh_unidades_funcionais unf
                                  ON unf.seq::text = crg.unf_seq::text

                        LEFT JOIN contatos_agregados ca
                                  ON ca.pac_codigo = pac.codigo

                        CROSS JOIN parametros_hospital ph
                        CROSS JOIN hospitais_referencia hr

                        LEFT JOIN LATERAL (
                   SELECT COALESCE(
                              NULLIF(row_to_json(unf.*)->>'ih_seq', ''),
                              NULLIF(row_to_json(unf.*)->>'instituicao_hospitalar_seq', '')
                          ) AS hospital_vinculado
                   ) vinculo ON TRUE

                        LEFT JOIN agh.agh_instituicoes_hospitalares ih
                                  ON ih.seq::text = vinculo.hospital_vinculado),

     cadastro_hospital AS (SELECT ih.seq::text      AS hospital_seq,
                                  ih.nome::text     AS nome,
                                  row_to_json(ih.*) AS cadastro
                           FROM agh.agh_instituicoes_hospitalares ih
                           WHERE ih.seq::text IN (SELECT DISTINCT hospital_seq
                                                  FROM dados)),

     hospital_endereco AS (SELECT hospital_seq,
                                  nome,
                                  CASE
                                      WHEN LENGTH(
                                               REGEXP_REPLACE(
                                                   cadastro->>'cep', '[^0-9]', '', 'g'
                                               )
                                           ) BETWEEN 1 AND 8
                                          THEN LPAD(
                                              REGEXP_REPLACE(
                                                  cadastro->>'cep', '[^0-9]', '', 'g'
                                              ), 8, '0'
                                          )
                                      END AS cep
                           FROM cadastro_hospital),

     enderecos_hospitais AS (SELECT h.hospital_seq,
                                    v.endereco
                             FROM hospital_endereco h
                                      LEFT JOIN LATERAL (
                                 SELECT d.data_referencia AS "DATA_REFERENCIA",
       CASE
                                            WHEN COUNT(DISTINCT e.endereco) = 1
                                                THEN MIN(e.endereco)
                                            END AS endereco
                                 FROM (SELECT NULLIF(
                                                  CONCAT_WS(
                                                      ', ',
                                                      NULLIF(TRIM(c.logradouro::text), ''),
                                                      NULLIF(TRIM(c.bairro::text), '')
                                                  ), ''
                                              ) AS endereco
                                       FROM agh.v_aip_ceps c
                                       WHERE (
                                                 h.cep IS NOT NULL
                                                 AND LPAD(
                                                         REGEXP_REPLACE(
                                                             c.cep::text, '[^0-9]', '', 'g'
                                                         ), 8, '0'
                                                     ) = h.cep
                                             )
                                          OR (
                                                 h.cep IS NULL
                                                 AND UPPER(BTRIM(c.nome::text)) =
                                                     UPPER(BTRIM(h.nome))
                                             )) e
                                 ) v ON TRUE)

SELECT d.data_referencia AS "DATA_REFERENCIA",
       CASE
           WHEN NULLIF(
                   REGEXP_REPLACE(
                           d.num_telefone,
                           '[^0-9]',
                           '',
                           'g'
                   ),
                   ''
                ) IS NOT NULL
               THEN '55' || REGEXP_REPLACE(
                   d.num_telefone,
                   '[^0-9]',
                   '',
                   'g'
                            )
           ELSE NULL
           END             AS "num_telefone",

       d.nome_hospital     AS "HOSPITAL_NOME",
       d.prontuario        AS "PRONTUARIO",
       d.nome              AS "PACIENTE_NOME",
       d.data_cirurgia     AS "DATA",
       d.hora_cirurgia     AS "HORA",

       COALESCE(
               ph.endereco,
               eh.endereco
       )                   AS "ENDERECO",

       d.unidade_funcional AS "LOCAL",
       '-'::text           AS "ORIENTACOES",
       ph.telefone         AS "TELEFONE_CONTATO",
       d.procedimento      AS "CIRURGIA_NOME"

FROM dados d

         CROSS JOIN parametros_hospital ph

         LEFT JOIN enderecos_hospitais eh
                   ON eh.hospital_seq = d.hospital_seq

ORDER BY d.data_referencia,
         d.hora_cirurgia,
         d.paciente_codigo,
         d.cirurgia_seq,
         d.procedimento;