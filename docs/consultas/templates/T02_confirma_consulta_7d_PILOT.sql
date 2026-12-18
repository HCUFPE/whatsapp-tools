-- Template: T02 (confirma_consulta) | Fluxo: F01 | Janela: D+7 (7 dias antes) | PILOTO: somente especialidade PEDIATRIA
WITH PARAMETROS_HOSPITAL AS (SELECT MAX(CASE
                                            WHEN NOME = 'P_HOSPITAL_END_COMPLETO'
                                                THEN VALOR END) AS ENDERECO,
                                    MAX(CASE
                                            WHEN NOME = 'P_HOSPITAL_RAZAO_SOCIAL'
                                                THEN VALOR END) AS RAZAO_SOCIAL,
                                    MAX(CASE
                                            WHEN NOME = 'P_HOSPITAL_SIGLA'
                                                THEN VALOR END) AS SIGLA,
                                    MAX(CASE
                                            WHEN NOME = 'P_HOSPITAL_END_FONE'
                                                THEN VALOR END) AS TELEFONE
                             FROM (SELECT NOME,
                                          CASE
                                              WHEN COUNT(DISTINCT NULLIF(BTRIM(VLR_TEXTO), '')) = 1
                                                  THEN MAX(NULLIF(BTRIM(VLR_TEXTO), ''))
                                              END AS VALOR
                                   FROM AGH.AGH_PARAMETROS
                                   WHERE NOME IN (
                                                  'P_HOSPITAL_END_COMPLETO',
                                                  'P_HOSPITAL_RAZAO_SOCIAL',
                                                  'P_HOSPITAL_SIGLA',
                                                  'P_HOSPITAL_END_FONE'
                                       )
                                   GROUP BY NOME) VALORES),
-- FILTRA PRIMEIRO OS AGENDAMENTOS DO PERÍODO.
     CONSULTAS_FILTRADAS AS (SELECT CON.NUMERO,
                                    CON.DT_CONSULTA,
                                    CON.GRD_SEQ,
                                    CON.PAC_CODIGO
                             FROM AGH.AAC_CONSULTAS CON
                             WHERE CON.DT_CONSULTA >= CURRENT_DATE + INTERVAL '7 days'
                               AND CON.DT_CONSULTA < CURRENT_DATE + INTERVAL '8 days'
                               AND CON.IND_SIT_CONSULTA = 'M'),
-- SITUAÇÃO NO SISREG, UMA LINHA POR PACIENTE (CNS) E DATA/HORA DA CONSULTA.
     SISREG_SITUACAO AS (SELECT SIS.CNS_PACIENTE::TEXT AS CNS,
                                SIS.DT_CONSULTA,
                                STRING_AGG(
                                        DISTINCT SIS.SITUACAO, ', ' ORDER BY SIS.SITUACAO
                                ) AS SITUACAO
                         FROM AGH.AAC_CONSULTAS_SISREG SIS
                         WHERE SIS.DT_CONSULTA >= CURRENT_DATE + INTERVAL '7 days'
                           AND SIS.DT_CONSULTA < CURRENT_DATE + INTERVAL '8 days'
                         GROUP BY SIS.CNS_PACIENTE::TEXT,
                                  SIS.DT_CONSULTA),
-- IDENTIFICA OS PACIENTES ENVOLVIDOS, SEM REPETIÇÕES.
     PACIENTES_DISTINTOS AS (SELECT DISTINCT PAC_CODIGO
                             FROM CONSULTAS_FILTRADAS
                             WHERE PAC_CODIGO IS NOT NULL),
