create or replace view vw_alertas_estoque as
select
    id,
    nome,
    sku,
    unidade,
    saldo_atual,
    estoque_minimo
from produtos
where ativo = true
  and saldo_atual < estoque_minimo;
