-- =========================================================
-- RESET
-- =========================================================
DROP DATABASE IF EXISTS INVENTARIO_COMPUTO;
CREATE DATABASE INVENTARIO_COMPUTO;
USE INVENTARIO_COMPUTO;

-- =========================================================
-- TABLAS PRINCIPALES
-- =========================================================

-- Categorías
CREATE TABLE CATEGORIAS (
    id_categoria INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(50) NOT NULL
);

-- Laboratorios
CREATE TABLE LABORATORIOS (
    id_laboratorio INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(50) NOT NULL,
    sede VARCHAR(50) NOT NULL
);

-- Estados
CREATE TABLE ESTADOS (
    id_estado INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(50) NOT NULL
);

-- Zonas
CREATE TABLE zonas (
    id_zona INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL
);

-- Campus
CREATE TABLE CAMPUS (
    id_campus INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(50) NOT NULL,
    id_zona INT,
    FOREIGN KEY (id_zona) REFERENCES zonas(id_zona)
);

-- Equipos
CREATE TABLE EQUIPOS (
    id_equipo INT PRIMARY KEY AUTO_INCREMENT,
    codigo VARCHAR(50) NOT NULL,
    marca VARCHAR(50),
    modelo VARCHAR(50),
    serie VARCHAR(50),
    fecha_compra DATE,
    costo DECIMAL(10,2),
    especificaciones TEXT,
    notas TEXT,
    id_categoria INT,
    id_estado INT,
    id_campus INT,
    FOREIGN KEY (id_categoria) REFERENCES CATEGORIAS(id_categoria),
    FOREIGN KEY (id_estado) REFERENCES ESTADOS(id_estado),
    FOREIGN KEY (id_campus) REFERENCES CAMPUS(id_campus)
);

-- Inventario
CREATE TABLE INVENTARIO (
    id_inventario INT PRIMARY KEY AUTO_INCREMENT,
    id_equipo INT,
    id_laboratorio INT,
    cantidad INT NOT NULL,
    FOREIGN KEY (id_equipo) REFERENCES EQUIPOS(id_equipo),
    FOREIGN KEY (id_laboratorio) REFERENCES LABORATORIOS(id_laboratorio)
);

-- Usuarios
CREATE TABLE USUARIOS (
    id_usuario INT PRIMARY KEY AUTO_INCREMENT,
    nombre VARCHAR(50),
    rol ENUM('ADMIN','AUXILIAR','VISITANTE') NOT NULL,
    matricula VARCHAR(20) UNIQUE,
    password VARCHAR(255) NOT NULL
);

-- Historial de movimientos
CREATE TABLE HISTORIAL_MOVIMIENTOS (
    id_movimiento INT PRIMARY KEY AUTO_INCREMENT,
    id_equipo INT,
    id_origen INT,
    id_destino INT,
    cantidad INT,
    fecha TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    id_usuario INT,
    FOREIGN KEY (id_equipo) REFERENCES EQUIPOS(id_equipo),
    FOREIGN KEY (id_origen) REFERENCES LABORATORIOS(id_laboratorio),
    FOREIGN KEY (id_destino) REFERENCES LABORATORIOS(id_laboratorio),
    FOREIGN KEY (id_usuario) REFERENCES USUARIOS(id_usuario)
);

-- =========================================================
-- TRIGGER DE INTEGRIDAD
-- =========================================================
DELIMITER //
CREATE TRIGGER trg_update_inventario
AFTER UPDATE ON INVENTARIO
FOR EACH ROW
BEGIN
    IF NEW.cantidad < 0 THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Error: la cantidad no puede ser negativa';
    END IF;
END //
DELIMITER ;

