-- buscar.sql — item 5 da AO1: os 5 trechos mais próximos de uma consulta, por
-- distância de cosseno (<=>), sobre os 50 trechos do domínio (manutenção).
-- O índice HNSW usa a mesma medida (vector_cosine_ops).
CREATE INDEX IF NOT EXISTS documentos_vetor_hnsw
    ON documentos USING hnsw (vetor vector_cosine_ops);

-- Consulta A: a justificativa gravada da OS-2026-0001 (desgaste da ferramenta, 148 min).
SELECT caminho, left(trecho, 110) AS trecho,
       vetor <=> (SELECT vetor FROM documentos WHERE caminho = 'brutos/os-2026-0001.txt') AS distancia
FROM documentos
WHERE caminho <> 'brutos/os-2026-0001.txt'
ORDER BY distancia
LIMIT 5;

-- Consulta B: a parada por desgaste da ferramenta do ai4i2020 (UDI 1088).
SELECT caminho, left(trecho, 110) AS trecho,
       vetor <=> (SELECT vetor FROM documentos WHERE caminho = 'brutos/ai4i-1088.txt') AS distancia
FROM documentos
WHERE caminho <> 'brutos/ai4i-1088.txt'
ORDER BY distancia
LIMIT 5;