-- PROCESSA OS CONTATOS EM CONJUNTO, SEM BUSCAS POR AGENDAMENTO.
     CONTATOS_AGREGADOS AS (SELECT COP.PAC_CODIGO,
                                   STRING_AGG(
                                           FORMAT(
                                                   '%s: (0%s) %s',
                                                   CASE COP.TIPO_CONTATO
                                                       WHEN 'CE' THEN 'CELULAR'
                                                       WHEN 'RE' THEN 'RESIDENCIAL'
                                                       WHEN 'RC' THEN 'RECADO'
                                                       WHEN 'CO' THEN 'COMERCIAL'
                                                       WHEN 'EM' THEN 'EMERGENCIAL'
                                                       ELSE COP.TIPO_CONTATO
                                                       END,
                                                   COP.DDD,
                                                   COP.NRO_FONE
                                           ),
                                           CHR(10) ORDER BY
                                           COP.TIPO_CONTATO,
                                           COP.DDD,
                                           COP.NRO_FONE
                                   ) AS CONTATOS,
                                   COALESCE(
                                       -- Prioridade 1: celular (CE), se houver número válido.
                                           MIN(CONCAT(COP.DDD, COP.NRO_FONE)) FILTER(
                                       WHERE COP.TIPO_CONTATO = 'CE'
                                             AND NULLIF(
                                                 REGEXP_REPLACE(
                                                     COALESCE(COP.NRO_FONE::TEXT, ''),
                                                     '[^0-9]', '', 'g'
                                                 ),
                                                 ''
                                             ) IS NOT NULL
                                       ),
                                       -- Prioridade 2: residencial (RE), somente se o número começar com 9.
                                           MIN(CONCAT(COP.DDD, COP.NRO_FONE)) FILTER(
                                               WHERE COP.TIPO_CONTATO = 'RE'
                                             AND REGEXP_REPLACE(
                                                 COALESCE(COP.NRO_FONE::TEXT, ''),
                                                 '[^0-9]', '', 'g'
                                             ) LIKE '9%'
                                       ),
                                       -- Prioridade 3: recado (RC), somente se o número começar com 9.
                                           MIN(CONCAT(COP.DDD, COP.NRO_FONE)) FILTER(
                                               WHERE COP.TIPO_CONTATO = 'RC'
                                             AND REGEXP_REPLACE(
                                                 COALESCE(COP.NRO_FONE::TEXT, ''),
                                                 '[^0-9]', '', 'g'
                                             ) LIKE '9%'
                                       )
                                   ) AS NUM_TELEFONE
                            FROM AGH.AIP_CONTATOS_PACIENTES COP
                                     JOIN PACIENTES_DISTINTOS PD
                                          ON PD.PAC_CODIGO = COP.PAC_CODIGO
                            GROUP BY COP.PAC_CODIGO),
-- CALCULA UMA ÚNICA VEZ OS HOSPITAIS DE REFERÊNCIA.
     HOSPITAIS_REFERENCIA AS (SELECT CASE
                                         WHEN COUNT(*) FILTER (
                                             WHERE UPPER(
                                                       COALESCE(
                                                           ROW_TO_JSON(IH.*)->>'IND_LOCAL', ''
                                                       )
                                                   ) IN ('S', 'TRUE', '1')
                                         ) = 1
                                             THEN MAX(IH.SEQ::TEXT) FILTER (
                                                 WHERE UPPER(
                                                           COALESCE(
                                                               ROW_TO_JSON(IH.*)->>'IND_LOCAL', ''
                                                           )
                                                       ) IN ('S', 'TRUE', '1')
                                             )
                                         END AS HOSPITAL_LOCAL_SEQ,
                                     CASE
                                         WHEN COUNT(*) FILTER (
                                             WHERE UPPER(
                                                       COALESCE(
                                                           ROW_TO_JSON(IH.*)->>'IND_LOCAL', ''
                                                       )
                                                   ) IN ('S', 'TRUE', '1')
                                         ) = 1
                                             THEN MAX(IH.NOME::TEXT) FILTER (
                                                 WHERE UPPER(
                                                           COALESCE(
                                                               ROW_TO_JSON(IH.*)->>'IND_LOCAL', ''
                                                           )
                                                       ) IN ('S', 'TRUE', '1')
                                             )
                                         END AS HOSPITAL_LOCAL_NOME,
                                     CASE
                                         WHEN COUNT(*) = 1
                                             THEN MAX(IH.SEQ::TEXT)
                                         END AS HOSPITAL_UNICO_SEQ,
                                     CASE
                                         WHEN COUNT(*) = 1
                                             THEN MAX(IH.NOME::TEXT)
                                         END AS HOSPITAL_UNICO_NOME
                              FROM AGH.AGH_INSTITUICOES_HOSPITALARES IH),
