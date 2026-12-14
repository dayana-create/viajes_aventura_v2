-- Creacion de tablas - Viajes Aventura
CREATE TABLE usuario (
    id             NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre         VARCHAR2(100) NOT NULL,
    username       VARCHAR2(50)  NOT NULL UNIQUE,
    password_hash  VARCHAR2(255) NOT NULL,
    rol            VARCHAR2(10)  NOT NULL
);

CREATE TABLE destino (
    id           NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre       VARCHAR2(100) NOT NULL,
    ubicacion    VARCHAR2(100) NOT NULL,
    descripcion  VARCHAR2(500) NOT NULL,
    costo        NUMBER(10)    NOT NULL,
    disponible   NUMBER(1) DEFAULT 1 NOT NULL
);

CREATE TABLE paquete (
    id             NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    nombre         VARCHAR2(100) NOT NULL UNIQUE,
    fecha_inicio   DATE      NOT NULL,
    fecha_termino  DATE      NOT NULL,
    cupos          NUMBER(5) NOT NULL,
    recargo        NUMBER(3) NOT NULL
);

CREATE TABLE paquete_destino (
    paquete_id  NUMBER NOT NULL REFERENCES paquete(id),
    destino_id  NUMBER NOT NULL REFERENCES destino(id),
    PRIMARY KEY (paquete_id, destino_id)
);

CREATE TABLE reserva (
    id          NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    usuario_id  NUMBER NOT NULL REFERENCES usuario(id),
    paquete_id  NUMBER NOT NULL REFERENCES paquete(id),
    pasajeros   NUMBER(3)  NOT NULL,
    total       NUMBER(12) NOT NULL,
    estado      VARCHAR2(20) DEFAULT 'confirmada' NOT NULL,
    fecha_registro DATE DEFAULT SYSDATE NOT NULL
);

CREATE TABLE auditoria (
    id        NUMBER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    username  VARCHAR2(50)  NOT NULL,
    accion    VARCHAR2(100) NOT NULL,
    fecha_registro DATE DEFAULT SYSDATE NOT NULL
);

-- Datos de prueba (ficticios). Ejecutar una sola vez, despues de creacion_tablas.sql
-- Todos los usuarios usan la clave: Prueba1234

INSERT INTO usuario (nombre, username, password_hash, rol) VALUES ('Administrador', 'admin', '$2b$12$/BLYA50Y9wVgiLMCLAlKT.sNGwCxt7abPYHjiTuF29D2KhLPQ2FMa', 'admin');
INSERT INTO usuario (nombre, username, password_hash, rol) VALUES ('Camila Soto', 'csoto', '$2b$12$Wv8CqLT9AFhB57e2xNGipOMtQKHbWbQFb6fZZyHfVXa2gu9xTO42i', 'cliente');
INSERT INTO usuario (nombre, username, password_hash, rol) VALUES ('Matías Rojas', 'mrojas', '$2b$12$apIGWN65LVjRh57u9z/U8OMAnKRSiiwmrh/tZ1isABpGSWRtWK1M2', 'cliente');
INSERT INTO usuario (nombre, username, password_hash, rol) VALUES ('Fernanda Díaz', 'fdiaz', '$2b$12$YhdCUAF19IO4bg1C7wKqj.VkIUf5aj4rrtXaO0HRhc12.IkL5DsbO', 'cliente');

INSERT INTO destino (nombre, ubicacion, descripcion, costo) VALUES ('Pucón', 'La Araucanía', 'Volcán Villarrica, lagos y termas', 120000);
INSERT INTO destino (nombre, ubicacion, descripcion, costo) VALUES ('Puerto Varas', 'Los Lagos', 'Ciudad junto al lago Llanquihue', 95000);
INSERT INTO destino (nombre, ubicacion, descripcion, costo) VALUES ('Frutillar', 'Los Lagos', 'Tradición alemana y teatro frente al lago', 60000);
INSERT INTO destino (nombre, ubicacion, descripcion, costo) VALUES ('Castro', 'Chiloé', 'Palafitos e iglesias patrimoniales', 85000);
INSERT INTO destino (nombre, ubicacion, descripcion, costo) VALUES ('San Pedro de Atacama', 'Antofagasta', 'Desierto, salares y astroturismo', 180000);
INSERT INTO destino (nombre, ubicacion, descripcion, costo) VALUES ('Valparaíso', 'Valparaíso', 'Cerros, ascensores y arte urbano', 55000);
INSERT INTO destino (nombre, ubicacion, descripcion, costo) VALUES ('Puerto Natales', 'Magallanes', 'Puerta de entrada a Torres del Paine', 210000);

INSERT INTO paquete (nombre, fecha_inicio, fecha_termino, cupos, recargo) VALUES ('Lagos del Sur', DATE '2027-01-15', DATE '2027-01-20', 20, 10);
INSERT INTO paquete_destino SELECT p.id, d.id FROM paquete p, destino d WHERE p.nombre = 'Lagos del Sur' AND d.nombre = 'Puerto Varas';
INSERT INTO paquete_destino SELECT p.id, d.id FROM paquete p, destino d WHERE p.nombre = 'Lagos del Sur' AND d.nombre = 'Frutillar';
INSERT INTO paquete (nombre, fecha_inicio, fecha_termino, cupos, recargo) VALUES ('Sur Aventura', DATE '2027-02-05', DATE '2027-02-11', 15, 15);
INSERT INTO paquete_destino SELECT p.id, d.id FROM paquete p, destino d WHERE p.nombre = 'Sur Aventura' AND d.nombre = 'Pucón';
INSERT INTO paquete_destino SELECT p.id, d.id FROM paquete p, destino d WHERE p.nombre = 'Sur Aventura' AND d.nombre = 'Puerto Varas';
INSERT INTO paquete (nombre, fecha_inicio, fecha_termino, cupos, recargo) VALUES ('Magia de Chiloé', DATE '2027-03-12', DATE '2027-03-17', 12, 0);
INSERT INTO paquete_destino SELECT p.id, d.id FROM paquete p, destino d WHERE p.nombre = 'Magia de Chiloé' AND d.nombre = 'Puerto Varas';
INSERT INTO paquete_destino SELECT p.id, d.id FROM paquete p, destino d WHERE p.nombre = 'Magia de Chiloé' AND d.nombre = 'Castro';
INSERT INTO paquete (nombre, fecha_inicio, fecha_termino, cupos, recargo) VALUES ('Extremos de Chile', DATE '2027-04-08', DATE '2027-04-18', 10, 5);
INSERT INTO paquete_destino SELECT p.id, d.id FROM paquete p, destino d WHERE p.nombre = 'Extremos de Chile' AND d.nombre = 'San Pedro de Atacama';
INSERT INTO paquete_destino SELECT p.id, d.id FROM paquete p, destino d WHERE p.nombre = 'Extremos de Chile' AND d.nombre = 'Puerto Natales';

INSERT INTO reserva (usuario_id, paquete_id, pasajeros, total) SELECT u.id, p.id, 2, 341000 FROM usuario u, paquete p WHERE u.username = 'csoto' AND p.nombre = 'Lagos del Sur';
INSERT INTO reserva (usuario_id, paquete_id, pasajeros, total) SELECT u.id, p.id, 4, 989000 FROM usuario u, paquete p WHERE u.username = 'mrojas' AND p.nombre = 'Sur Aventura';
INSERT INTO reserva (usuario_id, paquete_id, pasajeros, total) SELECT u.id, p.id, 1, 180000 FROM usuario u, paquete p WHERE u.username = 'fdiaz' AND p.nombre = 'Magia de Chiloé';

COMMIT;