-- =========================================================
-- PROCEDIMIENTO CON VALIDACIÓN DE STOCK
-- =========================================================
DROP PROCEDURE IF EXISTS mover_equipo;
DELIMITER //
CREATE PROCEDURE mover_equipo(
    IN p_equipo INT,
    IN p_origen INT,
    IN p_destino INT,
    IN p_cantidad INT,
    IN p_usuario INT
)
BEGIN
    DECLARE v_stock INT;

    -- Verificar existencia y stock en origen
    SELECT cantidad INTO v_stock
    FROM INVENTARIO
    WHERE id_equipo = p_equipo AND id_laboratorio = p_origen;

    IF v_stock IS NULL THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Error: no existe inventario en el laboratorio origen';
    ELSEIF v_stock < p_cantidad THEN
        SIGNAL SQLSTATE '45000'
        SET MESSAGE_TEXT = 'Error: cantidad solicitada mayor al stock disponible';
    ELSE
        -- Restar del origen
        UPDATE INVENTARIO
        SET cantidad = cantidad - p_cantidad
        WHERE id_equipo = p_equipo AND id_laboratorio = p_origen;

        -- Sumar (o crear) en destino
        IF EXISTS (
            SELECT 1 FROM INVENTARIO
            WHERE id_equipo = p_equipo AND id_laboratorio = p_destino
        ) THEN
            UPDATE INVENTARIO
            SET cantidad = cantidad + p_cantidad
            WHERE id_equipo = p_equipo AND id_laboratorio = p_destino;
        ELSE
            INSERT INTO INVENTARIO (id_equipo, id_laboratorio, cantidad)
            VALUES (p_equipo, p_destino, p_cantidad);
        END IF;

        -- Registrar historial
        INSERT INTO HISTORIAL_MOVIMIENTOS (id_equipo, id_origen, id_destino, cantidad, id_usuario)
        VALUES (p_equipo, p_origen, p_destino, p_cantidad, p_usuario);
    END IF;
END //
DELIMITER ;

-- =========================================================
-- DATOS DE PRUEBA
-- =========================================================

-- Estados y categorías
INSERT INTO ESTADOS (nombre) VALUES ('Disponible'), ('En uso'), ('En reparación'), ('Inactivo');
INSERT INTO CATEGORIAS (nombre) VALUES ('Computadora'), ('Laptop');

-- Zonas
INSERT INTO zonas (nombre) VALUES
('CDMX y Zona Metropolitana'),
('Bajío'),
('Occidente'),
('Norte'),
('Sureste'),
('Otros');

-- Campus
INSERT INTO CAMPUS (nombre, id_zona) VALUES
('Coyoacán - Tlalpan', 1),
('Reforma - San Rafael', 1),
('Hispano', 1),
('Lomas Verdes', 1),
('Texcoco', 1),
('Toluca', 1),
('Roma', 1),
('Querétaro', 2),
('León', 2),
('Aguascalientes', 2),
('Guadalajara Sur', 3),
('Guadalajara Norte', 3),
('Zapopan', 3),
('Monterrey Norte', 4),
('Monterrey Sur', 4),
('Saltillo', 4),
('Torreón', 4),
('Reynosa', 4),
('Mérida', 5),
('Villahermosa', 5),
('Tuxtla Gutiérrez', 5),
('Puebla', 6),
('San Luis Potosí', 6),
('Hermosillo', 6),
('Nogales', 6);

-- Laboratorios
INSERT INTO LABORATORIOS (nombre, sede) VALUES
('Lab Redes', 'Edificio A'),
('Lab Sistemas', 'Edificio B'),
('Lab Electrónica', 'Edificio C'),
('Lab Inteligencia Artificial', 'Edificio D'),
('Lab Computación Gráfica', 'Edificio E'),
('Lab Seguridad Informática', 'Edificio F'),
('Lab Bases de Datos', 'Edificio G'),
('Lab Desarrollo Web', 'Edificio H'),
('Lab Videojuegos', 'Edificio I'),
('Lab Cloud Computing', 'Edificio J');

-- Usuarios
INSERT INTO USUARIOS (nombre, rol, matricula, password) VALUES
('Juan Pérez', 'ADMIN', 'U001', 'pass123'),
('María López', 'AUXILIAR', 'U002', 'pass123'),
('Carlos Sánchez', 'AUXILIAR', 'U003', 'pass123'),
('Ana Torres', 'ADMIN', 'U004', 'pass123'),
('Luis Gómez', 'AUXILIAR', 'U005', 'pass123'),
('Sofía Ramírez', 'AUXILIAR', 'U006', 'pass123'),
('Pedro Hernández', 'ADMIN', 'U007', 'pass123'),
('Laura Díaz', 'AUXILIAR', 'U008', 'pass123'),
('Miguel Castillo', 'AUXILIAR', 'U009', 'pass123'),
('Fernanda Ruiz', 'ADMIN', 'U010', 'pass123');