-- MONTA OS DADOS FINAIS DOS AGENDAMENTOS.
     DADOS AS (SELECT CF.DT_CONSULTA::DATE AS DATA_REFERENCIA,
                      PAC.PRONTUARIO         AS PRONTUARIO,
                   COALESCE(
                           NULLIF(BTRIM(PAC.NOME_SOCIAL), ''), PAC.NOME
                   )                      AS PACIENTE,
                      COALESCE(
                              PH.RAZAO_SOCIAL,
                              IH.NOME::TEXT,
                              CASE
                                  WHEN UNIDADE.HOSPITAL_VINCULADO IS NULL
                                      THEN COALESCE(
                                          HR.HOSPITAL_LOCAL_NOME, HR.HOSPITAL_UNICO_NOME
                                           )
                                  END,
                              PH.SIGLA
                      )                      AS NOME_HOSPITAL,
                      COALESCE(
                              IH.SEQ::TEXT,
                              CASE
                                  WHEN UNIDADE.HOSPITAL_VINCULADO IS NULL
                                      THEN COALESCE(
                                          HR.HOSPITAL_LOCAL_SEQ, HR.HOSPITAL_UNICO_SEQ
                                           )
                                  END
                      )                      AS HOSPITAL_SEQ,
                      CA.CONTATOS,
                      CA.NUM_TELEFONE,
                      TO_CHAR(
                              CF.DT_CONSULTA, 'DD/MM/YYYY'
                      )                      AS DATA_CONSULTA,
                      TO_CHAR(
                              CF.DT_CONSULTA, 'HH24:MI'
                      )                      AS HORA_CONSULTA,
                      UNF.DESCRICAO          AS UNIDADE_FUNCIONAL,
                      ESP.NOME_ESPECIALIDADE AS ESPECIALIDADE,
                      SR.SITUACAO            AS SITUACAO
               FROM CONSULTAS_FILTRADAS CF
                        JOIN AGH.AAC_GRADE_AGENDAMEN_CONSULTAS GRD
                             ON GRD.SEQ = CF.GRD_SEQ
                        JOIN AGH.AGH_ESPECIALIDADES ESP
                             ON ESP.SEQ = GRD.ESP_SEQ
                        LEFT JOIN AGH.AGH_UNIDADES_FUNCIONAIS UNF
                                  ON UNF.SEQ = GRD.USL_UNF_SEQ
                        LEFT JOIN AGH.AIP_PACIENTES PAC
                                  ON PAC.CODIGO = CF.PAC_CODIGO
                        LEFT JOIN CONTATOS_AGREGADOS CA
                                  ON CA.PAC_CODIGO = PAC.CODIGO
                        LEFT JOIN SISREG_SITUACAO SR
                                  ON SR.CNS = PAC.NRO_CARTAO_SAUDE::TEXT
                                      AND SR.DT_CONSULTA = CF.DT_CONSULTA
                        CROSS JOIN PARAMETROS_HOSPITAL PH
                        CROSS JOIN HOSPITAIS_REFERENCIA HR
                        LEFT JOIN LATERAL (
                   SELECT COALESCE(
                                  NULLIF(ROW_TO_JSON(UNF.*)->>'IH_SEQ', ''),
                                  NULLIF(
                                          ROW_TO_JSON(UNF.*)->>'INSTITUICAO_HOSPITALAR_SEQ',
                                  ''
                              )
                          ) AS HOSPITAL_VINCULADO
                       ) UNIDADE ON TRUE
                        LEFT JOIN AGH.AGH_INSTITUICOES_HOSPITALARES IH
                                  ON IH.SEQ::TEXT = UNIDADE.HOSPITAL_VINCULADO),
