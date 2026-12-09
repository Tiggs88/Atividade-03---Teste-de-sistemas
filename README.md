# Atividade-03---Teste-de-sistemas

Alunos: Thiago Pereira; 
        Heitor Galvão; 
        Saymon Carvalho; 
        Laysa Marcele; 

Linguagem: Python

Framework: Unittest

Como executar: Ter o Python instalado e ambos os arquivos (sistema_compras.py e testes.py) na mesma pasta.

Executar a aplicação
  Abra o terminal na pasta do projeto. No VS Code, use Terminal > Novo Terminal, que já abre na pasta certa.
  Rode:
    python sistema_compras.py

  (Se o python não for reconhecido no Windows, tente py sistema_compras.py.)

  Use o menu digitando o número da opção:
  1 adiciona um produto. Informe o nome, o preço (aceita 3.499,00, 3499,00 ou 3499.00) e a quantidade.
  2 mostra o resumo da compra, com subtotal, desconto, frete e total.
  0 encerra o programa.
  
Executar os testes

  No mesmo terminal e na mesma pasta:
    python -m unittest testes -v

O -v mostra o nome de cada teste. No final deve aparecer Ran 23 tests e OK. Se algum falhar, aparece FAILED com o nome do teste e o motivo.
