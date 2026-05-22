insert into produtos (nome, sku, unidade, saldo_atual, estoque_minimo)
values
    ('Camiseta ERP Universitario', 'CAM-001', 'un', 50, 10),
    ('Caneca ERP', 'CAN-001', 'un', 4, 8)
on conflict (sku) do nothing;

insert into movimentacoes_estoque (
    produto_id,
    tipo,
    quantidade,
    usuario_id
)
select
    id,
    'entrada',
    saldo_atual,
    'seed'
from produtos
where sku in ('CAM-001', 'CAN-001')
  and not exists (
      select 1
      from movimentacoes_estoque
      where produto_id = produtos.id
        and usuario_id = 'seed'
  );