-- SELECIONA OS HOSPITAIS EFETIVAMENTE RELACIONADOS.
    CADASTRO_HOSPITAL AS (SELECT IH.SEQ::TEXT       AS HOSPITAL_SEQ,
    IH.NOME::TEXT      AS NOME,
    ROW_TO_JSON(IH.*)  AS CADASTRO
FROM AGH.AGH_INSTITUICOES_HOSPITALARES IH
WHERE IH.SEQ::TEXT IN (SELECT DISTINCT HOSPITAL_SEQ
    FROM DADOS)),
    HOSPITAL_ENDERECO AS (SELECT HOSPITAL_SEQ,
    NOME,
    CASE
    WHEN LENGTH(
    REGEXP_REPLACE(
    CADASTRO->>'CEP', '[^0-9]', '', 'g'
    )
    ) BETWEEN 1 AND 8
    THEN LPAD(
    REGEXP_REPLACE(
    CADASTRO->>'CEP', '[^0-9]', '', 'g'
    ), 8, '0'
    )
    END AS CEP
FROM CADASTRO_HOSPITAL),
-- MANTÉM A REGRA ORIGINAL DE LOCALIZAÇÃO DO ENDEREÇO.
    ENDERECOS_HOSPITAIS AS (SELECT H.HOSPITAL_SEQ,
    V.ENDERECO
FROM HOSPITAL_ENDERECO H
    LEFT JOIN LATERAL (
    SELECT CASE
    WHEN COUNT(DISTINCT E.ENDERECO) = 1
    THEN MIN(E.ENDERECO)
    END AS ENDERECO
    FROM (SELECT NULLIF(
    CONCAT_WS(
    ', ',
    NULLIF(TRIM(C.LOGRADOURO::TEXT), ''),
    NULLIF(TRIM(C.BAIRRO::TEXT), '')
    ), ''
    ) AS ENDERECO
    FROM AGH.V_AIP_CEPS C
    WHERE (
    H.CEP IS NOT NULL
    AND LPAD(
    REGEXP_REPLACE(
    C.CEP::TEXT, '[^0-9]', '', 'g'
    ), 8, '0'
    ) = H.CEP
    )
    OR (
    H.CEP IS NULL
    AND UPPER(BTRIM(C.NOME::TEXT))
    = UPPER(BTRIM(H.NOME))
    )) E
    ) V ON TRUE)

SELECT '55' || NULLIF(
        REGEXP_REPLACE(
                DADOS.NUM_TELEFONE,
                '[^0-9]', '', 'g'
        ),
        ''
               )               AS "num_telefone",
       DADOS.NOME_HOSPITAL     AS "HOSPITAL_NOME",
       DADOS.PRONTUARIO        AS "PRONTUARIO",
       DADOS.PACIENTE          AS "PACIENTE_NOME",
       DADOS.ESPECIALIDADE     AS "CONSULTA_ESPECIALIDADE",
       DADOS.DATA_CONSULTA     AS "DATA",
       DADOS.HORA_CONSULTA     AS "HORA",
       COALESCE(
               (SELECT ENDERECO FROM PARAMETROS_HOSPITAL),
               ENDERECO_HOSPITAL.ENDERECO
       )                       AS "ENDERECO",
       DADOS.UNIDADE_FUNCIONAL AS "LOCAL",
       '-'::TEXT               AS "ORIENTACOES",
       (SELECT TELEFONE FROM PARAMETROS_HOSPITAL) AS "TELEFONE_CONTATO"
FROM DADOS
         LEFT JOIN ENDERECOS_HOSPITAIS ENDERECO_HOSPITAL
                   ON ENDERECO_HOSPITAL.HOSPITAL_SEQ = DADOS.HOSPITAL_SEQ
WHERE DADOS.ESPECIALIDADE ~* 'pedi[aá]tr'
  AND COALESCE(DADOS.ESPECIALIDADE, '') !~* 'telemedicina'
  AND COALESCE(DADOS.UNIDADE_FUNCIONAL, '') !~* 'telemedicina'
ORDER BY DADOS.PACIENTE,
         DADOS.DATA_REFERENCIA,
         DADOS.HORA_CONSULTA;