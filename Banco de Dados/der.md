# Diagrama entidade-relacionamento



```mermaid
erDiagram
    PERIODO ||--o{ CARTEIRA : "referencia"
    UF ||--o{ CARTEIRA : "localiza"
    SEGMENTO ||--o{ CARTEIRA : "classifica"
    TIPO_CLIENTE ||--o{ CARTEIRA : "classifica"
    CNAE_OCUPACAO ||--o{ CARTEIRA : "classifica"
    PORTE ||--o{ CARTEIRA : "classifica"
    ORIGEM ||--o{ CARTEIRA : "classifica"
    INDEXADOR ||--o{ CARTEIRA : "classifica"
    MODALIDADE ||--o{ SUBMODALIDADE : "agrupa"
    SUBMODALIDADE ||--o{ CARTEIRA : "classifica"

    PERIODO {
        int id PK
        text data_base UK
        int ano
        int mes
    }
    UF {
        int id PK
        text sigla UK
    }
    SEGMENTO {
        int id PK
        text nome UK
    }
    TIPO_CLIENTE {
        int id PK
        text sigla UK
    }
    CNAE_OCUPACAO {
        int id PK
        text nome UK
    }
    PORTE {
        int id PK
        text nome UK
    }
    ORIGEM {
        int id PK
        text nome UK
    }
    INDEXADOR {
        int id PK
        text nome UK
    }
    MODALIDADE {
        int id PK
        text nome UK
    }
    SUBMODALIDADE {
        int id PK
        int modalidade_id FK
        text nome
    }
    CARTEIRA {
        int id PK
        int periodo_id FK
        int uf_id FK
        int segmento_id FK
        int tipo_cliente_id FK
        int cnae_ocupacao_id FK
        int porte_id FK
        int submodalidade_id FK
        int origem_id FK
        int indexador_id FK
        int numero_operacoes
        real carteira_a_vencer
        real carteira_vencida
        real carteira_ativa
        real carteira_inadimplencia
        real ativo_problematico
    }
```

> Para não deixar o diagrama muito grande, a tabela `CARTEIRA` mostra só as medidas principais.
> As faixas de vencimento (`a_vencer_*` e `vencido_*`) estão no [dicionário de dados]([../04_dicionario_dados.md](https://github.com/Tauahqe/Inadimplencia-no-Credito-Brasileiro/blob/main/Banco%20de%20Dados/04_dicionario_dados.md)).
