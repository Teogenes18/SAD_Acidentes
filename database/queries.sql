SELECT COUNT(*) AS total_acidentes
FROM fato_acidentes;

SELECT
    SUM(mortos) AS total_mortos,
    SUM(feridos) AS total_feridos
FROM fato_acidentes;

SELECT l.uf, COUNT(*) AS acidentes
FROM fato_acidentes f
JOIN dim_localizacao l ON l.sk_localizacao = f.sk_localizacao
GROUP BY l.uf
ORDER BY acidentes DESC;

SELECT r.br, COUNT(*) AS acidentes
FROM fato_acidentes f
JOIN dim_rodovia r ON r.sk_rodovia = f.sk_rodovia
GROUP BY r.br
ORDER BY acidentes DESC;

SELECT c.causa_acidente, COUNT(*) AS acidentes
FROM fato_acidentes f
JOIN dim_causa c ON c.sk_causa = f.sk_causa
GROUP BY c.causa_acidente
ORDER BY acidentes DESC
LIMIT 10;

SELECT cl.condicao_metereologica, COUNT(*) AS acidentes
FROM fato_acidentes f
JOIN dim_clima cl ON cl.sk_clima = f.sk_clima
GROUP BY cl.condicao_metereologica
ORDER BY acidentes DESC;

SELECT t.periodo_dia, COUNT(*) AS acidentes
FROM fato_acidentes f
JOIN dim_tempo t ON t.sk_tempo = f.sk_tempo
GROUP BY t.periodo_dia
ORDER BY acidentes DESC;
