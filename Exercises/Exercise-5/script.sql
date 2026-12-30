CREATE TABLE account (

    customer_id INTEGER PRIMARY KEY,
    first_name  VARCHAR(100) NOT NULL,
    last_name VARCHAR(100) NOT NULL,
    address_1    VARCHAR(255),
    address_2    VARCHAR(255),
    city         VARCHAR(100),
    state        VARCHAR(100),
    zip_code     VARCHAR(20),
    join_date    DATE
);


CREATE TABLE product (

    product_id INTEGER PRIMARY KEY,
    product_code  VARCHAR(20) NOT NULL,
    product_description VARCHAR(255) NOT NULL,

    CONSTRAINT uq_product_code UNIQUE (product_code)

);

CREATE TABLE transaction (
    transaction_id      VARCHAR(50) PRIMARY KEY,
    transaction_date    DATE NOT NULL,
    product_id          INTEGER NOT NULL,
    product_code        VARCHAR(20),
    product_description VARCHAR(255),
    quantity            INTEGER NOT NULL,
    account_id          INTEGER NOT NULL,

    CONSTRAINT fk_transcation_product 
        FOREIGN KEY (product_id)
        REFERENCES product(product_id),
    CONSTRAINT fk_transcation_customer
        FOREIGN KEY (account_id)
        REFERENCES account(customer_id),
    CONSTRAINT chk_quantity
        CHECK (quantity > 0)        
);


CREATE INDEX idx_transaction_account_id 
ON transaction(account_id);
CREATE INDEX idx_transaction_product_id
ON transaction(product_id);






