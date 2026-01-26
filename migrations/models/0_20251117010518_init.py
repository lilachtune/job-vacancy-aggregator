from tortoise import BaseDBAsyncClient

RUN_IN_TRANSACTION = True


async def upgrade(db: BaseDBAsyncClient) -> str:
    return """
        CREATE TABLE IF NOT EXISTS "aerich" (
    "id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    "version" VARCHAR(255) NOT NULL,
    "app" VARCHAR(100) NOT NULL,
    "content" JSON NOT NULL
);
CREATE TABLE IF NOT EXISTS "jobs" (
    "id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    "name" VARCHAR(255) NOT NULL,
    "created_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);
CREATE TABLE IF NOT EXISTS "vacancies" (
    "id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    "name" VARCHAR(500) NOT NULL,
    "website_name" VARCHAR(255) NOT NULL,
    "salary" VARCHAR(500),
    "website_url" VARCHAR(1000) NOT NULL,
    "original_text" TEXT,
    "created_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "job_id_id" INT REFERENCES "jobs" ("id") ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS "attributes" (
    "id" INTEGER PRIMARY KEY AUTOINCREMENT NOT NULL,
    "company_name" VARCHAR(500) NOT NULL,
    "description" TEXT,
    "payment_frequency" VARCHAR(500),
    "experience" VARCHAR(500) NOT NULL,
    "employment_type" VARCHAR(500) NOT NULL,
    "hours" VARCHAR(500) NOT NULL,
    "schedule" VARCHAR(500) NOT NULL,
    "work_format" VARCHAR(500) NOT NULL,
    "skills" JSON NOT NULL,
    "created_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "updated_at" TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    "vacancy_id_id" INT REFERENCES "vacancies" ("id") ON DELETE CASCADE
);"""


async def downgrade(db: BaseDBAsyncClient) -> str:
    return """
        """


MODELS_STATE = (
    "eJztmuFvmzgUwP+ViE89qavaXLNN03QSbdOt25qc2mw3bZqQAYd4NTYz5lo09X+fbSBgIF"
    "zoJV2o+JTk+T147+eH/fzCT8OnLsThgQkZchbGq8FPgwAfii+lkf2BAYIgl0sBBzZWqiDX"
    "sUPOgMOFdA5wCIXIhaHDUMARJUJKIoylkDpCEREvF0UE/YigxakH+QIyMfD1mxAj4sI7GG"
    "Y/gxtrjiB2NVeRK++t5BaPAyW7IPxcKcq72ZZDceSTXDmI+YKSpTYiXEo9SCADHMrLcxZJ"
    "96V3aZxZRImnuUriYsHGhXMQYV4Id00GDiWSn/AmVAF68i7PhkfHL45f/vn8+KVQUZ4sJS"
    "/uk/Dy2BNDRWAyM+7VOOAg0VAYc27/QhZKlyrwTheA1dMrmJQQCsfLCDNgTQwzQQ4xT5wN"
    "UfTBnYUh8bhM8OFo1MDsk3l1+ta82hNaf8hoqEjmJMcn6dAwGZNgc5Dy0WgBMVXvJsCjw8"
    "M1AAqtlQDVmA5Q3JHD5BnUIb67nk7qIRZMSiA/EhHgVxc5fH+AUci/7SbWBooyaum0H4Y/"
    "cBHe3qX5ucz19MP0RFGgIfeYuoq6wIlgLJfM+U3h4ZcCGzg3t4C5VmWEDukq3eqQP/TLEk"
    "CAp1jJiGV86Sbyjtp1e4sUN24s36kd9ttK17YV9dliOcz0u7kebmVDcRiUIVugZkk8EyMc"
    "+XDFsqhZlpC6qelB9mVHAYsY3CnBcZr7DXxnF5fj65l5+be2XJ6Zs7EcGSppXJLuPS9Nxf"
    "Iig38uZm8H8ufgy3QyLq+qS73ZF0P6BCJOLUJvLeAWHtNMmoHRJjYK3AdOrG7ZT+xvnVjl"
    "fIvNtVBzAwcQB8GwOv8nqen5+yuIAa8vs9Ot85O6TLzGNKfOP35hk0uLwLZVYmRAasqMAq"
    "vVpYY2L3290dcbO7RqavXGaK3z16jh/DWqnr9uoR0iDq22KMt23US6lRIuBBiwuA3M3OJB"
    "GB9/oX/ExIwYfkhepmbdTMujw3VbLY29lgpTypCHCMAWh3c1ZehMSOupVgw7kqdNZeb486"
    "y507KsMj9MJ28y9XL7pT+9PcEivz+9PdGJTZ3P5/U7tS3kWq0KcM3mv+vwnVgIN1GJV069"
    "ZYxVhueUQeSR9zBWKC+ET+KsVVcw6o3hneO36mQrxAzcLo90em6I8ERQkCcli3l9ap6Njf"
    "t1egWAC3fsiP/fZoGpXaczVLfaLygwqfvXWyPW8M+3rte3DXZssdpvaBs41A8AiVufect2"
    "3TxcbOW0VvSsQnT1uaJk1p8qak8VAYh9SLg1Z1CEmDY0103aWuOOgH6ExIV3AWQIpkXJul"
    "B1q34dyHH6AaZJwikcbZhWTXuwS7ALGrGaYnA1zqVBDzHvzDoL6Ea4VVoWbXqUeXuWMlGS"
    "UubXdUQa2rO6WQ80z80bhHHNE776Pbjc4ne9Bme8nkfEkTAHdoQwRyQ8kDf8y9hKcbWxl+"
    "P6lu2T6+z1LdsnOrGVlm3yvkbcum1bsetbtzqWDbRvu/hy0n6phVvJk7Zt3M03L+9/AZqN"
    "lSY="
)
