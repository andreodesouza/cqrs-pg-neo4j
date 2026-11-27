# Evolução da Modelagem Relacional (0FN → 1FN → 2FN → 3FN)

## Tabela Inicial Não Normalizada (0FN)
`PedidosLivrariaBrutos(pedido_id, data_pedido, cliente_nome, cliente_email, cep, cidade, estado, livros_comprados)`
*Exemplo de `livros_comprados`: `"Clean Code (1x R$95.00), DDD (2x R$110.00)"`*

## 1ª Forma Normal (1FN)
* **O que foi feito:** Eliminamos atributos multivalorados (`livros_comprados`) e definimos chave primária composta `(pedido_id, livro_id)`, deixando cada coluna atômica.
* **Anomalias resolvidas:** Sem 1FN, consultar ou somar quantidades de um livro específico exigiria quebrar strings manualmente, e alterar a quantidade de um item correria o risco de truncar ou corromper os demais itens do mesmo pedido.

## 2ª Forma Normal (2FN)
* **O que foi feito:** Removemos dependências parciais em relação à chave composta `(pedido_id, livro_id)`:
  * Dados do pedido e do cliente (`data_pedido`, `cliente_nome`, `cliente_email`, `cep`, `cidade`, `estado`) dependem apenas de `pedido_id` → separados em `clientes` e `pedidos`.
  * Dados do livro (`titulo`, `autor`, `preco_atual`, `editora_id`, `editora_nome`, `editora_pais`) dependem apenas de `livro_id` → separados em `livros`.
  * Em `itens_pedido`, ficaram apenas `quantidade` e `preco_unitario` (que dependem do par `pedido_id + livro_id`).
* **Anomalias resolvidas:**
  * **Inserção:** Permite cadastrar um livro ou cliente antes de existir qualquer pedido.
  * **Atualização:** Corrigir o título ou autor de um livro exige alterar apenas uma linha em `livros`, em vez de vários registros de itens de pedidos.
  * **Exclusão:** Apagar um pedido não remove o cadastro do livro nem do cliente.

## 3ª Forma Normal (3FN)
* **O que foi feito:** Eliminamos dependências transitórias (atributos não-chave dependendo de outros atributos não-chave):
  * `cep -> cidade, estado` → extraído para `localidades`.
  * `editora_id -> editora_nome, editora_pais` → extraído para `editoras`.
* **Anomalias resolvidas:**
  * **Inserção:** Permite cadastrar uma editora ou um CEP/cidade antes de haver livros ou clientes associados.
  * **Atualização:** Alterar o nome ou país de uma editora, ou corrigir cidade/estado de um CEP, ocorre em um único lugar sem risco de divergência entre registros.
  * **Exclusão:** Remover o último cliente de um CEP ou o último livro de uma editora não apaga a informação de localidade ou editora.