-- Equipos
INSERT INTO EQUIPOS (codigo, marca, modelo, serie, id_categoria, id_estado, id_campus) VALUES
('PC001', 'Dell', 'Optiplex 3080', 'SN12345', 1, 1, 1),
('PC002', 'HP', 'EliteBook 840', 'SN67890', 2, 2, 1),
('PC003', 'Lenovo', 'ThinkPad T14', 'SN54321', 2, 1, 1),
('PC004', 'Acer', 'Aspire 5', 'SN11111', 2, 1, 1),
('PC005', 'Apple', 'MacBook Pro', 'SN22222', 2, 1, 1),
('PC006', 'Dell', 'Latitude 5510', 'SN33333', 2, 2, 1),
('PC007', 'HP', 'Pavilion', 'SN44444', 1, 1, 1),
('PC008', 'Lenovo', 'IdeaPad', 'SN55555', 2, 1, 1),
('PC009', 'Asus', 'ROG Strix', 'SN66666', 2, 1, 1),
('PC010', 'MSI', 'GF63', 'SN77777', 2, 1, 1);

-- Inventario inicial
INSERT INTO INVENTARIO (id_equipo, id_laboratorio, cantidad) VALUES
(1, 1, 10),
(2, 2, 5),
(3, 3, 8),
(4, 4, 6),
(5, 5, 4),
(6, 6, 7),
(7, 7, 3),
(8, 8, 9),
(9, 9, 2),
(10, 10, 5);

-- =========================================================
-- VISTA PARA EXPORTACIÓN DE HISTORIAL
-- =========================================================
DROP VIEW IF EXISTS vw_historial_completo;
CREATE VIEW vw_historial_completo AS
SELECT 
    hm.id_movimiento,
    hm.fecha,
    hm.cantidad,

    e.codigo AS equipo_codigo,
    e.marca,
    e.modelo,
    e.serie,

    c.nombre AS categoria,
    es.nombre AS estado,

    lo.nombre AS laboratorio_origen,
    lo.sede AS sede_origen,

    ld.nombre AS laboratorio_destino,
    ld.sede AS sede_destino,

    u.nombre AS usuario,
    u.rol AS rol_usuario
FROM HISTORIAL_MOVIMIENTOS hm
JOIN EQUIPOS e ON hm.id_equipo = e.id_equipo
JOIN CATEGORIAS c ON e.id_categoria = c.id_categoria
JOIN ESTADOS es ON e.id_estado = es.id_estado
JOIN LABORATORIOS lo ON hm.id_origen = lo.id_laboratorio
JOIN LABORATORIOS ld ON hm.id_destino = ld.id_laboratorio
JOIN USUARIOS u ON hm.id_usuario = u.id_usuario;

-- =========================================================
-- PRUEBAS RÁPIDAS
-- =========================================================

-- Probar procedimiento (mover 2 unidades del equipo 1 de lab 1 a lab 2 por usuario 1)
CALL mover_equipo(1, 1, 2, 2, 1);

-- Intento inválido: mover más de lo disponible (debe lanzar error)
-- CALL mover_equipo(1, 1, 2, 999, 1);

-- Verificar laboratorios e inventario
SELECT * FROM LABORATORIOS;
SELECT * FROM INVENTARIO ORDER BY id_equipo, id_laboratorio;

-- Consultar historial y vista
SELECT * FROM HISTORIAL_MOVIMIENTOS ORDER BY id_movimiento DESC;
SELECT * FROM vw_historial_completo ORDER BY id_movimiento DESC;

-- Historial por campus (consulta adicional)
SELECT h.id_movimiento, e.codigo, c.nombre AS campus, 
       lo.nombre AS origen, ld.nombre AS destino, h.cantidad, h.fecha
FROM HISTORIAL_MOVIMIENTOS h
JOIN EQUIPOS e ON h.id_equipo = e.id_equipo
JOIN CAMPUS c ON e.id_campus = c.id_campus
JOIN LABORATORIOS lo ON h.id_origen = lo.id_laboratorio
JOIN LABORATORIOS ld ON h.id_destino = ld.id_laboratorio;

-- Inventario por campus (consulta adicional)
SELECT c.nombre AS campus, l.nombre AS laboratorio, e.codigo, i.cantidad
FROM INVENTARIO i
JOIN EQUIPOS e ON i.id_equipo = e.id_equipo
JOIN CAMPUS c ON e.id_campus = c.id_campus
JOIN LABORATORIOS l ON i.id_laboratorio = l.id_laboratorio
ORDER BY c.nombre, l.nombre;
